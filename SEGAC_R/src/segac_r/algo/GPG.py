"""Policy-gradient learners used by SEGAC_R."""

from __future__ import annotations

from typing import Any, List

import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions import Categorical

from utils.buffer import EpisodeRecord
from utils.is_utils import rau_from_logp
from utils.models import Policy
from utils.torch_utils import _state_tuple_to_tensors


def _mask_to_tensor(mask: Any, device: torch.device) -> torch.Tensor:
    return torch.as_tensor(mask, dtype=torch.float32, device=device).view(1, -1)


def _sample_weight(sample_weights, index: int, device: torch.device) -> torch.Tensor | None:
    if sample_weights is None:
        return None
    return torch.as_tensor(float(sample_weights[index]), dtype=torch.float32, device=device)


class GeneralizedPG(nn.Module):
    """On-policy generalized policy gradient learner."""

    def __init__(
        self,
        n_node: int,
        time_budget: float,
        learning_rate: float = 1e-2,
        device: str = "cpu",
        emb_dim: int = 32,
        layer_size: int = 128,
        dropout_p: float = 0.1,
    ) -> None:
        super().__init__()
        self.time_budget = float(time_budget)
        self.device = torch.device(device)
        self.n_node = int(n_node)
        self.policy = Policy(
            n_node=self.n_node,
            emb_dim=int(emb_dim),
            layer_size=int(layer_size),
            dropout_p=float(dropout_p),
        ).to(self.device)
        self.optimizer = optim.Adam(self.policy.parameters(), lr=float(learning_rate))

    def _distribution(self, state: tuple[int, int, float], mask) -> Categorical:
        cur_t, dst_t, t_t = _state_tuple_to_tensors(state, self.device)
        mask_t = _mask_to_tensor(mask, self.device)
        logits = self.policy(cur_t, dst_t, t_t) + (mask_t - 1.0) * 1e5
        return Categorical(logits=logits)

    def _episode_batch(self, episode_record: EpisodeRecord):
        episode, travel_time_sum = episode_record
        batch = episode.sample()
        if batch is None or len(episode) <= 0:
            return None, None, 0
        return batch, float(travel_time_sum), len(episode)

    def _episode_log_probs_from_current_policy(self, batch, seq_len: int) -> torch.Tensor:
        log_probs = []
        for step_index in range(seq_len):
            state = batch.state[step_index]
            action = int(batch.action[step_index])
            mask = batch.mask[step_index]
            log_probs.append(self.get_log_prob(state, mask, action).view(1, 1))
        return torch.cat(log_probs, dim=0)

    def _baseline(self, batch, critic) -> float:
        if critic is None:
            return 0.1
        cur_t, dst_t, t_t = _state_tuple_to_tensors(batch.state[0], self.device)
        return max(0.1, float(critic.model(cur_t, dst_t, t_t).item()))

    def _advantage(self, batch, travel_time_sum: float, critic) -> torch.Tensor:
        baseline = self._baseline(batch, critic)
        done_last = int(batch.done[-1])
        success = (done_last == 1) and (float(travel_time_sum) <= self.time_budget)
        return torch.tensor(
            [(1.0 if success else 0.0) - baseline],
            dtype=torch.float32,
            device=self.device,
        )

    def select_action(self, state: tuple[int, int, float], mask) -> tuple[int, torch.Tensor]:
        """Sample one legal next node and return its 1-based id plus log-prob."""

        dist = self._distribution(state, mask)
        action_0idx = dist.sample()
        log_prob = dist.log_prob(action_0idx)
        return int(action_0idx.item()) + 1, log_prob.reshape(())

    def get_log_prob(
        self,
        state: tuple[int, int, float],
        mask,
        action_1idx: int,
    ) -> torch.Tensor:
        """Return the current-policy log-prob for a fixed 1-based action."""

        dist = self._distribution(state, mask)
        action_0idx = torch.as_tensor([int(action_1idx) - 1], dtype=torch.long, device=self.device)
        return dist.log_prob(action_0idx).reshape(())

    def learn(
        self,
        episodes: List[EpisodeRecord],
        critic=None,
        now_prob: bool = False,
        **kwargs,
    ) -> float:
        """Update the policy on a batch of episodes."""

        losses: List[torch.Tensor] = []
        for episode_record in episodes:
            batch, travel_time_sum, seq_len = self._episode_batch(episode_record)
            if batch is None:
                continue

            if now_prob:
                log_prob_tensor = self._episode_log_probs_from_current_policy(batch, seq_len)
            else:
                log_prob_tensor = torch.cat(batch.prob).view(seq_len, -1).to(self.device)

            advantage = self._advantage(batch, travel_time_sum, critic)
            losses.append((-log_prob_tensor * advantage.detach()).sum().view(1, -1))

        if not losses:
            return 0.0

        self.optimizer.zero_grad()
        loss = torch.cat(losses).mean()
        loss.backward()
        self.optimizer.step()
        return float(loss.item())


