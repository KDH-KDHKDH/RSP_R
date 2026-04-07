"""Importance-sampling helpers used by off-policy updates.

The off-policy code stores old action log-probabilities in replay.
At update time we recompute the current policy log-probabilities and build:

1. step ratio: `exp(log pi_now - log pi_old)`
2. trajectory ratio: product of all step ratios in one episode
3. normalized WIS weights across sampled episodes

These helpers keep that logic explicit and easy to test.
"""

from __future__ import annotations

from typing import Optional

import torch


def _validate_ratio_tensor(name: str, value: torch.Tensor) -> torch.Tensor:
    if not isinstance(value, torch.Tensor):
        raise TypeError(f"{name} must be a torch.Tensor.")
    if value.dim() not in (1, 2):
        raise ValueError(f"{name} must be 1D or 2D, got shape={tuple(value.shape)}.")
    return value


def step_ratio_from_logp(
    current_logp: torch.Tensor,
    behavior_logp: torch.Tensor,
    clip_log: Optional[float] = None,
) -> torch.Tensor:
    """Return per-step importance ratios from log-probabilities.

    Args:
        current_logp: log-probabilities under the current policy.
        behavior_logp: log-probabilities stored from the behavior policy.
        clip_log: optional symmetric clamp on the log-ratio before exponentiation.
    """

    current_logp = _validate_ratio_tensor("current_logp", current_logp)
    behavior_logp = _validate_ratio_tensor("behavior_logp", behavior_logp)
    if current_logp.shape != behavior_logp.shape:
        raise ValueError(
            "current_logp and behavior_logp must have the same shape, "
            f"got {tuple(current_logp.shape)} vs {tuple(behavior_logp.shape)}."
        )

    log_ratio = current_logp - behavior_logp
    if clip_log is not None:
        clip_value = float(clip_log)
        log_ratio = torch.clamp(log_ratio, -clip_value, clip_value)
    return torch.exp(log_ratio)


def trajectory_ratio_from_step_ratios(step_ratios: torch.Tensor) -> torch.Tensor:
    """Collapse one episode's step ratios into trajectory-level ratios.

    Accepts either:
    - `[T]`: one trajectory
    - `[B, T]`: a batch of trajectories
    """

    step_ratios = _validate_ratio_tensor("step_ratios", step_ratios)
    if step_ratios.dim() == 1:
        return torch.cumprod(step_ratios, dim=0)[-1]
    return torch.cumprod(step_ratios, dim=1)[:, -1]


def wis_sum_weights(trajectory_ratios: torch.Tensor, eps: float = 1e-12) -> torch.Tensor:
    """Normalize trajectory ratios into sum-to-one WIS weights."""

    trajectory_ratios = _validate_ratio_tensor("trajectory_ratios", trajectory_ratios)
    if trajectory_ratios.dim() != 1:
        raise ValueError(
            f"trajectory_ratios must be 1D for WIS sum weights, got {tuple(trajectory_ratios.shape)}."
        )

    denom = trajectory_ratios.sum().clamp_min(float(eps))
    return trajectory_ratios / denom


def wis_step_weights(step_ratios: torch.Tensor, eps: float = 1e-12) -> torch.Tensor:
    """Normalize step ratios column-wise for step-wise WIS."""

    step_ratios = _validate_ratio_tensor("step_ratios", step_ratios)
    if step_ratios.dim() != 2:
        raise ValueError(
            f"step_ratios must be 2D for step-wise WIS, got {tuple(step_ratios.shape)}."
        )

    col_sum = step_ratios.sum(dim=0, keepdim=True).clamp_min(float(eps))
    return step_ratios / col_sum


# Backward-compatible aliases kept only for algorithm modules that already use them.
rau_from_logp = step_ratio_from_logp
traj_ratio_from_rau = trajectory_ratio_from_step_ratios


def main() -> None:
    """Small manual smoke test for the ratio helpers."""

    print("=== is_utils smoke test ===")

    behavior_logp = torch.log(
        torch.tensor(
            [
                [0.5, 0.5, 0.5, 0.5],
                [0.2, 0.2, 0.2, 0.2],
                [0.1, 0.1, 0.1, 0.1],
            ],
            dtype=torch.float32,
        )
    )
    current_logp = torch.log(
        torch.tensor(
            [
                [0.4, 0.6, 0.5, 0.5],
                [0.2, 0.3, 0.1, 0.2],
                [0.1, 0.05, 0.2, 0.1],
            ],
            dtype=torch.float32,
        )
    )

    step_ratios = step_ratio_from_logp(current_logp, behavior_logp, clip_log=10.0)
    traj_ratios = trajectory_ratio_from_step_ratios(step_ratios)
    weights = wis_sum_weights(traj_ratios)
    print("traj_ratios:", traj_ratios.detach().numpy().round(6).tolist())
    print("wis_sum:", weights.detach().numpy().round(6).tolist())

    step_weights = wis_step_weights(step_ratios)
    print("wis_step col_sums:", step_weights.sum(dim=0).detach().numpy().round(6).tolist())


if __name__ == "__main__":
    main()
