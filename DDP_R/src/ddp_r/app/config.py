from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class OutputConfig:
    log_dir: Path
    ckpt_dir: Path
    log_name_pattern: str
    ckpt_name_pattern: str


@dataclass
class BenchmarkConfig:
    name: str
    family: str | None = None
    metric_name: str = "empirical_mean_std_objective"


@dataclass
class DdpConfig:
    delta_z: float
    delta_pi: float
    max_policy_iterations: int
    max_value_iterations: int
    no_action_penalty_q: float
    no_action_penalty_j: float


@dataclass
class RunConfig:
    run_name: str
    network_path: Path
    od_path: Path
    output_path: Path
    zeta: float
    budget_alpha: float
    max_times: int
    seed: int
    od_mode: str | None = None
    train_ods_ref: str | None = None
    eval_ods_ref: str | None = None
    od_pairs: tuple[tuple[int, int], ...] | None = None
    od_pair_index: int | None = None
    origin_node: int | None = None
    destination_node: int | None = None
    od_limit: int | None = None
    seed_stride: int = 1
    output_csv_path: Path | None = None
    output: OutputConfig | None = None
    ddp: DdpConfig | None = None
    config_path: Path | None = None
    scenario_name: str | None = None
    dataset_mode: str | None = None
    benchmark: BenchmarkConfig | None = None


def load_run_config(config_path: str | Path) -> RunConfig:
    config_file = Path(config_path).resolve()
    raw_config = _load_yaml_mapping(config_file, "config")
    merged_config = compose_run_config(raw_config=raw_config, config_dir=config_file.parent)

    validate_config_dict(merged_config)
    config_dir = config_file.parent
    output_path = _resolve_path(config_dir, merged_config["output_path"])
    output_csv_path = _optional_path(config_dir, merged_config.get("output_csv_path"))
    od_path = _resolve_path(config_dir, merged_config["od_path"])
    od_mode = _optional_str(merged_config.get("od_mode"))
    train_ods_ref = _optional_str(merged_config.get("train_ods_ref"))
    eval_ods_ref = _optional_str(merged_config.get("eval_ods_ref"))
    od_pairs = _resolve_od_pairs(
        od_path=od_path,
        od_mode=od_mode,
        train_ods_ref=train_ods_ref,
        eval_ods_ref=eval_ods_ref,
        raw_od_pairs=merged_config.get("od_pairs"),
    )
    return RunConfig(
        run_name=str(merged_config["run_name"]),
        network_path=_resolve_path(config_dir, merged_config["network_path"]),
        od_path=od_path,
        output_path=output_path,
        zeta=float(merged_config["zeta"]),
        budget_alpha=float(merged_config.get("budget_alpha", 1.05)),
        max_times=int(merged_config["max_times"]),
        seed=int(merged_config["seed"]),
        od_mode=od_mode,
        train_ods_ref=train_ods_ref,
        eval_ods_ref=eval_ods_ref,
        od_pairs=od_pairs,
        od_pair_index=_optional_int(merged_config.get("od_pair_index")),
        origin_node=_optional_int(merged_config.get("origin_node")),
        destination_node=_optional_int(merged_config.get("destination_node")),
        od_limit=_optional_int(merged_config.get("od_limit")),
        seed_stride=int(merged_config.get("seed_stride", 1)),
        output_csv_path=output_csv_path,
        output=load_output_config(
            config_dir=config_dir,
            output_root=output_path.parent,
            raw_output=merged_config.get("output"),
        ),
        ddp=load_ddp_config(merged_config.get("ddp")),
        config_path=config_file,
        scenario_name=None if merged_config.get("name") is None else str(merged_config.get("name")),
        dataset_mode=None if merged_config.get("dataset_mode") is None else str(merged_config.get("dataset_mode")),
        benchmark=load_benchmark_config(merged_config.get("benchmark")),
    )


def compose_run_config(*, raw_config: dict[str, Any], config_dir: Path) -> dict[str, Any]:
    scenario_layer = _load_optional_reference_mapping(
        config_dir=config_dir,
        raw_reference=raw_config.get("scenario"),
        label="scenario",
    )
    preset_layer = _load_optional_reference_mapping(
        config_dir=config_dir,
        raw_reference=raw_config.get("preset"),
        label="preset",
    )
    local_layer = {
        key: value
        for key, value in raw_config.items()
        if key not in {"scenario", "preset"}
    }
    # Merge order is fixed: scenario < preset < run.
    merged_config: dict[str, Any] = {}
    _deep_update(merged_config, scenario_layer)
    _deep_update(merged_config, preset_layer)
    _deep_update(merged_config, local_layer)
    return merged_config


