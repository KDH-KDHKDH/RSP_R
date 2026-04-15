from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union

import yaml


PathLike = Union[str, Path]


@dataclass(frozen=True)
class OutputConfig:
    log_dir: Path
    event_log_dir: Path
    ckpt_dir: Path
    log_name_pattern: str
    event_name_pattern: str
    ckpt_name_pattern: str


@dataclass(frozen=True)
class CheckpointConfig:
    enabled: bool
    every_iterations: int
    save_latest: bool
    save_best: bool


@dataclass(frozen=True)
class ResumeConfig:
    enabled: bool
    checkpoint_dir: Optional[Path]


@dataclass(frozen=True)
class RuntimeConfig:
    checkpoint: CheckpointConfig
    resume: ResumeConfig


@dataclass(frozen=True)
class SourceSpec:
    repo: str
    entrypoints: Mapping[str, str]
    alignment_mode: str
    map_id: Optional[int]
    dataset_name: Optional[str]


@dataclass(frozen=True)
class BenchmarkConfig:
    name: str
    family: Optional[str]
    metric_name: str


@dataclass(frozen=True)
class ScenarioConfig:
    name: str
    dataset_kind: str
    dataset_options: Mapping[str, Any]
    origin: int
    destination: int
    od_pairs: Tuple[Tuple[int, int], ...]
    od_mode: Optional[str]
    train_ods_ref: Optional[str]
    eval_ods_ref: Optional[str]
    source: SourceSpec


@dataclass(frozen=True)
class SingleRunConfig:
    mode: str
    run_name: str
    scenario_name: str
    dataset_kind: str
    dataset_options: Mapping[str, Any]
    origin: int
    destination: int
    zeta: float
    budget_alpha: float
    evaluation_samples: int
    gap_tolerance: float
    max_iterations: int
    solver_backend: str
    output_path: Path
    output: OutputConfig
    runtime: RuntimeConfig
    od_mode: Optional[str]
    train_ods_ref: Optional[str]
    eval_ods_ref: Optional[str]
    benchmark: Optional[BenchmarkConfig]
    source: SourceSpec
    config_paths: Mapping[str, Optional[str]]


@dataclass(frozen=True)
class BatchRunConfig:
    mode: str
    run_name: str
    scenario_name: str
    dataset_kind: str
    dataset_options: Mapping[str, Any]
    od_pairs: Tuple[Tuple[int, int], ...]
    zeta: float
    budget_alpha: float
    evaluation_samples: int
    gap_tolerance: float
    max_iterations: int
    solver_backend: str
    output_path: Path
    output: OutputConfig
    runtime: RuntimeConfig
    od_mode: Optional[str]
    train_ods_ref: Optional[str]
    eval_ods_ref: Optional[str]
    benchmark: Optional[BenchmarkConfig]
    source: SourceSpec
    config_paths: Mapping[str, Optional[str]]


@dataclass(frozen=True)
class MatrixRunConfig:
    mode: str
    matrix_name: str
    scenario_paths: Tuple[Path, ...]
    zetas: Tuple[float, ...]
    budget_alpha: float
    evaluation_samples: int
    gap_tolerance: float
    max_iterations: int
    solver_backend: str
    output_root: Path
    output: OutputConfig
    runtime: RuntimeConfig
    benchmark: Optional[BenchmarkConfig]
    config_paths: Mapping[str, Optional[str]]


def load_run_config(config_path: PathLike) -> Dict[str, Any]:
    config_file = Path(config_path).resolve()
    raw_config = _load_yaml_mapping(config_file, "run config")
    mode = str(raw_config.get("mode", "")).strip()
    if not mode:
        raise KeyError("missing required config key: mode")
    if mode == "matrix":
        merged = compose_matrix_run_config(raw_config=raw_config, config_dir=config_file.parent)
    else:
        merged = compose_run_config(raw_config=raw_config, config_dir=config_file.parent)
    merged["config_paths"] = {
        "run": str(config_file),
        "scenario": str(_resolve_reference(config_file.parent, raw_config.get("scenario"))) if raw_config.get("scenario") else None,
        "preset": str(_resolve_reference(config_file.parent, raw_config.get("preset"))) if raw_config.get("preset") else None,
    }
    return merged


