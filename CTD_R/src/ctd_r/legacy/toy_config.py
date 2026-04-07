from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToyConfig:
    run_name: str
    output_path: Path
    episodes: int
    average_runs: int
    interval: int
    epsilon: float
    zeta: float
    alpha: float
    beta: float
    seed: int


def _validate_positive_int(name: str, value: int) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")


def load_toy_config(config_path: Path) -> ToyConfig:
    resolved_config_path = config_path.resolve()
    config_data = json.loads(resolved_config_path.read_text(encoding="utf-8"))

    required_fields = {
        "run_name",
        "output_path",
        "episodes",
        "average_runs",
        "interval",
        "epsilon",
        "zeta",
        "alpha",
        "beta",
        "seed",
    }
    missing_fields = sorted(required_fields.difference(config_data))
    if missing_fields:
        raise ValueError(f"missing config fields: {', '.join(missing_fields)}")

    episodes = int(config_data["episodes"])
    average_runs = int(config_data["average_runs"])
    interval = int(config_data["interval"])
    _validate_positive_int("episodes", episodes)
    _validate_positive_int("average_runs", average_runs)
    _validate_positive_int("interval", interval)
    if episodes % interval != 0:
        raise ValueError("episodes must be divisible by interval")

    epsilon = float(config_data["epsilon"])
    if not 0.0 <= epsilon <= 1.0:
        raise ValueError(f"epsilon must be within [0, 1], got {epsilon}")

    zeta = float(config_data["zeta"])
    alpha = float(config_data["alpha"])
    beta = float(config_data["beta"])
    if zeta < 0.0:
        raise ValueError(f"zeta must be non-negative, got {zeta}")
    if alpha <= 0.0:
        raise ValueError(f"alpha must be positive, got {alpha}")
    if beta <= 0.0:
        raise ValueError(f"beta must be positive, got {beta}")

    return ToyConfig(
        run_name=str(config_data["run_name"]),
        output_path=(resolved_config_path.parent / str(config_data["output_path"])).resolve(),
        episodes=episodes,
        average_runs=average_runs,
        interval=interval,
        epsilon=epsilon,
        zeta=zeta,
        alpha=alpha,
        beta=beta,
        seed=int(config_data["seed"]),
    )
