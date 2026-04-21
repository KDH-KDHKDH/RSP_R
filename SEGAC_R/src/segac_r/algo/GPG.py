"""Policy-gradient learners used by SEGAC_R.

This module is kept close to the upstream SEGAC implementation:

- one-hot state input
- actor objective based on `1{travel_time < T} - baseline`
- off-policy correction via cumulative importance ratios
- optional WIS normalization, explicit in the trainer config
"""

from __future__ import annotations

from typing import List

import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions import Categorical

from utils.buffer import EpisodeRecord
from utils.models import Policy, state_batch_to_tensor, state_vector_to_tensor

WITH_WIS = False


def _mask_to_tensor(mask, device: torch.device) -> torch.Tensor:
    return torch.as_tensor(mask, dtype=torch.float32, device=device).view(1, -1)


def _action_tensor(action_1idx, device: torch.device) -> torch.Tensor:
    return torch.as_tensor(action_1idx, dtype=torch.float32, device=device).view(-1)


class GeneralizedPG(nn.Module):
    """On-policy generalized policy gradient learner."""

    def __init__(
        self,
        n_node: int,
        time_budget: float,
        learning_rate: float = 1e-2,
        device: str = "cpu",
        layer_size: int = 128,
        dropout_p: float = 0.6,
        use_episode_budget: bool = True,
        with_wis: bool | None = None,
    ) -> None:
        super().__init__()
        del dropout_p  # upstream architecture keeps dropout fixed at 0.6
        self.time_budget = float(time_budget)
        self.device = torch.device(device)
        self.n_node = int(n_node)
        self.state_size = int(n_node) * 2 + 1
        self.use_episode_budget = bool(use_episode_budget)
        self.with_wis = bool(WITH_WIS if with_wis is None else with_wis)
        self.policy = Policy(
            state_size=self.state_size,
            layer_size=int(layer_size),
            action_size=self.n_node,
        ).to(self.device)
        self.optimizer = optim.Adam(self.policy.parameters(), lr=float(learning_rate))

    def _distribution(self, state, mask) -> Categorical:
        logits = self.policy(state_vector_to_tensor(state, self.device)) + (_mask_to_tensor(mask, self.device) - 1.0) * 1e5
        return Categorical(logits=logits)

    def _episode_batch(self, episode_record: EpisodeRecord):
        if isinstance(episode_record, EpisodeRecord):
            episode = episode_record.episode
            travel_time_sum = float(episode_record.travel_time_sum)
            time_budget = float(episode_record.time_budget) if self.use_episode_budget else float(self.time_budget)
        elif isinstance(episode_record, tuple) and len(episode_record) >= 3:
            episode, travel_time_sum, time_budget = episode_record[:3]
            travel_time_sum = float(travel_time_sum)
            time_budget = float(time_budget)
        elif isinstance(episode_record, tuple) and len(episode_record) >= 2:
            episode, travel_time_sum = episode_record[:2]
            travel_time_sum = float(travel_time_sum)
            time_budget = float(self.time_budget)
        else:
            raise TypeError("invalid episode_record payload")
        batch = episode.sample()
        if batch is None or len(episode) <= 0:
            return None, None, 0, None
        return batch, float(travel_time_sum), len(episode), float(time_budget)

    def _episode_log_probs_from_current_policy(self, batch, seq_len: int) -> torch.Tensor:
        state_tensor = state_batch_to_tensor(batch.state, self.device).view(seq_len, -1)
        action_tensor = _action_tensor(batch.action, self.device).view(seq_len, -1)
        mask_tensor = state_batch_to_tensor(batch.mask, self.device).view(seq_len, -1)
        return self.get_log_prob(state_tensor, mask_tensor, action_tensor).view(seq_len, -1)

    def _baseline(self, batch, critic) -> torch.Tensor:
        if critic is None:
            return torch.tensor([0.1], dtype=torch.float32, device=self.device)
        state_tensor = state_vector_to_tensor(batch.state[0], self.device)
        bp = critic.model(state_tensor)
        return torch.where(bp < 0.1, torch.full_like(bp, 0.1), bp)

    def _reward(self, travel_time_sum: float, episode_time_budget: float, critic, batch) -> torch.Tensor:
        baseline = self._baseline(batch, critic)
        err_time = torch.tensor([float(episode_time_budget) - float(travel_time_sum)], dtype=torch.float32, device=self.device)
        return (err_time > 0.0).to(dtype=torch.float32) - baseline

    def select_action(self, state, mask) -> tuple[int, torch.Tensor]:
        dist = self._distribution(state, mask)
        action_0idx = dist.sample()
        log_prob = dist.log_prob(action_0idx)
        return int(action_0idx.item()) + 1, log_prob.reshape(())

    def get_log_prob(self, state, mask, action_1idx) -> torch.Tensor:
        if isinstance(state, torch.Tensor):
            state_tensor = state.to(self.device, dtype=torch.float32).view(-1, self.state_size)
        else:
            state_tensor = state_batch_to_tensor(state, self.device).view(-1, self.state_size)
        if isinstance(mask, torch.Tensor):
            mask_tensor = mask.to(self.device, dtype=torch.float32).view(-1, self.n_node)
        else:
            mask_tensor = state_batch_to_tensor(mask, self.device).view(-1, self.n_node)
        logits = self.policy(state_tensor) + (mask_tensor - 1.0) * 1e5
        dist = Categorical(logits=logits)
        action_tensor = _action_tensor(action_1idx, self.device).view(-1) - 1
        return dist.log_prob(action_tensor.long())

    def learn(
        self,
        episodes: List[EpisodeRecord],
        critic=None,
        now_prob: bool = False,
        **kwargs,
    ) -> float:
        del kwargs
        losses: List[torch.Tensor] = []
        for episode_record in episodes:
            batch, travel_time_sum, seq_len, episode_time_budget = self._episode_batch(episode_record)
            if batch is None:
                continue

            if now_prob:
                log_prob_tensor = self._episode_log_probs_from_current_policy(batch, seq_len)
            else:
                log_prob_tensor = torch.cat(batch.prob).view(seq_len, -1).to(self.device)

            reward = self._reward(travel_time_sum, float(episode_time_budget), critic, batch)
            losses.append((-log_prob_tensor * reward.detach()).sum().view(1, -1))

        if not losses:
            return 0.0

        self.optimizer.zero_grad()
        loss = torch.cat(losses).mean()
        loss.backward()
        self.optimizer.step()
        return float(loss.item())