def load_single_run_config(config_path: PathLike) -> SingleRunConfig:
    config_file = Path(config_path).resolve()
    merged = load_run_config(config_file)
    if merged["mode"] != "single":
        raise ValueError("single runner requires mode=single")
    validate_single_config_dict(merged)
    output_path = _resolve_path(config_file.parent, merged["output_path"])
    return SingleRunConfig(
        mode="single",
        run_name=str(merged["run_name"]),
        scenario_name=str(merged["name"]),
        dataset_kind=str(_required_dataset_field(merged, "kind")),
        dataset_options=_dataset_options(merged),
        origin=int(_required_od_field(merged, "origin")),
        destination=int(_required_od_field(merged, "destination")),
        zeta=float(merged["zeta"]),
        budget_alpha=float(merged.get("budget_alpha", 1.05)),
        evaluation_samples=int(merged.get("evaluation_samples", 2048)),
        gap_tolerance=float(merged["gap_tolerance"]),
        max_iterations=int(merged["max_iterations"]),
        solver_backend=str(merged["solver_backend"]),
        output_path=output_path,
        output=load_output_config(
            config_dir=config_file.parent,
            output_root=output_path.parent,
            raw_output=merged.get("output"),
        ),
        runtime=load_runtime_config(
            config_dir=config_file.parent,
            output_root=output_path.parent,
            raw_runtime=merged.get("runtime"),
        ),
        od_mode=_optional_str(merged.get("od_mode")),
        train_ods_ref=_optional_str(merged.get("train_ods_ref")),
        eval_ods_ref=_optional_str(merged.get("eval_ods_ref")),
        benchmark=_load_benchmark_config(merged.get("benchmark")),
        source=_read_source_spec(merged),
        config_paths=merged["config_paths"],
    )


def load_batch_run_config(config_path: PathLike) -> BatchRunConfig:
    config_file = Path(config_path).resolve()
    merged = load_run_config(config_file)
    if merged["mode"] != "batch":
        raise ValueError("batch runner requires mode=batch")
    validate_batch_config_dict(merged)
    output_path = _resolve_path(config_file.parent, merged["output_path"])
    return BatchRunConfig(
        mode="batch",
        run_name=str(merged["run_name"]),
        scenario_name=str(merged["name"]),
        dataset_kind=str(_required_dataset_field(merged, "kind")),
        dataset_options=_dataset_options(merged),
        od_pairs=_read_od_pairs(merged),
        zeta=float(merged["zeta"]),
        budget_alpha=float(merged.get("budget_alpha", 1.05)),
        evaluation_samples=int(merged.get("evaluation_samples", 2048)),
        gap_tolerance=float(merged["gap_tolerance"]),
        max_iterations=int(merged["max_iterations"]),
        solver_backend=str(merged["solver_backend"]),
        output_path=output_path,
        output=load_output_config(
            config_dir=config_file.parent,
            output_root=output_path.parent,
            raw_output=merged.get("output"),
        ),
        runtime=_validate_runtime_for_mode(
            mode="batch",
            runtime=load_runtime_config(
                config_dir=config_file.parent,
                output_root=output_path.parent,
                raw_runtime=merged.get("runtime"),
            ),
        ),
        od_mode=_optional_str(merged.get("od_mode")),
        train_ods_ref=_optional_str(merged.get("train_ods_ref")),
        eval_ods_ref=_optional_str(merged.get("eval_ods_ref")),
        benchmark=_load_benchmark_config(merged.get("benchmark")),
        source=_read_source_spec(merged),
        config_paths=merged["config_paths"],
    )


