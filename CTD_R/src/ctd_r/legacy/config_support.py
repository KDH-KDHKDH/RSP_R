from __future__ import annotations

from pathlib import Path
from typing import Any

from .runtime_support import (
    CheckpointConfig,
    EarlyStopConfig,
    OutputConfig,
    ResumeConfig,
    load_checkpoint_config,
    load_early_stop_config,
    load_output_config,
    load_resume_config,
    validate_checkpoint_dict,
    validate_early_stop_dict,
    validate_output_dict,
    validate_resume_dict,
)


def load_lambda_pair(config_data: dict[str, object]) -> tuple[float, float]:
    if "lambda_mean" not in config_data or "lambda_variance" not in config_data:
        raise ValueError("missing config fields: lambda_mean, lambda_variance")
    lambda_mean = float(config_data["lambda_mean"])
    lambda_variance = float(config_data["lambda_variance"])
    for lambda_name, lambda_value in (("lambda_mean", lambda_mean), ("lambda_variance", lambda_variance)):
        if not 0.0 <= lambda_value <= 1.0:
            raise ValueError(f"{lambda_name} must be within [0, 1], got {lambda_value}")
    return lambda_mean, lambda_variance


def load_runtime_blocks(
    *,
    config_dir: Path,
    output_path: Path,
    config_data: dict[str, Any],
) -> tuple[OutputConfig, CheckpointConfig, EarlyStopConfig, ResumeConfig]:
    raw_output = _require_optional_mapping(config_data, "output")
    raw_checkpoint = _require_optional_mapping(config_data, "checkpoint")
    raw_early_stop = _require_optional_mapping(config_data, "early_stop")
    raw_resume = _require_optional_mapping(config_data, "resume")

    if raw_output is not None:
        validate_output_dict(raw_output)
    if raw_checkpoint is not None:
        validate_checkpoint_dict(raw_checkpoint)
    if raw_early_stop is not None:
        validate_early_stop_dict(raw_early_stop)
    if raw_resume is not None:
        validate_resume_dict(raw_resume)

    output_root = output_path.parent
    return (
        load_output_config(config_dir=config_dir, output_root=output_root, raw_output=raw_output),
        load_checkpoint_config(raw_checkpoint),
        load_early_stop_config(raw_early_stop),
        load_resume_config(config_dir=config_dir, output_root=output_root, raw_resume=raw_resume),
    )


def _require_optional_mapping(config_data: dict[str, Any], field_name: str) -> dict[str, Any] | None:
    raw_value = config_data.get(field_name)
    if raw_value is None:
        return None
    if not isinstance(raw_value, dict):
        raise TypeError(f"{field_name} must be a mapping when provided")
    return raw_value