def validate_config_dict(raw_config: dict[str, Any]) -> None:
    required_keys = [
        "run_name",
        "network_path",
        "od_path",
        "output_path",
        "zeta",
        "max_times",
        "seed",
    ]
    missing_keys = [key for key in required_keys if key not in raw_config]
    if missing_keys:
        raise KeyError(f"missing required config keys: {missing_keys}")

    if float(raw_config["zeta"]) < 0:
        raise ValueError("zeta must be non-negative")
    if float(raw_config.get("budget_alpha", 1.05)) <= 0:
        raise ValueError("budget_alpha must be positive")
    if int(raw_config["max_times"]) <= 0:
        raise ValueError("max_times must be positive")

    origin_node = raw_config.get("origin_node")
    destination_node = raw_config.get("destination_node")
    if (origin_node is None) ^ (destination_node is None):
        raise ValueError("origin_node and destination_node must be set together")
    if origin_node is not None and int(origin_node) <= 0:
        raise ValueError("origin_node must be positive")
    if destination_node is not None and int(destination_node) <= 0:
        raise ValueError("destination_node must be positive")

    od_pair_index = raw_config.get("od_pair_index")
    if od_pair_index is not None and int(od_pair_index) < 0:
        raise ValueError("od_pair_index must be non-negative")

    od_mode = _optional_str(raw_config.get("od_mode"))
    if od_mode is not None and od_mode not in {"single", "multi"}:
        raise ValueError(f"unsupported od_mode: {od_mode}")
    raw_eval_ods_ref = _optional_str(raw_config.get("eval_ods_ref"))
    raw_train_ods_ref = _optional_str(raw_config.get("train_ods_ref"))
    raw_od_pairs = raw_config.get("od_pairs")
    if od_mode is not None and raw_eval_ods_ref is None and raw_train_ods_ref is None and raw_od_pairs is None:
        raise ValueError("shared od_mode requires eval_ods_ref, train_ods_ref, or explicit od_pairs")
    if raw_od_pairs is not None:
        _validate_od_pairs(raw_od_pairs)

    od_limit = raw_config.get("od_limit")
    if od_limit is not None and int(od_limit) <= 0:
        raise ValueError("od_limit must be positive")
    seed_stride = int(raw_config.get("seed_stride", 1))
    if seed_stride <= 0:
        raise ValueError("seed_stride must be positive")

    raw_output = raw_config.get("output")
    if raw_output is not None and not isinstance(raw_output, dict):
        raise TypeError("output must be a mapping when provided")
    if isinstance(raw_output, dict):
        _validate_output_dict(raw_output)

    raw_ddp = raw_config.get("ddp")
    if raw_ddp is not None and not isinstance(raw_ddp, dict):
        raise TypeError("ddp must be a mapping when provided")
    if isinstance(raw_ddp, dict):
        _validate_ddp_dict(raw_ddp)

    raw_benchmark = raw_config.get("benchmark")
    if raw_benchmark is not None and not isinstance(raw_benchmark, dict):
        raise TypeError("benchmark must be a mapping when provided")
    if isinstance(raw_benchmark, dict):
        _validate_benchmark_dict(raw_benchmark)


def load_output_config(
    *,
    config_dir: Path,
    output_root: Path,
    raw_output: dict[str, Any] | None,
) -> OutputConfig:
    output_dict = raw_output or {}
    return OutputConfig(
        log_dir=_resolve_output_path(config_dir, output_root, output_dict.get("log_dir", "logs")),
        ckpt_dir=_resolve_output_path(config_dir, output_root, output_dict.get("ckpt_dir", "checkpoints")),
        log_name_pattern=str(output_dict.get("log_name_pattern", "{csv}_{mode}_{ts}.log")),
        ckpt_name_pattern=str(output_dict.get("ckpt_name_pattern", "{csv}_{mode}.pt")),
    )


