from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .runlog import CheckpointConfig, EarlyStopConfig, OutputConfig, ResumeConfig


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent


@dataclass(frozen=True)
class ComparisonEvalConfig:
    enabled: bool = False
    evaluation_episodes: int = 2048
    budget_alpha: float = 1.05
    budget_source: str = "let_path_mean_cost"
    seed_offset: int = 100000


@dataclass(frozen=True)
class BenchmarkConfig:
    name: str | None = None
    family: str | None = None
    metric_name: str = "metric"


@dataclass(frozen=True)
class SingleRunConfig:
    mode: str
    kind: str
    run_name: str
    scenario_name: str
    output_path: Path
    episodes: int
    average_runs: int
    interval: int
    epsilon: float
    alpha: float
    beta: float
    seed: int
    output: OutputConfig
    checkpoint: CheckpointConfig
    early_stop: EarlyStopConfig
    resume: ResumeConfig
    zeta: float | None = None
    lambda_mean: float | None = None
    lambda_variance: float | None = None
    algorithms: tuple[str, ...] = ()
    max_steps: int | None = None
    origin: int | None = None
    destination: int | None = None
    od_mode: str = "single"
    train_ods_ref: str | None = None
    eval_ods_ref: str | None = None
    train_ods: tuple[tuple[int, int], ...] = ()
    eval_ods: tuple[tuple[int, int], ...] = ()
    edges: tuple[dict[str, object], ...] = ()
    network_path: Path | None = None
    trips_path: Path | None = None
    nu: float | None = None
    reference_mode: str | None = None
    comparison_eval: ComparisonEvalConfig = field(default_factory=ComparisonEvalConfig)
    benchmark: BenchmarkConfig = field(default_factory=BenchmarkConfig)
    device: str = "auto"
    online_eval_device: str = "cpu"


@dataclass(frozen=True)
class BatchRunConfig:
    mode: str
    kind: str
    run_name: str
    scenario_name: str
    output_path: Path
    episodes: int
    average_runs: int
    interval: int
    epsilon: float
    alpha: float
    beta: float
    seed: int
    output: OutputConfig
    checkpoint: CheckpointConfig
    early_stop: EarlyStopConfig
    resume: ResumeConfig
    batch_kind: str
    sweep_axis: str | None = None
    sweep_values: tuple[float, ...] = ()
    zeta: float | None = None
    lambda_mean: float | None = None
    lambda_variance: float | None = None
    algorithms: tuple[str, ...] = ()
    max_steps: int | None = None
    origin: int | None = None
    destination: int | None = None
    od_mode: str = "single"
    train_ods_ref: str | None = None
    eval_ods_ref: str | None = None
    train_ods: tuple[tuple[int, int], ...] = ()
    eval_ods: tuple[tuple[int, int], ...] = ()
    network_path: Path | None = None
    trips_path: Path | None = None
    nu: float | None = None
    reference_mode: str | None = None
    comparison_eval: ComparisonEvalConfig = field(default_factory=ComparisonEvalConfig)
    benchmark: BenchmarkConfig = field(default_factory=BenchmarkConfig)
    device: str = "auto"
    online_eval_device: str = "cpu"


@dataclass(frozen=True)
class MatrixRunConfig:
    matrix_name: str
    output_path: Path
    run_refs: tuple[Path, ...]
    output: OutputConfig


