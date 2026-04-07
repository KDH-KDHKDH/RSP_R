"""Small PyTorch helpers used by SEGAC_R."""

from __future__ import annotations

import random
from typing import Optional

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def weights_init_(module: nn.Module) -> None:
    """Initialize linear layers with the repository's original constants."""

    if isinstance(module, nn.Linear):
        nn.init.constant_(module.weight, 0.001)
        if module.bias is not None:
            nn.init.constant_(module.bias, 0.0)


@torch.no_grad()
def hard_update(target: nn.Module, source: nn.Module) -> None:
    """Copy source parameters into target exactly."""

    target.load_state_dict(source.state_dict())


@torch.no_grad()
def soft_update(target: nn.Module, source: nn.Module, tau: float) -> None:
    """Blend target parameters toward source parameters."""

    tau = float(tau)
    for target_param, source_param in zip(target.parameters(), source.parameters()):
        target_param.data.mul_(1.0 - tau).add_(source_param.data, alpha=tau)


def masked_softmax(
    logits: torch.Tensor,
    mask: torch.Tensor,
    dim: int = -1,
    eps: float = 1e-12,
) -> torch.Tensor:
    """Softmax with zero probability on masked positions."""

    mask = mask.to(dtype=logits.dtype)
    masked_logits = logits.masked_fill(mask <= 0, -1e8)
    probs = F.softmax(masked_logits, dim=dim) * mask
    return probs / probs.sum(dim=dim, keepdim=True).clamp_min(float(eps))


class CategoricalMasked(torch.distributions.Categorical):
    """Categorical distribution that respects an action mask."""

    def __init__(self, logits: torch.Tensor, mask: Optional[torch.Tensor] = None):
        if mask is None:
            self._mask = None
            super().__init__(logits=logits)
            return

        self._mask = mask.to(dtype=torch.bool)
        masked_logits = logits.masked_fill(~self._mask, -1e8)
        super().__init__(logits=masked_logits)

    def entropy(self) -> torch.Tensor:
        probs = self.probs
        if self._mask is not None:
            probs = probs * self._mask.to(dtype=probs.dtype)
            probs = probs / probs.sum(dim=-1, keepdim=True).clamp_min(1e-12)
        return -(probs * torch.log(probs.clamp_min(1e-12))).sum(dim=-1)


def set_seed(seed: int, deterministic: bool = False) -> None:
    """Seed Python, NumPy and PyTorch RNGs."""

    seed = int(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    if deterministic and torch.cuda.is_available():
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def _state_tuple_to_tensors(
    state: tuple[int, int, float],
    device: torch.device,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Convert `(cur_id, dst_id, t_rem)` into single-item batched tensors."""

    cur_id, dst_id, t_rem = state
    cur_tensor = torch.as_tensor([int(cur_id)], dtype=torch.long, device=device)
    dst_tensor = torch.as_tensor([int(dst_id)], dtype=torch.long, device=device)
    rem_tensor = torch.as_tensor([[float(t_rem)]], dtype=torch.float32, device=device)
    return cur_tensor, dst_tensor, rem_tensor