def load_ddp_config(raw_ddp: dict[str, Any] | None) -> DdpConfig:
    ddp_dict = raw_ddp or {}
    return DdpConfig(
        delta_z=float(ddp_dict.get("delta_z", 0.01)),
        delta_pi=float(ddp_dict.get("delta_pi", 1.0)),
        max_policy_iterations=int(ddp_dict.get("max_policy_iterations", 100)),
        max_value_iterations=int(ddp_dict.get("max_value_iterations", 500)),
        no_action_penalty_q=float(ddp_dict.get("no_action_penalty_q", 100.0)),
        no_action_penalty_j=float(ddp_dict.get("no_action_penalty_j", 100.0)),
    )


def load_benchmark_config(raw_benchmark: dict[str, Any] | None) -> BenchmarkConfig | None:
    if raw_benchmark is None:
        return None
    benchmark_name = _optional_str(raw_benchmark.get("name"))
    if benchmark_name is None:
        return None
    return BenchmarkConfig(
        name=benchmark_name,
        family=_optional_str(raw_benchmark.get("family")),
        metric_name=_optional_str(raw_benchmark.get("metric_name")) or "empirical_mean_std_objective",
    )


def _validate_output_dict(raw_output: dict[str, Any]) -> None:
    for key in ("log_name_pattern", "ckpt_name_pattern"):
        if key in raw_output and not str(raw_output[key]).strip():
            raise ValueError(f"{key} must be a non-empty string")


def _validate_ddp_dict(raw_ddp: dict[str, Any]) -> None:
    if "delta_z" in raw_ddp and float(raw_ddp["delta_z"]) <= 0:
        raise ValueError("ddp.delta_z must be positive")
    if "delta_pi" in raw_ddp and float(raw_ddp["delta_pi"]) < 0:
        raise ValueError("ddp.delta_pi must be non-negative")
    if "max_policy_iterations" in raw_ddp and int(raw_ddp["max_policy_iterations"]) <= 0:
        raise ValueError("ddp.max_policy_iterations must be positive")
    if "max_value_iterations" in raw_ddp and int(raw_ddp["max_value_iterations"]) <= 0:
        raise ValueError("ddp.max_value_iterations must be positive")
    if "no_action_penalty_q" in raw_ddp and float(raw_ddp["no_action_penalty_q"]) < 0:
        raise ValueError("ddp.no_action_penalty_q must be non-negative")
    if "no_action_penalty_j" in raw_ddp and float(raw_ddp["no_action_penalty_j"]) < 0:
        raise ValueError("ddp.no_action_penalty_j must be non-negative")


def _validate_benchmark_dict(raw_benchmark: dict[str, Any]) -> None:
    benchmark_name = _optional_str(raw_benchmark.get("name"))
    if benchmark_name is None:
        raise ValueError("benchmark.name must be a non-empty string")
    metric_name = _optional_str(raw_benchmark.get("metric_name"))
    if metric_name is not None and not metric_name.strip():
        raise ValueError("benchmark.metric_name must be a non-empty string")


def _validate_od_pairs(raw_od_pairs: Any) -> None:
    if not isinstance(raw_od_pairs, list) or not raw_od_pairs:
        raise ValueError("od_pairs must be a non-empty list")
    for pair_index, raw_pair in enumerate(raw_od_pairs):
        if not isinstance(raw_pair, list) or len(raw_pair) != 2:
            raise ValueError(f"od_pairs[{pair_index}] must contain exactly two integers")
        int(raw_pair[0])
        int(raw_pair[1])