def load_matrix_run_config(config_path: PathLike) -> MatrixRunConfig:
    config_file = Path(config_path).resolve()
    merged = load_run_config(config_file)
    if merged["mode"] != "matrix":
        raise ValueError("matrix runner requires mode=matrix")
    validate_matrix_config_dict(merged)
    output_root = _resolve_path(config_file.parent, merged["output_root"])
    scenario_paths = tuple(_resolve_path(config_file.parent, scenario_path) for scenario_path in merged["scenarios"])
    return MatrixRunConfig(
        mode="matrix",
        matrix_name=str(merged["matrix_name"]),
        scenario_paths=scenario_paths,
        zetas=tuple(float(value) for value in merged["zetas"]),
        budget_alpha=float(merged.get("budget_alpha", 1.05)),
        evaluation_samples=int(merged.get("evaluation_samples", 2048)),
        gap_tolerance=float(merged["gap_tolerance"]),
        max_iterations=int(merged["max_iterations"]),
        solver_backend=str(merged["solver_backend"]),
        output_root=output_root,
        output=load_output_config(
            config_dir=config_file.parent,
            output_root=output_root,
            raw_output=merged.get("output"),
        ),
        runtime=_validate_runtime_for_mode(
            mode="matrix",
            runtime=load_runtime_config(
                config_dir=config_file.parent,
                output_root=output_root,
                raw_runtime=merged.get("runtime"),
            ),
        ),
        benchmark=_load_benchmark_config(merged.get("benchmark")),
        config_paths=merged["config_paths"],
    )


def load_scenario_config(config_path: PathLike) -> ScenarioConfig:
    scenario_file = Path(config_path).resolve()
    raw_scenario = _resolve_nested_paths(scenario_file.parent, _load_yaml_mapping(scenario_file, "scenario"))
    validate_scenario_dict(raw_scenario)
    return ScenarioConfig(
        name=str(raw_scenario["name"]),
        dataset_kind=str(_required_dataset_field(raw_scenario, "kind")),
        dataset_options=_dataset_options(raw_scenario),
        origin=int(_required_od_field(raw_scenario, "origin")),
        destination=int(_required_od_field(raw_scenario, "destination")),
        od_pairs=_read_od_pairs(raw_scenario),
        od_mode=_optional_str(raw_scenario.get("od_mode")),
        train_ods_ref=_optional_str(raw_scenario.get("train_ods_ref")),
        eval_ods_ref=_optional_str(raw_scenario.get("eval_ods_ref")),
        source=_read_source_spec(raw_scenario),
    )


def compose_run_config(*, raw_config: Dict[str, Any], config_dir: Path) -> Dict[str, Any]:
    scenario_layer = _load_optional_reference_mapping(config_dir=config_dir, raw_reference=raw_config.get("scenario"), label="scenario")
    preset_layer = _load_optional_reference_mapping(config_dir=config_dir, raw_reference=raw_config.get("preset"), label="preset")
    local_layer = _resolve_nested_paths(config_dir, {key: value for key, value in raw_config.items() if key not in {"scenario", "preset"}})
    merged: Dict[str, Any] = {}
    _deep_update(merged, scenario_layer)
    _deep_update(merged, preset_layer)
    _deep_update(merged, local_layer)
    return merged


def compose_matrix_run_config(*, raw_config: Dict[str, Any], config_dir: Path) -> Dict[str, Any]:
    preset_layer = _load_optional_reference_mapping(config_dir=config_dir, raw_reference=raw_config.get("preset"), label="preset")
    local_layer = _resolve_nested_paths(config_dir, {key: value for key, value in raw_config.items() if key != "preset"})
    merged: Dict[str, Any] = {}
    _deep_update(merged, preset_layer)
    _deep_update(merged, local_layer)
    return merged


def validate_scenario_dict(raw_scenario: Mapping[str, Any]) -> None:
    required_keys = ["name", "dataset", "od", "source_repo", "source_alignment_mode"]
    missing = [key for key in required_keys if key not in raw_scenario]
    if missing:
        raise KeyError("missing required scenario keys: %s" % missing)
    _required_dataset_field(raw_scenario, "kind")
    _required_od_field(raw_scenario, "origin")
    _required_od_field(raw_scenario, "destination")
    _read_od_pairs(raw_scenario)
    _read_source_entrypoints(raw_scenario)


