from pathlib import Path
import sys

import pytest
import torch


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
for path in [SRC_ROOT, PROJECT_ROOT]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


from segac_r.algo.EVFA import ExtendedVFA, OffExtendedVFA
from segac_r.algo.GPG import OffGeneralizedPG
from utils.buffer import EpisodeBuffer
from utils.models import build_state_ids_with_time


class DummyEnv:
    def __init__(self, position: int, destination: int, cost_time: float) -> None:
        self.position = position
        self.destination = destination
        self.cost_time = cost_time


def _episode_with_one_transition(*, prob: float, done: int) -> EpisodeBuffer:
    episode = EpisodeBuffer()
    episode.push(
        state=(0, 1, 0.5),
        action=2,
        next_state=(1, 1, 0.0),
        travel_time=1.0,
        mask=[0.0, 1.0, 0.0],
        prob=torch.tensor(prob, dtype=torch.float32),
        done=done,
    )
    return episode


def test_build_state_ids_with_time_clamps_negative_remaining_budget() -> None:
    env = DummyEnv(position=2, destination=5, cost_time=7.5)
    state = build_state_ids_with_time(env, time_budget=5.0)
    assert state == (1, 4, 0.0)


def test_extended_vfa_bootstrap_target_zeroes_terminal_failure() -> None:
    critic = ExtendedVFA(n_node=4, time_budget=1.0, device="cpu")
    critic._forward_seq = lambda states, target=False: torch.tensor([[0.8]], dtype=torch.float32)  # type: ignore[method-assign]

    failed_episode = _episode_with_one_transition(prob=-0.2, done=0)
    failed_target = critic._bootstrap_target(failed_episode.sample(), travel_time_sum=1.5)
    assert failed_target[-1].item() == pytest.approx(0.0)

    success_episode = _episode_with_one_transition(prob=-0.2, done=1)
    success_target = critic._bootstrap_target(success_episode.sample(), travel_time_sum=0.5)
    assert success_target[-1].item() == pytest.approx(1.0)


def test_off_extended_vfa_varcon_uses_clipped_convex_mix() -> None:
    critic = OffExtendedVFA(n_node=4, time_budget=5.0, device="cpu", with_varcon=True)
    episode = _episode_with_one_transition(prob=-2.0, done=0)
    batch = episode.sample()
    pred = torch.tensor([[0.2]], dtype=torch.float32)
    next_val = torch.tensor([[0.8]], dtype=torch.float32)
    cur_log_prob = torch.tensor([[2.0]], dtype=torch.float32)

    target = critic._off_policy_target(pred, next_val, batch, cur_log_prob, seq_len=1)
    assert target[-1].item() == pytest.approx(0.8)


def test_off_policy_actor_uses_episodewise_importance_weights_and_replay_weights() -> None:
    policy = OffGeneralizedPG(n_node=4, time_budget=5.0, device="cpu")
    episode = EpisodeBuffer()
    episode.push(
        state=(0, 1, 3.0),
        action=2,
        next_state=(1, 1, 2.0),
        travel_time=0.5,
        mask=[0.0, 1.0, 0.0, 0.0],
        prob=torch.tensor(-0.2, dtype=torch.float32),
        done=0,
    )
    episode.push(
        state=(1, 1, 2.0),
        action=2,
        next_state=(2, 1, 1.0),
        travel_time=0.4,
        mask=[0.0, 1.0, 0.0, 0.0],
        prob=torch.tensor(-0.3, dtype=torch.float32),
        done=1,
    )

    cur_log_prob = torch.tensor([[-0.1], [-0.4]], dtype=torch.float32, requires_grad=True)
    policy_loss = policy.learn(
        [(episode, 0.9)],
        critic=None,
        cur_log_probs=[cur_log_prob],
        sample_weights=[0.5],
    )

    step_ratios = torch.exp(cur_log_prob.detach() - torch.tensor([[-0.2], [-0.3]], dtype=torch.float32))
    cumulative = torch.cumprod(step_ratios, dim=0)
    normalized = cumulative / cumulative.mean()
    expected = float(((-cur_log_prob.detach() * 0.9 * normalized).sum() * 0.5).item())
    assert policy_loss == pytest.approx(expected)
