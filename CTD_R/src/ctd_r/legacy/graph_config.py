from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .config_support import load_lambda_pair


@dataclass(frozen=True)
class GraphConfig:
    run_name: str
    output_path: Path
    episodes: int
    average_runs: int
    interval: int
    epsilon: float
    zeta: float
    alpha: float
    beta: float
    lambda_mean: float
    lambda_variance: float
    seed: int
    max_steps: int
    origin: int
    destination: int
    algorithms: tuple[str, ...]
    edges: tuple[dict[str, object], ...]


def load_graph_config(config_path: Path) -> GraphConfig:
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
        "max_steps",
        "origin",
        "destination",
        "algorithms",
        "edges",
    }
    missing_fields = sorted(required_fields.difference(config_data))
    if missing_fields:
        raise ValueError(f"missing config fields: {', '.join(missing_fields)}")

    episodes = int(config_data["episodes"])
    average_runs = int(config_data["average_runs"])
    interval = int(config_data["interval"])
    if episodes <= 0 or average_runs <= 0 or interval <= 0:
        raise ValueError("episodes, average_runs, and interval must be positive")
    if episodes % interval != 0:
        raise ValueError("episodes must be divisible by interval")

    epsilon = float(config_data["epsilon"])
    zeta = float(config_data["zeta"])
    alpha = float(config_data["alpha"])
    beta = float(config_data["beta"])
    lambda_mean, lambda_variance = load_lambda_pair(config_data)
    if not 0.0 <= epsilon <= 1.0:
        raise ValueError(f"epsilon must be within [0, 1], got {epsilon}")
    if zeta < 0.0:
        raise ValueError(f"zeta must be non-negative, got {zeta}")
    if alpha <= 0.0 or beta <= 0.0:
        raise ValueError("alpha and beta must be positive")

    algorithms = tuple(str(name) for name in config_data["algorithms"])
    supported_algorithms = {"cmc", "ctd", "ctd_lambda"}
    unsupported = sorted(set(algorithms).difference(supported_algorithms))
    if unsupported:
        raise ValueError(f"unsupported algorithms: {', '.join(unsupported)}")

    edges = tuple(dict(edge) for edge in config_data["edges"])
    if not edges:
        raise ValueError("edges must not be empty")

    return GraphConfig(
        run_name=str(config_data["run_name"]),
        output_path=(resolved_config_path.parent / str(config_data["output_path"])).resolve(),
        episodes=episodes,
        average_runs=average_runs,
        interval=interval,
        epsilon=epsilon,
        zeta=zeta,
        alpha=alpha,
        beta=beta,
        lambda_mean=lambda_mean,
        lambda_variance=lambda_variance,
        seed=int(config_data["seed"]),
        max_steps=int(config_data["max_steps"]),
        origin=int(config_data["origin"]),
        destination=int(config_data["destination"]),
        algorithms=algorithms,
        edges=edges,
    )
