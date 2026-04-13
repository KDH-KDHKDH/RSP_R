"""Neural-network blocks used by SEGAC_R."""

from __future__ import annotations

import torch
import torch.nn as nn

from .env_sota import Env
from .torch_utils import weights_init_


def build_state_ids_with_time(env: Env, time_budget: float) -> tuple[int, int, float]:
    """Build the compact state tuple consumed by the neural models.

    Output fields:
    - current node id, 0-based
    - destination node id, 0-based
    - remaining time budget
    """

    current_node_id = int(env.position) - 1
    destination_node_id = int(env.destination) - 1
    time_remaining = max(float(time_budget) - float(env.cost_time), 0.0)
    return current_node_id, destination_node_id, time_remaining


class _BaseEmbeddingNet(nn.Module):
    """Shared state encoder for policy and value networks."""

    def __init__(
        self,
        n_node: int,
        emb_dim: int = 32,
        layer_size: int = 128,
        dropout_p: float = 0.1,
    ) -> None:
        super().__init__()
        self.n_node = int(n_node)
        self.embedding = nn.Embedding(self.n_node, int(emb_dim))
        self.hidden = nn.Sequential(
            nn.Linear(2 * int(emb_dim) + 1, int(layer_size)),
            nn.Dropout(p=float(dropout_p)),
            nn.ReLU(),
        )

    def _concat_state_features(
        self,
        cur_id: torch.Tensor,
        dst_id: torch.Tensor,
        t_rem: torch.Tensor,
    ) -> torch.Tensor:
        cur_embedding = self.embedding(cur_id)
        dst_embedding = self.embedding(dst_id)
        return torch.cat([cur_embedding, dst_embedding, t_rem], dim=1)

    def encode(
        self,
        cur_id: torch.Tensor,
        dst_id: torch.Tensor,
        t_rem: torch.Tensor,
    ) -> torch.Tensor:
        return self.hidden(self._concat_state_features(cur_id, dst_id, t_rem))


class Policy(_BaseEmbeddingNet):
    """State -> logits over next nodes."""

    def __init__(
        self,
        n_node: int,
        emb_dim: int = 32,
        layer_size: int = 128,
        dropout_p: float = 0.1,
    ) -> None:
        super().__init__(n_node, emb_dim, layer_size, dropout_p)
        self.head = nn.Linear(int(layer_size), self.n_node)
        self.apply(weights_init_)

    def forward(
        self,
        cur_id: torch.Tensor,
        dst_id: torch.Tensor,
        t_rem: torch.Tensor,
    ) -> torch.Tensor:
        encoded = self.encode(cur_id, dst_id, t_rem)
        return self.head(encoded)


class Probability(_BaseEmbeddingNet):
    """State -> success probability estimate in `[0, 1]`."""

    def __init__(
        self,
        n_node: int,
        emb_dim: int = 32,
        layer_size: int = 128,
        dropout_p: float = 0.1,
    ) -> None:
        super().__init__(n_node, emb_dim, layer_size, dropout_p)
        self.head = nn.Linear(int(layer_size), 1)
        self.apply(weights_init_)

    def forward(
        self,
        cur_id: torch.Tensor,
        dst_id: torch.Tensor,
        t_rem: torch.Tensor,
    ) -> torch.Tensor:
        encoded = self.encode(cur_id, dst_id, t_rem)
        return torch.sigmoid(self.head(encoded))


class Critic(_BaseEmbeddingNet):
    """State -> mean and log-variance heads."""

    def __init__(
        self,
        n_node: int,
        emb_dim: int = 32,
        layer_size: int = 128,
        dropout_p: float = 0.1,
    ) -> None:
        super().__init__(n_node, emb_dim, layer_size, dropout_p)
        self.mu_head = nn.Linear(int(layer_size), 1)
        self.log_var_head = nn.Linear(int(layer_size), 1)
        self.apply(weights_init_)

    def forward(
        self,
        cur_id: torch.Tensor,
        dst_id: torch.Tensor,
        t_rem: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        encoded = self.encode(cur_id, dst_id, t_rem)
        return self.mu_head(encoded), self.log_var_head(encoded)