def load_single_run_config(config_path: str | Path) -> SingleRunConfig:
    config_file = Path(config_path).resolve()
    merged = compose_run_config(raw_config=_load_mapping(config_file, "run config"), config_dir=config_file.parent)
    merged = _resolve_sioux_od_contract(merged)
    _validate_common_run_dict(merged)
    if str(merged.get("mode")) != "single":
        raise ValueError("single run config must set mode=single")
    kind = str(merged["kind"])
    output_path = _resolve_path(config_file.parent, merged["output_path"])
    output, checkpoint, early_stop, resume = _load_runtime_blocks(
        config_dir=config_file.parent,
        output_path=output_path,
        raw_config=merged,
    )
    comparison_eval = load_comparison_eval_config(_require_optional_mapping(merged, "comparison_eval"))
    _validate_single_kind_fields(kind, merged)
    _validate_comparison_eval(kind=kind, comparison_eval=comparison_eval)
    return SingleRunConfig(
        mode="single",
        kind=kind,
        run_name=str(merged["run_name"]),
        scenario_name=str(merged["scenario_name"]),
        output_path=output_path,
        episodes=int(merged["episodes"]),
        average_runs=int(merged["average_runs"]),
        interval=int(merged["interval"]),
        epsilon=float(merged["epsilon"]),
        alpha=float(merged["alpha"]),
        beta=float(merged["beta"]),
        seed=int(merged["seed"]),
        output=output,
        checkpoint=checkpoint,
        early_stop=early_stop,
        resume=resume,
        zeta=_optional_float(merged.get("zeta")),
        lambda_mean=_optional_float(merged.get("lambda_mean")),
        lambda_variance=_optional_float(merged.get("lambda_variance")),
        algorithms=tuple(str(name) for name in merged.get("algorithms", [])),
        max_steps=_optional_int(merged.get("max_steps")),
        origin=_optional_int(merged.get("origin")),
        destination=_optional_int(merged.get("destination")),
        od_mode=str(merged.get("od_mode", "single")),
        train_ods_ref=_optional_str(merged.get("train_ods_ref")),
        eval_ods_ref=_optional_str(merged.get("eval_ods_ref")),
        train_ods=_tuple_od_pairs(merged.get("train_ods")),
        eval_ods=_tuple_od_pairs(merged.get("eval_ods")),
        edges=tuple(dict(edge) for edge in merged.get("edges", [])),
        network_path=_optional_path(config_file.parent, merged.get("network_path")),
        trips_path=_optional_path(config_file.parent, merged.get("trips_path")),
        nu=_optional_float(merged.get("nu")),
        reference_mode=_optional_str(merged.get("reference_mode")),
        comparison_eval=comparison_eval,
        benchmark=load_benchmark_config(_require_optional_mapping(merged, "benchmark")),
        device=str(merged.get("device", "auto")),
        online_eval_device=str(merged.get("online_eval_device", "cpu")),
    )


def load_batch_run_config(config_path: str | Path) -> BatchRunConfig:
    config_file = Path(config_path).resolve()
    merged = compose_run_config(raw_config=_load_mapping(config_file, "run config"), config_dir=config_file.parent)
    merged = _resolve_sioux_od_contract(merged)
    _validate_common_run_dict(merged)
    if str(merged.get("mode")) != "batch":
        raise ValueError("batch run config must set mode=batch")
    kind = str(merged["kind"])
    if kind != "sioux_tntp":
        raise ValueError("batch mode only supports kind=sioux_tntp")
    batch_kind = str(merged.get("batch_kind", "sweep"))
    sweep_axis: str | None = None
    sweep_values: tuple[float, ...] = ()
    if batch_kind == "sweep":
        sweep = merged.get("sweep")
        if not isinstance(sweep, dict):
            raise TypeError("batch sweep config must provide a sweep mapping")
        sweep_axis = str(sweep.get("axis"))
        if sweep_axis not in {"zeta", "lambda_variance"}:
            raise ValueError("batch sweep.axis must be 'zeta' or 'lambda_variance'")
        raw_values = sweep.get("values")
        if not isinstance(raw_values, list) or not raw_values:
            raise ValueError("batch sweep.values must be a non-empty list")
        sweep_values = tuple(float(value) for value in raw_values)
    elif batch_kind == "shared_od_benchmark":
        if str(merged.get("od_mode", "single")) != "multi":
            raise ValueError("shared_od_benchmark batch requires od_mode=multi")
        if not isinstance(merged.get("eval_ods"), list) or not merged["eval_ods"]:
            raise ValueError("shared_od_benchmark batch requires non-empty eval_ods")
    else:
        raise ValueError("batch_kind must be 'sweep' or 'shared_od_benchmark'")
    output_path = _resolve_path(config_file.parent, merged["output_path"])
    output, checkpoint, early_stop, resume = _load_runtime_blocks(
        config_dir=config_file.parent,
        output_path=output_path,
        raw_config=merged,
    )
    comparison_eval = load_comparison_eval_config(_require_optional_mapping(merged, "comparison_eval"))
    _validate_single_kind_fields(kind, merged)
    _validate_comparison_eval(kind=kind, comparison_eval=comparison_eval)
    return BatchRunConfig(
        mode="batch",
        kind=kind,
        run_name=str(merged["run_name"]),
        scenario_name=str(merged["scenario_name"]),
        output_path=output_path,
        episodes=int(merged["episodes"]),
        average_runs=int(merged["average_runs"]),
        interval=int(merged["interval"]),
        epsilon=float(merged["epsilon"]),
        alpha=float(merged["alpha"]),
        beta=float(merged["beta"]),
        seed=int(merged["seed"]),
        output=output,
        checkpoint=checkpoint,
        early_stop=early_stop,
        resume=resume,
        batch_kind=batch_kind,
        sweep_axis=sweep_axis,
        sweep_values=sweep_values,
        zeta=_optional_float(merged.get("zeta")),
        lambda_mean=_optional_float(merged.get("lambda_mean")),
        lambda_variance=_optional_float(merged.get("lambda_variance")),
        algorithms=tuple(str(name) for name in merged.get("algorithms", [])),
        max_steps=_optional_int(merged.get("max_steps")),
        origin=_optional_int(merged.get("origin")),
        destination=_optional_int(merged.get("destination")),
        od_mode=str(merged.get("od_mode", "single")),
        train_ods_ref=_optional_str(merged.get("train_ods_ref")),
        eval_ods_ref=_optional_str(merged.get("eval_ods_ref")),
        train_ods=_tuple_od_pairs(merged.get("train_ods")),
        eval_ods=_tuple_od_pairs(merged.get("eval_ods")),
        network_path=_optional_path(config_file.parent, merged.get("network_path")),
        trips_path=_optional_path(config_file.parent, merged.get("trips_path")),
        nu=_optional_float(merged.get("nu")),
        reference_mode=_optional_str(merged.get("reference_mode")),
        comparison_eval=comparison_eval,
        benchmark=load_benchmark_config(_require_optional_mapping(merged, "benchmark")),
        device=str(merged.get("device", "auto")),
        online_eval_device=str(merged.get("online_eval_device", "cpu")),
    )


