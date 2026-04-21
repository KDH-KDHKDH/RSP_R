"""Neural-network blocks used by SEGAC_R.

The maintained formal path now follows the upstream SEGAC repository:

- state = one-hot(current) + one-hot(destination) + remaining_time
- actor / critic are plain MLPs
- dropout probability is kept at 0.6 as in the original repo
"""

from __future__ import annotations

from typing import Sequence

import numpy as np
import torch
import torch.nn as nn

from .env_sota import Env
from .torch_utils import weights_init_


def build_state_ids_with_time(env: Env, time_budget: float) -> list[float]:
    """Build the upstream one-hot state vector plus remaining time."""

    remaining_time = max(float(time_budget) - float(env.cost_time), 0.0)
    if hasattr(env, "get_agent_obs_onehot"):
        return list(env.get_agent_obs_onehot()) + [remaining_time]

    n_node = getattr(getattr(env, "map_info", None), "n_node", None)
    if n_node is None:
        n_node = max(int(getattr(env, "position")), int(getattr(env, "destination")))
    position_onehot = np.eye(int(n_node), dtype=np.float32)[int(env.position) - 1]
    destination_onehot = np.eye(int(n_node), dtype=np.float32)[int(env.destination) - 1]
    return list(position_onehot) + list(destination_onehot) + [remaining_time]


def state_vector_to_tensor(state: Sequence[float], device: torch.device) -> torch.Tensor:
    """Convert one flat state vector into a batched float tensor."""

    return torch.as_tensor(np.asarray(state), dtype=torch.float32, device=device).view(1, -1)


def state_batch_to_tensor(states, device: torch.device) -> torch.Tensor:
    """Convert a list of flat state vectors into a float tensor batch."""

    return torch.as_tensor(np.asarray(states), dtype=torch.float32, device=device)


class Policy(nn.Module):
    """Policy network producing action logits."""

    def __init__(self, state_size: int, layer_size: int = 128, action_size: int | None = None) -> None:
        super().__init__()
        action_dim = int(state_size if action_size is None else action_size)
        self.seq = nn.Sequential(
            nn.Linear(int(state_size), int(layer_size)),
            nn.Dropout(p=0.6),
            nn.ReLU(),
            nn.Linear(int(layer_size), action_dim),
        )
        self.apply(weights_init_)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.seq(x)


class Probability(nn.Module):
    """Critic head that outputs a scalar probability in `[0, 1]`."""

    def __init__(self, state_size: int, layer_size: int = 128) -> None:
        super().__init__()
        self.seq = nn.Sequential(
            nn.Linear(int(state_size), int(layer_size)),
            nn.Dropout(p=0.6),
            nn.ReLU(),
            nn.Linear(int(layer_size), 1),
        )
        self.apply(weights_init_)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return torch.sigmoid(self.seq(x))


class Critic(nn.Module):
    """Gaussian critic head kept for compatibility experiments."""

    def __init__(self, state_size: int, layer_size: int = 128) -> None:
        super().__init__()
        self.seq_mu = nn.Sequential(
            nn.Linear(int(state_size), int(layer_size)),
            nn.Dropout(p=0.6),
            nn.ReLU(),
            nn.Linear(int(layer_size), 1),
        )
        self.seq_log_var = nn.Sequential(
            nn.Linear(int(state_size), int(layer_size)),
            nn.Dropout(p=0.6),
            nn.ReLU(),
            nn.Linear(int(layer_size), 1),
        )
        self.apply(weights_init_)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        return self.seq_mu(x), self.seq_log_var(x)
