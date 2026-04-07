from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .config_support import load_lambda_pair, load_runtime_blocks
from .runtime_support import CheckpointConfig, EarlyStopConfig, OutputConfig, ResumeConfig


@dataclass(frozen=True)
class SiouxSweepConfig:
    run_name: str
    network_path: Path
    trips_path: Path
    output_path: Path
    episodes: int
    average_runs: int
    interval: int
    epsilon: float
    zetas: tuple[float, ...]
    alpha: float
    beta: float
    lambda_mean: float
    lambda_variance: float
    nu: float
    seed: int
    max_steps: int
    origin: int
    destination: int
    algorithms: tuple[str, ...]
    output: OutputConfig
    checkpoint: CheckpointConfig
    early_stop: EarlyStopConfig
    resume: ResumeConfig


def load_sioux_sweep_config(config_path: Path) -> SiouxSweepConfig:
    resolved_config_path = config_path.resolve()
    config_data = json.loads(resolved_config_path.read_text(encoding="utf-8"))

    required_fields = {
        "run_name",
        "network_path",
        "trips_path",
        "output_path",
        "episodes",
        "average_runs",
        "interval",
        "epsilon",
        "zetas",
        "alpha",
        "beta",
        "nu",
        "seed",
        "max_steps",
        "origin",
        "destination",
        "algorithms",
    }
    missing_fields = sorted(required_fields.difference(config_data))
    if missing_fields:
        raise ValueError(f"missing config fields: {', '.join(missing_fields)}")

    algorithms = tuple(str(name) for name in config_data["algorithms"])
    supported_algorithms = {"cmc", "ctd", "ctd_lambda"}
    unsupported = sorted(set(algorithms).difference(supported_algorithms))
    if unsupported:
        raise ValueError(f"unsupported algorithms: {', '.join(unsupported)}")

    zetas = tuple(float(zeta) for zeta in config_data["zetas"])
    if not zetas:
        raise ValueError("zetas must not be empty")
    output_path = (resolved_config_path.parent / str(config_data["output_path"])).resolve()
    lambda_mean, lambda_variance = load_lambda_pair(config_data)
    output, checkpoint, early_stop, resume = load_runtime_blocks(
        config_dir=resolved_config_path.parent,
        output_path=output_path,
        config_data=config_data,
    )

    return SiouxSweepConfig(
        run_name=str(config_data["run_name"]),
        network_path=(resolved_config_path.parent / str(config_data["network_path"])).resolve(),
        trips_path=(resolved_config_path.parent / str(config_data["trips_path"])).resolve(),
        output_path=output_path,
        episodes=int(config_data["episodes"]),
        average_runs=int(config_data["average_runs"]),
        interval=int(config_data["interval"]),
        epsilon=float(config_data["epsilon"]),
        zetas=zetas,
        alpha=float(config_data["alpha"]),
        beta=float(config_data["beta"]),
        lambda_mean=lambda_mean,
        lambda_variance=lambda_variance,
        nu=float(config_data["nu"]),
        seed=int(config_data["seed"]),
        max_steps=int(config_data["max_steps"]),
        origin=int(config_data["origin"]),
        destination=int(config_data["destination"]),
        algorithms=algorithms,
        output=output,
        checkpoint=checkpoint,
        early_stop=early_stop,
        resume=resume,
    )