def _resolve_path(config_dir: Path, raw_path: str | Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (config_dir / path).resolve()


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    return int(value)


def _optional_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _optional_path(config_dir: Path, raw_path: Any) -> Path | None:
    if raw_path is None:
        return None
    return _resolve_path(config_dir, raw_path)


def _resolve_output_path(config_dir: Path, output_root: Path, raw_path: str | Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    if len(path.parts) == 1:
        return (output_root / path).resolve()
    return (config_dir / path).resolve()


def _load_yaml_mapping(path: Path, label: str) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"{label} file does not exist: {path}")
    with path.open("r", encoding="utf-8") as handle:
        raw_mapping = yaml.safe_load(handle) or {}
    if not isinstance(raw_mapping, dict):
        raise TypeError(f"{label} must be a mapping: {path}")
    return raw_mapping


def _resolve_od_pairs(
    *,
    od_path: Path,
    od_mode: str | None,
    train_ods_ref: str | None,
    eval_ods_ref: str | None,
    raw_od_pairs: Any,
) -> tuple[tuple[int, int], ...] | None:
    if raw_od_pairs is not None:
        _validate_od_pairs(raw_od_pairs)
        return tuple((int(raw_pair[0]), int(raw_pair[1])) for raw_pair in raw_od_pairs)
    if od_mode is None:
        return None
    payload = _load_yaml_mapping(od_path, "od list")
    raw_od_lists = payload.get("od_lists")
    if not isinstance(raw_od_lists, dict):
        raise ValueError(f"shared od list file must provide an od_lists mapping: {od_path}")
    if od_mode == "single":
        od_ref = eval_ods_ref or train_ods_ref
        if od_ref is None:
            raise ValueError("shared od_mode requires eval_ods_ref or train_ods_ref")
        resolved_pairs = _resolve_shared_od_ref(raw_od_lists=raw_od_lists, od_ref=od_ref, od_path=od_path)
        return (resolved_pairs[0],)
    if od_mode == "multi":
        resolved_pairs: list[tuple[int, int]] = []
        seen_pairs: set[tuple[int, int]] = set()
        for od_ref in (train_ods_ref, eval_ods_ref):
            if od_ref is None:
                continue
            for pair in _resolve_shared_od_ref(raw_od_lists=raw_od_lists, od_ref=od_ref, od_path=od_path):
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                resolved_pairs.append(pair)
        if not resolved_pairs:
            raise ValueError("shared od_mode requires eval_ods_ref or train_ods_ref")
        return tuple(resolved_pairs)
    raise ValueError(f"unsupported od_mode: {od_mode}")


def _resolve_shared_od_ref(
    *,
    raw_od_lists: dict[str, Any],
    od_ref: str,
    od_path: Path,
) -> list[tuple[int, int]]:
    raw_pairs = raw_od_lists.get(od_ref)
    if not isinstance(raw_pairs, list) or not raw_pairs:
        raise ValueError(f"shared od reference {od_ref!r} is missing or empty in {od_path}")
    resolved_pairs: list[tuple[int, int]] = []
    for pair_index, raw_pair in enumerate(raw_pairs):
        if not isinstance(raw_pair, list) or len(raw_pair) != 2:
            raise ValueError(f"shared od pair must contain exactly two integers at index {pair_index}: {od_path}")
        resolved_pairs.append((int(raw_pair[0]), int(raw_pair[1])))
    return resolved_pairs


def _load_optional_reference_mapping(
    *,
    config_dir: Path,
    raw_reference: Any,
    label: str,
) -> dict[str, Any]:
    if raw_reference is None:
        return {}
    if isinstance(raw_reference, (str, Path)):
        reference_path = _resolve_path(config_dir, raw_reference)
        loaded_mapping = _load_yaml_mapping(reference_path, label)
        return _rebase_reference_paths(loaded_mapping, reference_path=reference_path)
    if isinstance(raw_reference, dict):
        if "path" in raw_reference:
            reference_path = _resolve_path(config_dir, raw_reference["path"])
            loaded_mapping = _rebase_reference_paths(
                _load_yaml_mapping(reference_path, label),
                reference_path=reference_path,
            )
            inline_override = {
                key: value
                for key, value in raw_reference.items()
                if key != "path"
            }
            _deep_update(loaded_mapping, inline_override)
            return loaded_mapping
        return dict(raw_reference)
    raise TypeError(f"{label} must be a path or mapping")


def _deep_update(target: dict[str, Any], incoming: dict[str, Any]) -> None:
    for key, value in incoming.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            _deep_update(target[key], value)
            continue
        if isinstance(value, dict):
            target[key] = dict(value)
            continue
        target[key] = value


def _rebase_reference_paths(mapping: dict[str, Any], *, reference_path: Path) -> dict[str, Any]:
    rebased = dict(mapping)
    for key in ("network_path", "od_path"):
        raw_path = rebased.get(key)
        if raw_path is None:
            continue
        path = Path(raw_path)
        if path.is_absolute():
            continue
        rebased[key] = str((reference_path.parent / path).resolve())
    return rebased