def validate_single_config_dict(raw_config: Mapping[str, Any]) -> None:
    _validate_common_run_fields(raw_config)
    if "output_path" not in raw_config:
        raise KeyError("missing required config key: output_path")
    _required_od_field(raw_config, "origin")
    _required_od_field(raw_config, "destination")
    _read_source_entrypoints(raw_config)


def validate_batch_config_dict(raw_config: Mapping[str, Any]) -> None:
    _validate_common_run_fields(raw_config)
    if "output_path" not in raw_config:
        raise KeyError("missing required config key: output_path")
    _read_od_pairs(raw_config)
    _read_source_entrypoints(raw_config)


def validate_matrix_config_dict(raw_config: Mapping[str, Any]) -> None:
    required_keys = ["matrix_name", "scenarios", "zetas", "gap_tolerance", "max_iterations", "solver_backend", "output_root"]
    missing = [key for key in required_keys if key not in raw_config]
    if missing:
        raise KeyError("missing required matrix config keys: %s" % missing)
    scenarios = raw_config["scenarios"]
    if not isinstance(scenarios, Sequence) or not scenarios:
        raise ValueError("matrix scenarios must be a non-empty sequence")
    zetas = raw_config["zetas"]
    if not isinstance(zetas, Sequence) or not zetas:
        raise ValueError("matrix zetas must be a non-empty sequence")
    _validate_positive_float(raw_config["gap_tolerance"], "gap_tolerance")
    _validate_positive_int(raw_config["max_iterations"], "max_iterations")
    _validate_solver_backend(raw_config["solver_backend"])


def load_output_config(*, config_dir: Path, output_root: Path, raw_output: Optional[Mapping[str, Any]]) -> OutputConfig:
    output_mapping = dict(raw_output or {})
    return OutputConfig(
        log_dir=_resolve_output_path(config_dir, output_root, output_mapping.get("log_dir", "logs")),
        event_log_dir=_resolve_output_path(config_dir, output_root, output_mapping.get("event_log_dir", output_mapping.get("log_dir", "logs"))),
        ckpt_dir=_resolve_output_path(config_dir, output_root, output_mapping.get("ckpt_dir", "checkpoints")),
        log_name_pattern=str(output_mapping.get("log_name_pattern", "{name_token}_{mode}_{ts}.log")),
        event_name_pattern=str(output_mapping.get("event_name_pattern", "{name_token}_{mode}_{ts}.jsonl")),
        ckpt_name_pattern=str(output_mapping.get("ckpt_name_pattern", "{name_token}_{mode}_{ts}_iter_{iteration}.ckpt.json")),
    )


def load_runtime_config(*, config_dir: Path, output_root: Path, raw_runtime: Optional[Mapping[str, Any]]) -> RuntimeConfig:
    runtime_mapping = dict(raw_runtime or {})
    checkpoint_mapping = dict(runtime_mapping.get("checkpoint") or {})
    resume_mapping = dict(runtime_mapping.get("resume") or {})
    runtime = RuntimeConfig(
        checkpoint=CheckpointConfig(
            enabled=bool(checkpoint_mapping.get("enabled", False)),
            every_iterations=int(checkpoint_mapping.get("every_iterations", 5)),
            save_latest=bool(checkpoint_mapping.get("save_latest", True)),
            save_best=bool(checkpoint_mapping.get("save_best", False)),
        ),
        resume=ResumeConfig(
            enabled=bool(resume_mapping.get("enabled", False)),
            checkpoint_dir=_resolve_output_path(config_dir, output_root, resume_mapping["checkpoint_dir"])
            if resume_mapping.get("checkpoint_dir") is not None
            else None,
        ),
    )
    _validate_runtime_config(runtime)
    return runtime