class OffGeneralizedPG(GeneralizedPG):
    """Off-policy learner with trajectory-level normalized importance sampling."""

    @staticmethod
    def _episode_importance_weights(
        cur_log_prob: torch.Tensor,
        old_log_prob: torch.Tensor,
    ) -> torch.Tensor:
        step_ratios = rau_from_logp(cur_log_prob, old_log_prob, clip_log=2.0).view(-1, 1)
        cumulative = torch.cumprod(step_ratios, dim=0)
        normalized = cumulative / cumulative.mean().clamp_min(1e-12)
        return normalized.clamp(max=5.0)

    def get_cur_log_probs(self, episodes: List[EpisodeRecord]) -> List[torch.Tensor]:
        """Recompute current-policy log-prob sequences for every sampled episode."""

        cur_log_probs = []
        for episode_record in episodes:
            batch, _travel_time_sum, seq_len = self._episode_batch(episode_record)
            if batch is None:
                cur_log_probs.append(torch.zeros((0, 1), device=self.device))
                continue
            cur_log_probs.append(self._episode_log_probs_from_current_policy(batch, seq_len))
        return cur_log_probs

    def learn(
        self,
        episodes: List[EpisodeRecord],
        critic=None,
        **kwargs,
    ) -> float:
        """Update the policy with WIS-normalized trajectory weights."""

        cur_log_probs = kwargs.get("cur_log_probs")
        if cur_log_probs is None:
            raise ValueError("OffGeneralizedPG.learn requires `cur_log_probs`.")
        if len(cur_log_probs) != len(episodes):
            raise ValueError("`cur_log_probs` length must match `episodes`.")
        sample_weights = kwargs.get("sample_weights")
        if sample_weights is not None and len(sample_weights) != len(episodes):
            raise ValueError("`sample_weights` length must match `episodes`.")

        losses = []

        for index, (episode_record, cur_log_prob) in enumerate(zip(episodes, cur_log_probs)):
            batch, travel_time_sum, seq_len = self._episode_batch(episode_record)
            if batch is None:
                continue

            old_log_prob = torch.cat(batch.prob).view(seq_len, -1).to(self.device)
            cur_log_prob = cur_log_prob.to(self.device).view(seq_len, -1)
            correction = self._episode_importance_weights(cur_log_prob, old_log_prob)
            advantage = self._advantage(batch, travel_time_sum, critic)
            weighted_loss = (-cur_log_prob * advantage.detach() * correction.detach()).sum()
            replay_weight = _sample_weight(sample_weights, index, self.device)
            if replay_weight is not None:
                weighted_loss = weighted_loss * replay_weight.detach()
            losses.append(weighted_loss.view(1, -1))

        if not losses:
            return 0.0

        self.optimizer.zero_grad()
        loss = torch.cat(losses).mean()
        loss.backward()
        self.optimizer.step()
        return float(loss.item())
