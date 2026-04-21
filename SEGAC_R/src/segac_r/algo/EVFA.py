"""Value-function modules used as baselines for the policy gradient.

The maintained implementation follows the upstream SEGAC critic semantics:

- one-hot state input
- target model for on-policy bootstrap
- off-policy target uses stepwise importance ratio
- optional variance-control convex mix
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim

from utils.buffer import EpisodeRecord
from utils.models import Probability, state_batch_to_tensor
from utils.torch_utils import soft_update

WITH_VARCON = False


@dataclass
class EVFAStats:
    loss: float
    bp_mean: float


class ExtendedVFA(nn.Module):
    """On-policy critic."""

    def __init__(
        self,
        n_node: int,
        time_budget: float,
        learning_rate: float = 1e-2,
        tau: float = 0.1,
        device: str = "cpu",
        loss_type: str = "mse",
        with_varcon: bool = True,
        layer_size: int = 128,
        dropout_p: float = 0.6,
        use_episode_budget: bool = True,
    ) -> None:
        super().__init__()
        del dropout_p  # upstream architecture keeps dropout fixed at 0.6
        self.device = torch.device(device)
        self.n_node = int(n_node)
        self.time_budget = float(time_budget)
        self.tau = float(tau)
        self.with_varcon = bool(with_varcon)
        self.use_episode_budget = bool(use_episode_budget)

        self.loss_type = str(loss_type).lower()
        if self.loss_type not in ("mse", "bce"):
            raise ValueError(f"loss_type must be 'mse' or 'bce', got {loss_type}")

        state_size = self.n_node * 2 + 1
        self.model = Probability(state_size=state_size, layer_size=int(layer_size)).to(self.device)
        self.target_model = Probability(state_size=state_size, layer_size=int(layer_size)).to(self.device)
        self.target_model.load_state_dict(self.model.state_dict())
        self.opt = optim.Adam(self.model.parameters(), lr=float(learning_rate))

    def _loss(self, pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        if self.loss_type == "mse":
            return F.mse_loss(pred, target)
        return F.binary_cross_entropy(pred, torch.clamp(target, 0.0, 1.0))

    def _forward_seq(self, states, target: bool = False) -> torch.Tensor:
        model = self.target_model if target else self.model
        return model(state_batch_to_tensor(states, self.device))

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

    def _bootstrap_target(self, batch, travel_time_sum: float, episode_time_budget: float) -> torch.Tensor:
        with torch.no_grad():
            next_val = self._forward_seq(list(batch.next_state), target=True)
            if int(batch.done[-1]) == 1 and float(travel_time_sum) < float(episode_time_budget):
                next_val[-1] = 1.0
        return next_val

    def learn(self, episodes: List[EpisodeRecord]) -> EVFAStats:
        if not episodes:
            return EVFAStats(loss=0.0, bp_mean=0.0)

        losses: List[torch.Tensor] = []
        first_state_values: List[torch.Tensor] = []

        for episode_record in episodes:
            batch, travel_time_sum, _seq_len, episode_time_budget = self._episode_batch(episode_record)
            if batch is None:
                continue

            state_tensor = state_batch_to_tensor(batch.state, self.device)
            pred = self.model(state_tensor)
            target = self._bootstrap_target(batch, travel_time_sum, float(episode_time_budget))
            losses.append(self._loss(pred, target.detach()).view(1, -1))
            first_state_values.append(pred[0:1].detach())

        if not losses:
            return EVFAStats(loss=0.0, bp_mean=0.0)

        self.opt.zero_grad()
        total_loss = torch.cat(losses).mean()
        total_loss.backward()
        self.opt.step()
        soft_update(self.target_model, self.model, tau=self.tau)

        bp_mean = float(torch.cat(first_state_values, dim=0).mean().item()) if first_state_values else 0.0
        return EVFAStats(loss=float(total_loss.item()), bp_mean=bp_mean)


class OffExtendedVFA(ExtendedVFA):
    """Off-policy critic."""

    def __init__(self, *args, with_varcon: bool = True, **kwargs) -> None:
        super().__init__(*args, with_varcon=with_varcon, **kwargs)
        self.with_varcon = bool(WITH_VARCON if with_varcon is None else with_varcon)

    def _off_policy_target(
        self,
        pred: torch.Tensor,
        next_val: torch.Tensor,
        batch,
        cur_log_prob: torch.Tensor,
        seq_len: int,
    ) -> torch.Tensor:
        old_log_prob = torch.cat(batch.prob).view(seq_len, -1).to(self.device)
        rau = torch.exp(cur_log_prob) / torch.exp(old_log_prob)
        if self.with_varcon:
            return rau * next_val + (1.0 - rau) * pred
        return rau * next_val

    def learn(
        self,
        episodes: List[EpisodeRecord],
        cur_log_probs: Optional[List[torch.Tensor]] = None,
        sample_weights=None,
    ) -> tuple[EVFAStats, np.ndarray]:
        del sample_weights
        if not episodes:
            return EVFAStats(loss=0.0, bp_mean=0.0), np.zeros((0,), dtype=np.float32)
        if cur_log_probs is None:
            raise ValueError("OffExtendedVFA.learn requires `cur_log_probs`.")
        if len(cur_log_probs) != len(episodes):
            raise ValueError("`cur_log_probs` length must match `episodes`.")

        losses: List[torch.Tensor] = []
        first_state_values: List[torch.Tensor] = []
        priorities: List[float] = []

        for episode_record, cur_log_prob in zip(episodes, cur_log_probs):
            batch, travel_time_sum, seq_len, episode_time_budget = self._episode_batch(episode_record)
            if batch is None:
                continue

            state_tensor = state_batch_to_tensor(batch.state, self.device)
            next_state_tensor = state_batch_to_tensor(batch.next_state, self.device)
            pred = self.model(state_tensor)
            next_val = self.model(next_state_tensor)
            if int(batch.done[-1]) == 1 and float(travel_time_sum) < float(episode_time_budget):
                next_val[-1] = 1.0

            cur_log_prob = cur_log_prob.to(self.device).view(seq_len, -1)
            target = self._off_policy_target(pred, next_val, batch, cur_log_prob, seq_len)

            loss = self._loss(pred, target.detach()).view(())
            losses.append(loss.view(1, -1))
            first_state_values.append(pred[0:1].detach())
            priorities.append(float(loss.detach().item()) + 1e-8)

        if not losses:
            return EVFAStats(loss=0.0, bp_mean=0.0), np.zeros((0,), dtype=np.float32)

        self.opt.zero_grad()
        total_loss = torch.cat(losses).mean()
        total_loss.backward()
        self.opt.step()

        bp_mean = float(torch.cat(first_state_values, dim=0).mean().item()) if first_state_values else 0.0
        return EVFAStats(loss=float(total_loss.item()), bp_mean=bp_mean), np.asarray(priorities, dtype=np.float32)