def _validate_common_run_fields(raw_config: Mapping[str, Any]) -> None:
    required_keys = ["run_name", "name", "dataset", "zeta", "gap_tolerance", "max_iterations", "solver_backend", "source_repo", "source_alignment_mode"]
    missing = [key for key in required_keys if key not in raw_config]
    if missing:
        raise KeyError("missing required config keys: %s" % missing)
    _required_dataset_field(raw_config, "kind")
    _validate_non_negative_float(raw_config["zeta"], "zeta")
    _validate_positive_float(raw_config.get("budget_alpha", 1.05), "budget_alpha")
    _validate_positive_int(raw_config.get("evaluation_samples", 2048), "evaluation_samples")
    _validate_positive_float(raw_config["gap_tolerance"], "gap_tolerance")
    _validate_positive_int(raw_config["max_iterations"], "max_iterations")
    _validate_solver_backend(raw_config["solver_backend"])
    _load_benchmark_config(raw_config.get("benchmark"))


def _validate_runtime_config(runtime: RuntimeConfig) -> None:
    if runtime.checkpoint.every_iterations <= 0:
        raise ValueError("checkpoint.every_iterations must be positive")
    if runtime.resume.enabled and runtime.resume.checkpoint_dir is None:
        raise ValueError("resume.checkpoint_dir must be set when runtime.resume.enabled=true")


def _validate_runtime_for_mode(*, mode: str, runtime: RuntimeConfig) -> RuntimeConfig:
    _validate_runtime_config(runtime)
    if mode in {"batch", "matrix"}:
        if runtime.checkpoint.enabled:
            raise ValueError("%s mode does not support runtime checkpointing" % mode)
        if runtime.resume.enabled:
            raise ValueError("%s mode does not support runtime resume" % mode)
    return runtime


def _validate_solver_backend(value: Any) -> None:
    solver_backend = str(value)
    if solver_backend not in {"osqp", "cuosqp"}:
        raise ValueError("solver_backend must be 'osqp' or 'cuosqp'")


def _read_source_spec(raw_mapping: Mapping[str, Any]) -> SourceSpec:
    dataset = raw_mapping.get("dataset")
    dataset_name = None
    if isinstance(dataset, Mapping) and dataset.get("dataset_name") is not None:
        dataset_name = str(dataset["dataset_name"])
    if raw_mapping.get("source_dataset_name") is not None:
        dataset_name = str(raw_mapping["source_dataset_name"])
    map_id = None
    if isinstance(dataset, Mapping) and dataset.get("map_id") is not None:
        map_id = int(dataset["map_id"])
    if raw_mapping.get("source_map_id") is not None:
        map_id = int(raw_mapping["source_map_id"])
    return SourceSpec(
        repo=str(raw_mapping["source_repo"]),
        entrypoints=_read_source_entrypoints(raw_mapping),
        alignment_mode=str(raw_mapping["source_alignment_mode"]),
        map_id=map_id,
        dataset_name=dataset_name,
    )


def _read_source_entrypoints(raw_mapping: Mapping[str, Any]) -> Mapping[str, str]:
    raw_entrypoints = raw_mapping.get("source_entrypoints")
    if isinstance(raw_entrypoints, Mapping):
        entrypoints = {str(key): str(value) for key, value in dict(raw_entrypoints).items() if str(value).strip()}
        if entrypoints:
            return entrypoints
    if raw_mapping.get("entrypoint") is not None:
        return {"matlab": str(raw_mapping["entrypoint"])}
    raise KeyError("source_entrypoints must be a non-empty mapping")


def _required_dataset_field(raw_mapping: Mapping[str, Any], key: str) -> Any:
    dataset = raw_mapping.get("dataset")
    if not isinstance(dataset, Mapping):
        raise TypeError("dataset must be a mapping")
    if key not in dataset:
        raise KeyError("dataset is missing required key: %s" % key)
    return dataset[key]