def load_matrix_run_config(config_path: str | Path) -> MatrixRunConfig:
    config_file = Path(config_path).resolve()
    raw_config = _load_mapping(config_file, "matrix config")
    if str(raw_config.get("mode")) != "matrix":
        raise ValueError("matrix run config must set mode=matrix")
    run_refs = raw_config.get("run_refs")
    if not isinstance(run_refs, list) or not run_refs:
        raise ValueError("matrix run config must provide a non-empty run_refs list")
    output_path = _resolve_path(config_file.parent, raw_config["output_path"])
    output = load_output_config(config_dir=config_file.parent, output_root=output_path.parent, raw_output=raw_config.get("output"))
    return MatrixRunConfig(
        matrix_name=str(raw_config["matrix_name"]),
        output_path=output_path,
        run_refs=tuple(_resolve_path(config_file.parent, value) for value in run_refs),
        output=output,
    )


def compose_run_config(*, raw_config: dict[str, Any], config_dir: Path) -> dict[str, Any]:
    scenario_layer = _load_optional_reference_mapping(config_dir=config_dir, raw_reference=raw_config.get("scenario"), label="scenario")
    preset_layer = _load_optional_reference_mapping(config_dir=config_dir, raw_reference=raw_config.get("preset"), label="preset")
    local_layer = {key: value for key, value in raw_config.items() if key not in {"scenario", "preset"}}
    merged_config: dict[str, Any] = {}
    _deep_update(merged_config, scenario_layer)
    _deep_update(merged_config, preset_layer)
    _deep_update(merged_config, local_layer)
    return merged_config


def load_output_config(*, config_dir: Path, output_root: Path, raw_output: dict[str, Any] | None) -> OutputConfig:
    output_dict = raw_output or {}
    return OutputConfig(
        log_dir=_resolve_output_path(config_dir, output_root, output_dict.get("log_dir", "../../artifacts/logs")),
        ckpt_dir=_resolve_output_path(config_dir, output_root, output_dict.get("ckpt_dir", "../../artifacts/logs/checkpoints")),
        log_name_pattern=str(output_dict.get("log_name_pattern", "{csv}_{mode}_{ts}.log")),
        ckpt_name_pattern=str(
            output_dict.get("ckpt_name_pattern", "{csv}_{mode}_{ts}_{algorithm}_run{run}_{tag}.ckpt.json")
        ),
    )


def load_checkpoint_config(raw_checkpoint: dict[str, Any] | None) -> CheckpointConfig:
    checkpoint_dict = raw_checkpoint or {}
    return CheckpointConfig(
        enabled=bool(checkpoint_dict.get("enabled", False)),
        every_episodes=int(checkpoint_dict.get("every_episodes", 1000)),
        save_latest=bool(checkpoint_dict.get("save_latest", True)),
        save_best=bool(checkpoint_dict.get("save_best", False)),
    )


