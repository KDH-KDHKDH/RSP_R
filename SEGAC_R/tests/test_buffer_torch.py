import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import numpy as np
import torch
import torch.nn as nn

from utils.buffer import EpisodeBuffer, EpisodeReplayMemory, PrioritizedEpisodeReplayMemory
from utils.torch_utils import (
    CategoricalMasked,
    _state_tuple_to_tensors,
    hard_update,
    masked_softmax,
    soft_update,
)


def _make_episode(step_count: int = 2) -> EpisodeBuffer:
    episode = EpisodeBuffer()
    for step_index in range(step_count):
        episode.push(
            state=(step_index, 3, 10.0 - step_index),
            action=step_index + 1,
            next_state=(step_index + 1, 3, 9.0 - step_index),
            travel_time=1.5,
            mask=[1.0, 0.0, 1.0],
            prob=torch.tensor(-0.5),
            done=1 if step_index == step_count - 1 else 0,
        )
    return episode


def test_episode_buffer_preserves_transition_order():
    episode = _make_episode(step_count=3)
    batch = episode.sample()

    assert len(episode) == 3
    assert batch is not None
    assert list(batch.action) == [1, 2, 3]
    assert all(item.shape == (1,) for item in batch.prob)

    episode.clear()
    assert len(episode) == 0
    assert episode.sample() is None


def test_episode_replay_memory_push_sample_and_clear():
    replay = EpisodeReplayMemory(capacity=2)
    replay.push(_make_episode(1), cost_sum=1.0)
    replay.push(_make_episode(2), cost_sum=2.0)
    replay.push(_make_episode(3), cost_sum=3.0)

    samples = replay.sample(batch_size=5)
    assert len(replay) == 2
    assert len(samples) == 2
    assert all(isinstance(record[0], EpisodeBuffer) for record in samples)

    replay.clear()
    assert len(replay) == 0
    assert replay.sample(batch_size=3) == []


def test_prioritized_replay_sampling_and_priority_update():
    replay = PrioritizedEpisodeReplayMemory(capacity=3, prob_alpha=0.6)
    replay.push(_make_episode(1), cost_sum=1.0)
    replay.push(_make_episode(2), cost_sum=2.0)
    replay.push(_make_episode(3), cost_sum=3.0)

    samples, indices, weights = replay.sample(batch_size=2, beta=0.4)
    assert len(samples) == 2
    assert indices.shape == (2,)
    assert weights.shape == (2,)
    assert np.all(weights > 0)

    replay.update_priorities(indices=np.array([0, 1]), priorities=np.array([0.0, -2.0]))
    assert np.all(replay.priorities[:2] > 0)

    replay.clear()
    assert len(replay) == 0
    empty = replay.sample(batch_size=2)
    assert empty[0] == []


def test_state_tuple_to_tensors_shapes():
    cur_t, dst_t, rem_t = _state_tuple_to_tensors((1, 3, 8.5), torch.device("cpu"))
    assert cur_t.shape == (1,)
    assert dst_t.shape == (1,)
    assert rem_t.shape == (1, 1)
    assert rem_t.item() == 8.5


def test_masked_softmax_and_categorical_masked():
    logits = torch.tensor([[1.0, 2.0, 3.0]], dtype=torch.float32)
    mask = torch.tensor([[1.0, 0.0, 1.0]], dtype=torch.float32)

    probs = masked_softmax(logits, mask)
    assert probs.shape == (1, 3)
    assert torch.allclose(probs.sum(dim=1), torch.tensor([1.0]))
    assert probs[0, 1].item() == 0.0

    dist = CategoricalMasked(logits=logits, mask=mask)
    sampled = dist.sample()
    assert sampled.item() in {0, 2}
    assert dist.probs[0, 1].item() == 0.0
    assert dist.entropy().shape == (1,)


def test_hard_and_soft_update():
    source = nn.Linear(2, 2, bias=False)
    target = nn.Linear(2, 2, bias=False)

    with torch.no_grad():
        source.weight.fill_(2.0)
        target.weight.fill_(0.0)

    hard_update(target, source)
    assert torch.allclose(target.weight, torch.full_like(target.weight, 2.0))

    with torch.no_grad():
        source.weight.fill_(4.0)
        target.weight.fill_(2.0)

    soft_update(target, source, tau=0.25)
    assert torch.allclose(target.weight, torch.full_like(target.weight, 2.5))