def _dataset_options(raw_mapping: Mapping[str, Any]) -> Mapping[str, Any]:
    dataset = raw_mapping.get("dataset")
    if not isinstance(dataset, Mapping):
        raise TypeError("dataset must be a mapping")
    return {key: value for key, value in dict(dataset).items() if key != "kind"}


def _required_od_field(raw_mapping: Mapping[str, Any], key: str) -> Any:
    od_mapping = raw_mapping.get("od")
    if not isinstance(od_mapping, Mapping):
        raise TypeError("od must be a mapping")
    if key not in od_mapping:
        raise KeyError("od is missing required key: %s" % key)
    return od_mapping[key]


def _read_od_pairs(raw_mapping: Mapping[str, Any]) -> Tuple[Tuple[int, int], ...]:
    raw_pairs = raw_mapping.get("od_pairs")
    if isinstance(raw_pairs, Sequence) and raw_pairs:
        parsed_pairs: List[Tuple[int, int]] = []
        for pair in raw_pairs:
            if not isinstance(pair, Sequence) or len(pair) != 2:
                raise ValueError("each od_pairs entry must contain exactly two node ids")
            origin = int(pair[0])
            destination = int(pair[1])
            if origin <= 0 or destination <= 0:
                raise ValueError("od pair node ids must be positive")
            parsed_pairs.append((origin, destination))
        return tuple(parsed_pairs)
    od_path = raw_mapping.get("od_path")
    od_mode = _optional_str(raw_mapping.get("od_mode"))
    train_ods_ref = _optional_str(raw_mapping.get("train_ods_ref"))
    eval_ods_ref = _optional_str(raw_mapping.get("eval_ods_ref"))
    if od_path is None or od_mode is None or (train_ods_ref is None and eval_ods_ref is None):
        raise ValueError("scenario or run must provide explicit od_pairs or shared od_path + od_mode + train/eval refs")
    od_payload = _load_yaml_mapping(Path(str(od_path)), "shared od list")
    raw_od_lists = od_payload.get("od_lists")
    if not isinstance(raw_od_lists, Mapping):
        raise ValueError("shared od list file must provide an od_lists mapping: %s" % od_path)
    if od_mode == "single":
        od_ref = eval_ods_ref or train_ods_ref
        if od_ref is None:
            raise ValueError("scenario or run must provide explicit od_pairs or shared od_path + od_mode + train/eval refs")
        parsed_pairs = _read_shared_od_ref(raw_od_lists=raw_od_lists, od_ref=od_ref, od_path=Path(str(od_path)))
        return (parsed_pairs[0],)
    if od_mode == "multi":
        parsed_pairs: List[Tuple[int, int]] = []
        seen_pairs = set()
        for od_ref in (train_ods_ref, eval_ods_ref):
            if od_ref is None:
                continue
            for pair in _read_shared_od_ref(raw_od_lists=raw_od_lists, od_ref=od_ref, od_path=Path(str(od_path))):
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                parsed_pairs.append(pair)
        return tuple(parsed_pairs)
    raise ValueError("unsupported od_mode: %s" % od_mode)


def _read_shared_od_ref(
    *,
    raw_od_lists: Mapping[str, Any],
    od_ref: str,
    od_path: Path,
) -> List[Tuple[int, int]]:
    raw_shared_pairs = raw_od_lists.get(od_ref)
    if not isinstance(raw_shared_pairs, Sequence) or not raw_shared_pairs:
        raise ValueError("shared od reference %s is missing or empty in %s" % (od_ref, od_path))
    parsed_pairs: List[Tuple[int, int]] = []
    for pair in raw_shared_pairs:
        if not isinstance(pair, Sequence) or len(pair) != 2:
            raise ValueError("each shared od pair must contain exactly two node ids")
        origin = int(pair[0])
        destination = int(pair[1])
        if origin <= 0 or destination <= 0:
            raise ValueError("od pair node ids must be positive")
        parsed_pairs.append((origin, destination))
    return parsed_pairs


