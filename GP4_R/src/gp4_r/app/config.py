from __future__ import annotations

from pathlib import Path
from typing import Union

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent
CONFIG_ROOT = PROJECT_ROOT / "configs"


def _read_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"config must be a mapping: {path}")
    return payload


def _deep_merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _resolve_config_path(path_like: Union[str, Path]) -> Path:
    path = Path(path_like)
    if path.is_absolute():
        return path
    candidate_project = PROJECT_ROOT / path
    candidate_repo = REPO_ROOT / path
    if candidate_project.exists():
        return candidate_project.resolve()
    return candidate_repo.resolve()


def _resolve_layer_path(layer: str, ref: str) -> Path:
    candidate = Path(ref)
    if candidate.is_absolute():
        return candidate
    if str(ref).startswith(f"{PROJECT_ROOT.name}/"):
        return (REPO_ROOT / ref).resolve()
    return (CONFIG_ROOT / layer / ref).resolve()


def _normalize_run_fields(config: dict, *, config_path: Path) -> dict:
    if "mode" not in config:
        raise ValueError("run config missing required field: mode")
    if "scenario" not in config:
        raise ValueError("run config missing required field: scenario")
    if "preset" not in config:
        raise ValueError("run config missing required field: preset")

    mode = str(config["mode"])
    if mode not in {"single", "batch", "matrix"}:
        raise ValueError(f"unsupported run mode: {mode}")

    config["run_name"] = str(config.get("run_name", config_path.stem))
    config["seed"] = int(config.get("seed", 0))
    config["zeta"] = float(config.get("zeta", 1.0))
    if config["zeta"] <= 0:
        raise ValueError(f"zeta must be > 0, got {config['zeta']}")
    if "sampling_count" in config:
        sampling_count = int(config["sampling_count"])
        if sampling_count < 1:
            raise ValueError(f"sampling_count must be >= 1, got {sampling_count}")
        config["sampling_count"] = sampling_count

    for key in ["origin", "destination"]:
        if key in config and config[key] is not None:
            config[key] = int(config[key])

    output = dict(config.get("output", {}))
    output.setdefault("result_path", f"GP4_R/artifacts/official/{config['run_name']}.json")
    output.setdefault("log_dir", "GP4_R/artifacts/logs")
    config["output"] = output

    if mode == "batch":
        pairs = config.get("od_pairs", [])
        if not isinstance(pairs, list):
            raise ValueError("od_pairs must be a list for batch mode")
        normalized_pairs: list[list[int]] = []
        for idx, pair in enumerate(pairs):
            if not isinstance(pair, (list, tuple)):
                raise ValueError(f"od_pairs[{idx}] must be a 2-item list/tuple")
            if len(pair) != 2:
                raise ValueError(f"od_pairs[{idx}] must contain exactly 2 items")
            normalized_pairs.append([int(pair[0]), int(pair[1])])
        config["od_pairs"] = normalized_pairs
    return config


def load_run_config(config_path: Union[str, Path]) -> dict:
    run_path = _resolve_config_path(config_path)
    run_config = _read_yaml(run_path)

    scenario_path = _resolve_layer_path("scenarios", str(run_config.get("scenario", "")))
    preset_path = _resolve_layer_path("presets", str(run_config.get("preset", "")))

    scenario = _read_yaml(scenario_path)
    preset = _read_yaml(preset_path)

    merged = _deep_merge(scenario, preset)
    merged = _deep_merge(merged, run_config)

    merged["config_path"] = run_path.as_posix()
    merged["scenario_path"] = scenario_path.as_posix()
    merged["preset_path"] = preset_path.as_posix()
    return _normalize_run_fields(merged, config_path=run_path)


def load_matrix_config(config_path: Union[str, Path]) -> dict:
    matrix_path = _resolve_config_path(config_path)
    matrix_config = _read_yaml(matrix_path)
    runs = matrix_config.get("runs")
    if not isinstance(runs, list) or not runs:
        raise ValueError("matrix config must provide a non-empty runs list")
    return {
        "mode": "matrix",
        "matrix_name": str(matrix_config.get("matrix_name", matrix_path.stem)),
        "run_paths": [str(_resolve_config_path(run_ref)) for run_ref in runs],
        "config_path": matrix_path.as_posix(),
        "output": dict(matrix_config.get("output", {})),
    }