def load_early_stop_config(raw_early_stop: dict[str, Any] | None) -> EarlyStopConfig:
    early_stop_dict = raw_early_stop or {}
    return EarlyStopConfig(
        enabled=bool(early_stop_dict.get("enabled", False)),
        metric=str(early_stop_dict.get("metric", "policy_gap")),
        patience_intervals=int(early_stop_dict.get("patience_intervals", 10)),
        min_delta=float(early_stop_dict.get("min_delta", 0.0)),
        warmup_episodes=int(early_stop_dict.get("warmup_episodes", 0)),
    )


def load_resume_config(*, config_dir: Path, output_root: Path, raw_resume: dict[str, Any] | None) -> ResumeConfig:
    resume_dict = raw_resume or {}
    raw_checkpoint_dir = resume_dict.get("checkpoint_dir")
    checkpoint_dir = None
    if raw_checkpoint_dir not in (None, ""):
        checkpoint_dir = _resolve_output_path(config_dir, output_root, raw_checkpoint_dir)
    return ResumeConfig(enabled=bool(resume_dict.get("enabled", False)), checkpoint_dir=checkpoint_dir)


def load_comparison_eval_config(raw_comparison_eval: dict[str, Any] | None) -> ComparisonEvalConfig:
    comparison_eval_dict = raw_comparison_eval or {}
    return ComparisonEvalConfig(
        enabled=bool(comparison_eval_dict.get("enabled", False)),
        evaluation_episodes=int(comparison_eval_dict.get("evaluation_episodes", 2048)),
        budget_alpha=float(comparison_eval_dict.get("budget_alpha", 1.05)),
        budget_source=str(comparison_eval_dict.get("budget_source", "let_path_mean_cost")),
        seed_offset=int(comparison_eval_dict.get("seed_offset", 100000)),
    )


def load_benchmark_config(raw_benchmark: dict[str, Any] | None) -> BenchmarkConfig:
    benchmark_dict = raw_benchmark or {}
    return BenchmarkConfig(
        name=_optional_str(benchmark_dict.get("name")),
        family=_optional_str(benchmark_dict.get("family")),
        metric_name=str(benchmark_dict.get("metric_name", "metric")),
    )


def _validate_common_run_dict(raw_config: dict[str, Any]) -> None:
    required_keys = ["mode", "kind", "run_name", "scenario_name", "output_path", "episodes", "average_runs", "interval", "epsilon", "alpha", "beta", "seed"]
    missing_keys = [key for key in required_keys if key not in raw_config]
    if missing_keys:
        raise KeyError(f"missing required run config keys: {missing_keys}")
    if int(raw_config["episodes"]) <= 0 or int(raw_config["average_runs"]) <= 0 or int(raw_config["interval"]) <= 0:
        raise ValueError("episodes, average_runs, and interval must be positive")
    if int(raw_config["episodes"]) % int(raw_config["interval"]) != 0:
        raise ValueError("episodes must be divisible by interval")
    epsilon = float(raw_config["epsilon"])
    if not 0.0 <= epsilon <= 1.0:
        raise ValueError("epsilon must be within [0, 1]")
    if float(raw_config["alpha"]) <= 0.0 or float(raw_config["beta"]) <= 0.0:
        raise ValueError("alpha and beta must be positive")


def _validate_single_kind_fields(kind: str, raw_config: dict[str, Any]) -> None:
    if kind != "sioux_tntp":
        raise ValueError(f"unsupported kind: {kind}")
    required = ["zeta", "lambda_mean", "lambda_variance", "max_steps", "origin", "destination", "algorithms"]
    missing = [key for key in required if key not in raw_config]
    if missing:
        raise KeyError(f"{kind} config missing required keys: {missing}")
    algorithms = tuple(str(name) for name in raw_config["algorithms"])
    unsupported = sorted(set(algorithms).difference({"cmc", "ctd", "ctd_lambda"}))
    if unsupported:
        raise ValueError(f"unsupported algorithms: {', '.join(unsupported)}")
    for lambda_name in ("lambda_mean", "lambda_variance"):
        lambda_value = float(raw_config[lambda_name])
        if not 0.0 <= lambda_value <= 1.0:
            raise ValueError(f"{lambda_name} must be within [0, 1], got {lambda_value}")
    if kind == "sioux_tntp":
        for key in ("network_path", "trips_path", "od_mode", "train_ods_ref", "eval_ods_ref", "train_ods", "eval_ods"):
            if key not in raw_config:
                raise KeyError(f"sioux_tntp config requires {key}")
        if not _uses_canonical_sioux_tables(raw_config):
            if "nu" not in raw_config or raw_config.get("nu") is None:
                raise KeyError("sioux_tntp legacy TNTP config requires nu")
        return