class OffGeneralizedPG(GeneralizedPG):
    """Off-policy learner with optional WIS-normalized trajectory weights."""

    def get_cur_log_probs(self, episodes: List[EpisodeRecord]) -> List[torch.Tensor]:
        cur_log_probs = []
        for episode_record in episodes:
            batch, _travel_time_sum, seq_len, _episode_time_budget = self._episode_batch(episode_record)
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
        cur_log_probs = kwargs.get("cur_log_probs")
        if cur_log_probs is None:
            raise ValueError("OffGeneralizedPG.learn requires `cur_log_probs`.")
        if len(cur_log_probs) != len(episodes):
            raise ValueError("`cur_log_probs` length must match `episodes`.")

        losses: List[torch.Tensor] = []
        for episode_record, cur_log_prob in zip(episodes, cur_log_probs):
            batch, travel_time_sum, seq_len, episode_time_budget = self._episode_batch(episode_record)
            if batch is None:
                continue

            old_log_prob = torch.cat(batch.prob).view(seq_len, -1).to(self.device)
            cur_log_prob = cur_log_prob.to(self.device).view(seq_len, -1)
            rau = torch.exp(cur_log_prob) / torch.exp(old_log_prob)
            rau = torch.cumprod(rau, dim=0)
            if self.with_wis:
                rau = rau / rau.mean()

            reward = self._reward(travel_time_sum, float(episode_time_budget), critic, batch)
            losses.append((-cur_log_prob * reward.detach() * rau.detach()).sum().view(1, -1))

        if not losses:
            return 0.0

        self.optimizer.zero_grad()
        loss = torch.cat(losses).mean()
        loss.backward()
        self.optimizer.step()
        return float(loss.item())
