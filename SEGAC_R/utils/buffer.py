"""Episode-level replay buffers used by the trainer."""

from __future__ import annotations

from collections import namedtuple
from dataclasses import dataclass
import random
from typing import List

import numpy as np
import torch


TRANSITION = namedtuple(
    "Transition",
    ("state", "action", "next_state", "travel_time", "mask", "prob", "done"),
)


@dataclass(frozen=True)
class EpisodeRecord:
    episode: "EpisodeBuffer"
    travel_time_sum: float
    time_budget: float
    origin: int
    destination: int


def _normalize_sample_size(batch_size: int, available: int) -> int:
    return min(max(0, int(batch_size)), int(available))


def _coerce_log_prob(prob: torch.Tensor) -> torch.Tensor:
    if not isinstance(prob, torch.Tensor):
        raise TypeError("prob must be a torch.Tensor.")
    return prob.reshape(1).to(dtype=torch.float32)


class EpisodeBuffer:
    """Container for one complete episode.

    Each item is one transition. Sampling the buffer returns the episode in
    time order because policy/value updates depend on the full trajectory.
    """

    def __init__(self) -> None:
        self.memory: List[TRANSITION] = []

    def __len__(self) -> int:
        return len(self.memory)

    def clear(self) -> None:
        self.memory.clear()

    def push(
        self,
        state,
        action: int,
        next_state,
        travel_time: float,
        mask,
        prob: torch.Tensor,
        done: int,
    ) -> None:
        self.memory.append(
            TRANSITION(
                state=state,
                action=int(action),
                next_state=next_state,
                travel_time=float(travel_time),
                mask=mask,
                prob=_coerce_log_prob(prob),
                done=int(done),
            )
        )

    def sample(self):
        if not self.memory:
            return None
        return TRANSITION(*zip(*self.memory))


class EpisodeReplayMemory:
    """Uniform replay over complete episodes."""

    def __init__(self, capacity: int) -> None:
        self.capacity = int(capacity)
        self.memory: List[EpisodeRecord] = []
        self.position = 0

    def __len__(self) -> int:
        return len(self.memory)

    def _next_index(self) -> None:
        self.position = (self.position + 1) % self.capacity

    def push(
        self,
        episode: EpisodeBuffer,
        cost_sum: float,
        time_budget: float,
        origin: int,
        destination: int,
    ) -> None:
        record = EpisodeRecord(
            episode=episode,
            travel_time_sum=float(cost_sum),
            time_budget=float(time_budget),
            origin=int(origin),
            destination=int(destination),
        )
        if len(self.memory) < self.capacity:
            self.memory.append(record)
        else:
            self.memory[self.position] = record
        self._next_index()

    def sample(self, batch_size: int) -> list[EpisodeRecord]:
        sample_size = _normalize_sample_size(batch_size, len(self.memory))
        if sample_size == 0:
            return []
        return random.sample(self.memory, sample_size)

    def sample_for_destination(self, batch_size: int, *, destination: int) -> list[EpisodeRecord]:
        candidates = [
            record
            for record in self.memory
            if int(record.destination) == int(destination)
        ]
        sample_size = _normalize_sample_size(batch_size, len(candidates))
        if sample_size == 0:
            return []
        return random.sample(candidates, sample_size)

    def clear(self) -> None:
        self.position = 0
        self.memory.clear()


class PrioritizedEpisodeReplayMemory:
    """Prioritized replay over complete episodes."""

    def __init__(self, capacity: int, prob_alpha: float = 0.6, min_priority: float = 1e-6) -> None:
        self.capacity = int(capacity)
        self.prob_alpha = float(prob_alpha)
        self.min_priority = float(min_priority)
        self.memory: List[EpisodeRecord] = []
        self.priorities = np.zeros((self.capacity,), dtype=np.float32)
        self.position = 0

    def __len__(self) -> int:
        return len(self.memory)

    def _normalize_priority(self, priority: float) -> float:
        return max(float(priority), self.min_priority)

    def _active_priorities(self) -> np.ndarray:
        return self.priorities[: len(self.memory)]

    def push(
        self,
        episode: EpisodeBuffer,
        cost_sum: float,
        time_budget: float,
        origin: int,
        destination: int,
    ) -> None:
        record = EpisodeRecord(
            episode=episode,
            travel_time_sum=float(cost_sum),
            time_budget=float(time_budget),
            origin=int(origin),
            destination=int(destination),
        )
        if len(self.memory) < self.capacity:
            self.memory.append(record)
        else:
            self.memory[self.position] = record

        if len(self.memory) <= 1:
            priority = 1.0
        else:
            priority = float(self._active_priorities().max())
            priority = self._normalize_priority(priority)

        self.priorities[self.position] = priority
        self.position = (self.position + 1) % self.capacity

    def sample(
        self,
        batch_size: int,
        beta: float = 0.4,
        return_weights: bool = False,
    ) -> tuple[list[EpisodeRecord], np.ndarray] | tuple[list[EpisodeRecord], np.ndarray, np.ndarray]:
        if not self.memory:
            if return_weights:
                return [], np.array([], dtype=np.int64), np.array([], dtype=np.float32)
            return [], np.array([], dtype=np.int64)

        sample_size = _normalize_sample_size(batch_size, len(self.memory))
        priorities = self._active_priorities().copy()
        priorities = np.maximum(priorities, self.min_priority)
        probs = priorities ** self.prob_alpha
        probs = probs / probs.sum()

        indices = np.random.choice(len(self.memory), sample_size, replace=False, p=probs)
        samples = [self.memory[int(index)] for index in indices]
        indices = indices.astype(np.int64)

        if not return_weights:
            return samples, indices

        total = len(self.memory)
        weights = (total * probs[indices]) ** (-float(beta))
        weights = (weights / weights.max()).astype(np.float32)
        return samples, indices, weights

    def sample_for_destination(
        self,
        batch_size: int,
        *,
        destination: int,
        beta: float = 0.4,
        return_weights: bool = False,
    ) -> tuple[list[EpisodeRecord], np.ndarray] | tuple[list[EpisodeRecord], np.ndarray, np.ndarray]:
        candidate_indices = [
            index
            for index, record in enumerate(self.memory)
            if int(record.destination) == int(destination)
        ]
        if not candidate_indices:
            if return_weights:
                return [], np.array([], dtype=np.int64), np.array([], dtype=np.float32)
            return [], np.array([], dtype=np.int64)
        sample_size = _normalize_sample_size(batch_size, len(candidate_indices))
        priorities = self._active_priorities()[candidate_indices].copy()
        priorities = np.maximum(priorities, self.min_priority)
        probs = priorities ** self.prob_alpha
        probs = probs / probs.sum()
        local_indices = np.random.choice(len(candidate_indices), sample_size, replace=False, p=probs)
        indices = np.asarray([candidate_indices[int(index)] for index in local_indices], dtype=np.int64)
        samples = [self.memory[int(index)] for index in indices]
        if not return_weights:
            return samples, indices
        total = len(candidate_indices)
        weights = (total * probs[local_indices]) ** (-float(beta))
        weights = (weights / weights.max()).astype(np.float32)
        return samples, indices, weights

    def update_priorities(self, indices: np.ndarray, priorities: np.ndarray) -> None:
        for index, priority in zip(indices, priorities):
            self.priorities[int(index)] = self._normalize_priority(float(priority))

    def clear(self) -> None:
        self.position = 0
        self.memory.clear()
        self.priorities.fill(0.0)