def _validate_comparison_eval(*, kind: str, comparison_eval: ComparisonEvalConfig) -> None:
    if not comparison_eval.enabled:
        return
    if comparison_eval.evaluation_episodes <= 0:
        raise ValueError("comparison_eval.evaluation_episodes must be positive when enabled")
    if comparison_eval.budget_alpha <= 0.0:
        raise ValueError("comparison_eval.budget_alpha must be positive when enabled")
    if comparison_eval.budget_source != "let_path_mean_cost":
        raise ValueError("comparison_eval.budget_source must be 'let_path_mean_cost'")


def _load_runtime_blocks(
    *,
    config_dir: Path,
    output_path: Path,
    raw_config: dict[str, Any],
) -> tuple[OutputConfig, CheckpointConfig, EarlyStopConfig, ResumeConfig]:
    output_root = output_path.parent
    return (
        load_output_config(config_dir=config_dir, output_root=output_root, raw_output=_require_optional_mapping(raw_config, "output")),
        load_checkpoint_config(_require_optional_mapping(raw_config, "checkpoint")),
        load_early_stop_config(_require_optional_mapping(raw_config, "early_stop")),
        load_resume_config(config_dir=config_dir, output_root=output_root, raw_resume=_require_optional_mapping(raw_config, "resume")),
    )


def _load_mapping(path: Path, label: str) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"{label} file does not exist: {path}")
    suffix = path.suffix.lower()
    if suffix == ".json":
        import json

        raw_mapping = json.loads(path.read_text(encoding="utf-8"))
    elif suffix in {".yaml", ".yml"}:
        raw_mapping = yaml.safe_load(path.read_text(encoding="utf-8"))
    else:
        raise ValueError(f"unsupported config extension for {label}: {path}")
    if not isinstance(raw_mapping, dict):
        raise TypeError(f"{label} must be a mapping: {path}")
    return raw_mapping


def _load_optional_reference_mapping(*, config_dir: Path, raw_reference: Any, label: str) -> dict[str, Any]:
    if raw_reference is None:
        return {}
    if isinstance(raw_reference, (str, Path)):
        reference_path = _resolve_path(config_dir, raw_reference)
        loaded_mapping = _load_mapping(reference_path, label)
        return _normalize_reference_paths(loaded_mapping, reference_path.parent)
    if isinstance(raw_reference, dict):
        if "path" in raw_reference:
            reference_path = _resolve_path(config_dir, raw_reference["path"])
            loaded_mapping = _load_mapping(reference_path, label)
            loaded_mapping = _normalize_reference_paths(loaded_mapping, reference_path.parent)
            inline_override = {key: value for key, value in raw_reference.items() if key != "path"}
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


