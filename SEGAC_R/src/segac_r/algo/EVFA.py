"""Value-function modules used as baselines for the policy gradient."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Optional

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim

from utils.buffer import EpisodeRecord
from utils.is_utils import rau_from_logp
from utils.models import Probability
from utils.torch_utils import _state_tuple_to_tensors, soft_update


@dataclass
class EVFAStats:
    """Compact training stats returned by the value learner."""

    loss: float
    bp_mean: float


class ExtendedVFA(nn.Module):
    """On-policy baseline learner."""

    def __init__(
        self,
        n_node: int,
        time_budget: float,
        learning_rate: float = 1e-3,
        tau: float = 0.01,
        device: str = "cpu",
        loss_type: str = "mse",
        with_varcon: bool = True,
        emb_dim: int = 32,
        layer_size: int = 128,
        dropout_p: float = 0.1,
    ) -> None:
        super().__init__()
        self.device = torch.device(device)
        self.n_node = int(n_node)
        self.time_budget = float(time_budget)
        self.tau = float(tau)
        self.with_varcon = bool(with_varcon)

        self.loss_type = str(loss_type).lower()
        if self.loss_type not in ("mse", "bce"):
            raise ValueError(f"loss_type must be 'mse' or 'bce', got {loss_type}")

        self.model = Probability(
            n_node=self.n_node,
            emb_dim=int(emb_dim),
            layer_size=int(layer_size),
            dropout_p=float(dropout_p),
        ).to(self.device)
        self.target_model = Probability(
            n_node=self.n_node,
            emb_dim=int(emb_dim),
            layer_size=int(layer_size),
            dropout_p=float(dropout_p),
        ).to(self.device)
        self.target_model.load_state_dict(self.model.state_dict())
        self.opt = optim.Adam(self.model.parameters(), lr=float(learning_rate))

    def _loss(self, pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        if self.loss_type == "mse":
            return F.mse_loss(pred, target)
        return F.binary_cross_entropy(pred, torch.clamp(target, 0.0, 1.0))

    def _forward_seq(self, states: List[Any], target: bool = False) -> torch.Tensor:
        model = self.target_model if target else self.model
        values = []
        for state in states:
            cur_t, dst_t, t_t = _state_tuple_to_tensors(state, self.device)
            values.append(model(cur_t, dst_t, t_t))
        return torch.cat(values, dim=0)

    def _episode_batch(self, episode_record: EpisodeRecord):
        episode, travel_time_sum = episode_record
        batch = episode.sample()
        if batch is None or len(episode) <= 0:
            return None, None, 0
        return batch, float(travel_time_sum), len(episode)

    def _bootstrap_target(self, batch, travel_time_sum: float) -> torch.Tensor:
        with torch.no_grad():
            target = self._forward_seq(list(batch.next_state), target=True)
            reached_destination = int(batch.done[-1]) == 1
            within_budget = float(travel_time_sum) <= self.time_budget
            is_terminal = reached_destination or int(batch.done[-1]) != 0 or not within_budget
            if is_terminal:
                target[-1] = 1.0 if reached_destination and within_budget else 0.0
        return target

    def _pack_learning_items(self, episodes: List[EpisodeRecord]):
        packed = []
        for episode_record in episodes:
            batch, travel_time_sum, _seq_len = self._episode_batch(episode_record)
            if batch is None:
                continue
            pred = self._forward_seq(list(batch.state), target=False)
            target = self._bootstrap_target(batch, travel_time_sum)
            packed.append((batch, pred, target))
        return packed

    def learn(self, episodes: List[EpisodeRecord]) -> EVFAStats:
        if not episodes:
            return EVFAStats(loss=0.0, bp_mean=0.0)

        packed = self._pack_learning_items(episodes)
        if not packed:
            return EVFAStats(loss=0.0, bp_mean=0.0)

        losses = [self._loss(pred, target.detach()) for _batch, pred, target in packed]
        first_state_values = [pred[0:1].detach() for _batch, pred, _target in packed]

        self.opt.zero_grad()
        total_loss = torch.stack(losses).mean()
        total_loss.backward()
        self.opt.step()
        soft_update(self.target_model, self.model, tau=self.tau)

        bp_mean = float(torch.cat(first_state_values, dim=0).mean().item()) if first_state_values else 0.0
        return EVFAStats(loss=float(total_loss.item()), bp_mean=bp_mean)


class OffExtendedVFA(ExtendedVFA):
    """Off-policy baseline learner with importance-weighted targets."""

    @staticmethod
    def _sample_weight(sample_weights, index: int, device: torch.device) -> torch.Tensor | None:
        if sample_weights is None:
            return None
        return torch.as_tensor(float(sample_weights[index]), dtype=torch.float32, device=device)

    def _off_policy_target(
        self,
        pred: torch.Tensor,
        next_val: torch.Tensor,
        batch,
        cur_log_prob: torch.Tensor,
        seq_len: int,
    ) -> torch.Tensor:
        old_log_prob = torch.cat(batch.prob).view(seq_len, -1).to(self.device)
        step_ratios = rau_from_logp(cur_log_prob, old_log_prob, clip_log=2.0).view(seq_len, -1)
        correction = step_ratios.clamp(max=1.0)
        if self.with_varcon:
            return correction * next_val + (1.0 - correction) * pred
        return correction * next_val

    def learn(
        self,
        episodes: List[EpisodeRecord],
        cur_log_probs: Optional[List[torch.Tensor]] = None,
        sample_weights=None,
    ) -> tuple[EVFAStats, np.ndarray]:
        if not episodes:
            return EVFAStats(loss=0.0, bp_mean=0.0), np.zeros((0,), dtype=np.float32)
        if cur_log_probs is None:
            raise ValueError("OffExtendedVFA.learn requires `cur_log_probs`.")
        if len(cur_log_probs) != len(episodes):
            raise ValueError("`cur_log_probs` length must match `episodes`.")
        if sample_weights is not None and len(sample_weights) != len(episodes):
            raise ValueError("`sample_weights` length must match `episodes`.")

        losses: List[torch.Tensor] = []
        first_state_values: List[torch.Tensor] = []
        priorities: List[float] = []

        for index, (episode_record, cur_log_prob) in enumerate(zip(episodes, cur_log_probs)):
            batch, travel_time_sum, seq_len = self._episode_batch(episode_record)
            if batch is None:
                continue

            pred = self._forward_seq(list(batch.state), target=False)
            next_val = self._bootstrap_target(batch, travel_time_sum)
            cur_log_prob = cur_log_prob.to(self.device).view(seq_len, -1)
            target = self._off_policy_target(pred, next_val, batch, cur_log_prob, seq_len)

            raw_loss = self._loss(pred, target.detach())
            replay_weight = self._sample_weight(sample_weights, index, self.device)
            loss = raw_loss if replay_weight is None else raw_loss * replay_weight.detach()
            losses.append(loss)
            first_state_values.append(pred[0:1].detach())
            priorities.append(float(raw_loss.detach().view(()).item()) + 1e-6)

        if not losses:
            return EVFAStats(loss=0.0, bp_mean=0.0), np.zeros((0,), dtype=np.float32)

        self.opt.zero_grad()
        total_loss = torch.stack(losses).mean()
        total_loss.backward()
        self.opt.step()
        soft_update(self.target_model, self.model, tau=self.tau)

        bp_mean = float(torch.cat(first_state_values, dim=0).mean().item()) if first_state_values else 0.0
        stats = EVFAStats(loss=float(total_loss.item()), bp_mean=bp_mean)
        return stats, np.asarray(priorities, dtype=np.float32)