def _load_benchmark_config(raw_benchmark: Optional[Mapping[str, Any]]) -> Optional[BenchmarkConfig]:
    if raw_benchmark is None:
        return None
    name = _optional_str(raw_benchmark.get("name"))
    if name is None:
        return None
    metric_name = _optional_str(raw_benchmark.get("metric_name")) or "empirical_mean_std_objective"
    return BenchmarkConfig(name=name, family=_optional_str(raw_benchmark.get("family")), metric_name=metric_name)


def _validate_positive_float(value: Any, label: str) -> None:
    if float(value) <= 0:
        raise ValueError("%s must be positive" % label)


def _validate_non_negative_float(value: Any, label: str) -> None:
    if float(value) < 0:
        raise ValueError("%s must be non-negative" % label)


def _validate_positive_int(value: Any, label: str) -> None:
    if int(value) <= 0:
        raise ValueError("%s must be positive" % label)


def _optional_str(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _resolve_path(config_dir: Path, raw_path: PathLike) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (config_dir / path).resolve()


def _resolve_reference(config_dir: Path, raw_reference: Any) -> Optional[Path]:
    if raw_reference is None:
        return None
    if isinstance(raw_reference, (str, Path)):
        return _resolve_path(config_dir, raw_reference)
    if isinstance(raw_reference, Mapping) and "path" in raw_reference:
        return _resolve_path(config_dir, raw_reference["path"])
    raise TypeError("reference must be a path or mapping")


def _resolve_output_path(config_dir: Path, output_root: Path, raw_path: PathLike) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    if len(path.parts) == 1:
        return (output_root / path).resolve()
    return (config_dir / path).resolve()


def _load_yaml_mapping(path: Path, label: str) -> Dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError("%s file does not exist: %s" % (label, path))
    with path.open("r", encoding="utf-8") as handle:
        raw_mapping = yaml.safe_load(handle) or {}
    if not isinstance(raw_mapping, dict):
        raise TypeError("%s must be a mapping: %s" % (label, path))
    return raw_mapping


def _load_optional_reference_mapping(*, config_dir: Path, raw_reference: Any, label: str) -> Dict[str, Any]:
    if raw_reference is None:
        return {}
    if isinstance(raw_reference, (str, Path)):
        reference_path = _resolve_path(config_dir, raw_reference)
        return _resolve_nested_paths(reference_path.parent, _load_yaml_mapping(reference_path, label))
    if isinstance(raw_reference, Mapping):
        reference_path = raw_reference.get("path")
        if reference_path is None:
            return _resolve_nested_paths(config_dir, dict(raw_reference))
        resolved_reference_path = _resolve_path(config_dir, reference_path)
        loaded_mapping = _resolve_nested_paths(resolved_reference_path.parent, _load_yaml_mapping(resolved_reference_path, label))
        inline_override = _resolve_nested_paths(config_dir, {key: value for key, value in dict(raw_reference).items() if key != "path"})
        _deep_update(loaded_mapping, inline_override)
        return loaded_mapping
    raise TypeError("%s must be a path or mapping" % label)


def _resolve_nested_paths(base_dir: Path, value: Any, key_name: Optional[str] = None) -> Any:
    if isinstance(value, Mapping):
        return {key: _resolve_nested_paths(base_dir, item, key_name=str(key)) for key, item in value.items()}
    if isinstance(value, list):
        return [_resolve_nested_paths(base_dir, item, key_name=key_name) for item in value]
    if isinstance(value, tuple):
        return tuple(_resolve_nested_paths(base_dir, item, key_name=key_name) for item in value)
    if isinstance(value, (str, Path)) and key_name is not None and (key_name.endswith("_path") or key_name.endswith("_root")):
        return str(_resolve_path(base_dir, value))
    return value


def _deep_update(target: Dict[str, Any], incoming: Mapping[str, Any]) -> None:
    for key, value in incoming.items():
        if isinstance(value, Mapping) and isinstance(target.get(key), dict):
            _deep_update(target[key], value)
            continue
        if isinstance(value, Mapping):
            target[key] = dict(value)
            continue
        target[key] = value