def _resolve_path(config_dir: Path, raw_path: str | Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (config_dir / path).resolve()


def _resolve_output_path(config_dir: Path, output_root: Path, raw_path: str | Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    if len(path.parts) == 1:
        return (output_root / path).resolve()
    return (config_dir / path).resolve()


def _load_shared_od_lists(odlists_path: Path | None = None) -> dict[str, list[list[int]]]:
    if odlists_path is None:
        odlists_path = REPO_ROOT / "data" / "datasets" / "siouxfalls" / "odlists.yaml"
    if not odlists_path.is_file():
        raise FileNotFoundError(f"shared odlists missing: {odlists_path}")
    payload = yaml.safe_load(odlists_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("od_lists"), dict):
        raise ValueError(f"invalid shared SiouxFalls odlists payload: {odlists_path}")
    od_lists = payload["od_lists"]
    normalized: dict[str, list[list[int]]] = {}
    for name, raw_pairs in od_lists.items():
        normalized[str(name)] = _normalize_od_pairs(name=str(name), raw_pairs=raw_pairs)
    return normalized


def _normalize_od_pairs(*, name: str, raw_pairs: Any) -> list[list[int]]:
    if not isinstance(raw_pairs, list) or not raw_pairs:
        raise ValueError(f"shared od list '{name}' must be a non-empty list")
    normalized: list[list[int]] = []
    for raw_pair in raw_pairs:
        if not isinstance(raw_pair, (list, tuple)) or len(raw_pair) != 2:
            raise ValueError(f"invalid od pair in shared list '{name}': {raw_pair!r}")
        normalized.append([int(raw_pair[0]), int(raw_pair[1])])
    return normalized


def _resolve_sioux_od_contract(raw_config: dict[str, Any]) -> dict[str, Any]:
    if str(raw_config.get("kind")) != "sioux_tntp":
        return raw_config
    od_mode = str(raw_config.get("od_mode", "")).strip().lower()
    train_ods_ref = raw_config.get("train_ods_ref")
    eval_ods_ref = raw_config.get("eval_ods_ref")
    if od_mode not in {"single", "multi"}:
        raise ValueError("sioux_tntp config requires od_mode to be 'single' or 'multi'")
    if not isinstance(train_ods_ref, str) or not train_ods_ref:
        raise ValueError("sioux_tntp config requires non-empty train_ods_ref")
    if not isinstance(eval_ods_ref, str) or not eval_ods_ref:
        raise ValueError("sioux_tntp config requires non-empty eval_ods_ref")
    raw_od_path = raw_config.get("od_path")
    odlists_path = (
        _resolve_path(REPO_ROOT, raw_od_path)
        if isinstance(raw_od_path, (str, Path))
        else REPO_ROOT / "data" / "datasets" / "siouxfalls" / "odlists.yaml"
    )
    od_lists = _load_shared_od_lists(odlists_path)
    if train_ods_ref not in od_lists:
        raise KeyError(f"unknown train_ods_ref '{train_ods_ref}' in shared SiouxFalls odlists")
    if eval_ods_ref not in od_lists:
        raise KeyError(f"unknown eval_ods_ref '{eval_ods_ref}' in shared SiouxFalls odlists")
    train_ods = od_lists[train_ods_ref][:1] if od_mode == "single" else list(od_lists[train_ods_ref])
    eval_ods = od_lists[eval_ods_ref][:1] if od_mode == "single" else list(od_lists[eval_ods_ref])
    normalized = dict(raw_config)
    normalized["od_mode"] = od_mode
    normalized["train_ods_ref"] = train_ods_ref
    normalized["eval_ods_ref"] = eval_ods_ref
    normalized["train_ods"] = train_ods
    normalized["eval_ods"] = eval_ods
    normalized["od_path"] = str(odlists_path)
    normalized["origin"] = int(train_ods[0][0])
    normalized["destination"] = int(train_ods[0][1])
    return normalized


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    return int(value)


def _optional_float(value: Any) -> float | None:
    if value is None:
        return None
    return float(value)


def _optional_str(value: Any) -> str | None:
    if value is None:
        return None
    return str(value)


def _tuple_od_pairs(value: Any) -> tuple[tuple[int, int], ...]:
    if value is None:
        return ()
    if not isinstance(value, list):
        raise TypeError("od pairs must be a list when provided")
    return tuple((int(item[0]), int(item[1])) for item in value)


def _optional_path(config_dir: Path, raw_path: Any) -> Path | None:
    if raw_path is None:
        return None
    return _resolve_path(config_dir, raw_path)


def _require_optional_mapping(raw_config: dict[str, Any], field_name: str) -> dict[str, Any] | None:
    raw_value = raw_config.get(field_name)
    if raw_value is None:
        return None
    if not isinstance(raw_value, dict):
        raise TypeError(f"{field_name} must be a mapping when provided")
    return raw_value


def _normalize_reference_paths(raw_mapping: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    normalized = dict(raw_mapping)
    for key in ("network_path", "trips_path", "output_path", "od_path"):
        value = normalized.get(key)
        if isinstance(value, str) and not Path(value).is_absolute():
            normalized[key] = str((base_dir / value).resolve())
    if isinstance(normalized.get("run_refs"), list):
        normalized["run_refs"] = [
            str((base_dir / value).resolve()) if isinstance(value, str) and not Path(value).is_absolute() else value
            for value in normalized["run_refs"]
        ]
    return normalized


def _uses_canonical_sioux_tables(raw_config: dict[str, Any]) -> bool:
    network_path = raw_config.get("network_path")
    trips_path = raw_config.get("trips_path")
    if not isinstance(network_path, str) or not isinstance(trips_path, str):
        return False
    return Path(network_path).suffix.lower() == ".csv" and Path(trips_path).suffix.lower() == ".csv"
