from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .config_support import load_runtime_blocks
from .runtime_support import CheckpointConfig, EarlyStopConfig, OutputConfig, ResumeConfig


@dataclass(frozen=True)
class SiouxLambdaSweepConfig:
    run_name: str
    network_path: Path
    trips_path: Path
    output_path: Path
    episodes: int
    average_runs: int
    interval: int
    epsilon: float
    zeta: float
    alpha: float
    beta: float
    lambda_mean: float
    lambda_variances: tuple[float, ...]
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


def load_sioux_lambda_sweep_config(config_path: Path) -> SiouxLambdaSweepConfig:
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
        "zeta",
        "alpha",
        "beta",
        "lambda_mean",
        "lambda_variances",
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

    lambda_variances = tuple(float(value) for value in config_data["lambda_variances"])
    if not lambda_variances:
        raise ValueError("lambda_variances must not be empty")
    for lambda_variance in lambda_variances:
        if not 0.0 <= lambda_variance <= 1.0:
            raise ValueError(f"lambda_variance must be within [0, 1], got {lambda_variance}")

    lambda_mean = float(config_data["lambda_mean"])
    if not 0.0 <= lambda_mean <= 1.0:
        raise ValueError(f"lambda_mean must be within [0, 1], got {lambda_mean}")

    output_path = (resolved_config_path.parent / str(config_data["output_path"])).resolve()
    output, checkpoint, early_stop, resume = load_runtime_blocks(
        config_dir=resolved_config_path.parent,
        output_path=output_path,
        config_data=config_data,
    )

    return SiouxLambdaSweepConfig(
        run_name=str(config_data["run_name"]),
        network_path=(resolved_config_path.parent / str(config_data["network_path"])).resolve(),
        trips_path=(resolved_config_path.parent / str(config_data["trips_path"])).resolve(),
        output_path=output_path,
        episodes=int(config_data["episodes"]),
        average_runs=int(config_data["average_runs"]),
        interval=int(config_data["interval"]),
        epsilon=float(config_data["epsilon"]),
        zeta=float(config_data["zeta"]),
        alpha=float(config_data["alpha"]),
        beta=float(config_data["beta"]),
        lambda_mean=lambda_mean,
        lambda_variances=lambda_variances,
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
