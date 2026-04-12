from __future__ import annotations

from pathlib import Path
from typing import Any, Union

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent
CONFIG_ROOT = PROJECT_ROOT / "configs"
SHARED_ODLIST_PATH = REPO_ROOT / "data" / "datasets" / "siouxfalls" / "odlists.yaml"


def _read_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"config must be a mapping: {path}")
    return payload


def _resolve_repo_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path.resolve()
    if str(value).startswith(f"{PROJECT_ROOT.name}/"):
        return (REPO_ROOT / value).resolve()
    return (REPO_ROOT / path).resolve()


def _read_shared_odlists(path: Path) -> dict[str, list[list[int]]]:
    payload = _read_yaml(path)
    od_lists = payload.get("od_lists")
    if not isinstance(od_lists, dict):
        raise ValueError(f"shared odlists missing od_lists mapping: {SHARED_ODLIST_PATH}")
    normalized: dict[str, list[list[int]]] = {}
    for ref_name, pairs in od_lists.items():
        if not isinstance(pairs, list):
            raise ValueError(f"shared od list must be a list: {ref_name}")
        normalized[ref_name] = [[int(pair[0]), int(pair[1])] for pair in pairs]
    return normalized


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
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


def _resolve_od_pairs(config: dict[str, Any]) -> list[list[int]]:
    od_mode = str(config.get("od_mode", "single"))
    od_path = _resolve_repo_path(str(config.get("od_path") or SHARED_ODLIST_PATH.as_posix()))
    shared_odlists = _read_shared_odlists(od_path)
    ref_name = str(config.get("eval_ods_ref") or config.get("train_ods_ref") or "").strip()
    if ref_name:
        if ref_name not in shared_odlists:
            raise ValueError(f"unknown shared od ref: {ref_name}")
        pairs = shared_odlists[ref_name]
    else:
        explicit_pairs = config.get("od_pairs")
        if isinstance(explicit_pairs, list):
            pairs = [[int(pair[0]), int(pair[1])] for pair in explicit_pairs]
        elif config.get("origin") is not None and config.get("destination") is not None:
            pairs = [[int(config["origin"]), int(config["destination"])]]
        else:
            raise ValueError(
                "GE_DDRL_R run config requires eval_ods_ref, explicit od_pairs, or origin/destination"
            )

    if od_mode == "single":
        if not pairs:
            raise ValueError("single od_mode requires at least one od pair")
        return [pairs[0]]
    if od_mode == "multi":
        if not pairs:
            raise ValueError("multi od_mode requires at least one od pair")
        return pairs
    raise ValueError(f"unsupported od_mode: {od_mode}")


def _normalize_benchmark(config: dict[str, Any]) -> dict[str, Any] | None:
    benchmark = config.get("benchmark")
    if benchmark is None:
        return None
    if not isinstance(benchmark, dict):
        raise ValueError("benchmark config must be a mapping")
    if not benchmark.get("name"):
        raise ValueError("benchmark config missing required field: name")
    return {
        "name": str(benchmark["name"]),
        "family": benchmark.get("family"),
        "metric_name": str(benchmark.get("metric_name", "on_time_rate")),
    }


def _normalize_output(config: dict[str, Any], *, config_path: Path) -> dict[str, Any]:
    output = dict(config.get("output") or {})
    output.setdefault("result_path", f"GE_DDRL_R/artifacts/official/{config_path.stem}.json")
    output.setdefault("log_dir", "GE_DDRL_R/artifacts/logs")
    return output


def _normalize_run_fields(config: dict[str, Any], *, config_path: Path) -> dict[str, Any]:
    if "mode" not in config:
        raise ValueError("run config missing required field: mode")
    if "scenario" not in config:
        raise ValueError("run config missing required field: scenario")
    if "preset" not in config:
        raise ValueError("run config missing required field: preset")

    mode = str(config["mode"])
    if mode not in {"single", "batch"}:
        raise ValueError(f"unsupported run mode: {mode}")

    config["run_name"] = str(config.get("run_name", config_path.stem))
    config["algorithm"] = str(config.get("algorithm", "GE-DDRL"))
    config["seed"] = int(config.get("seed", 0))
    config["rsp_parameter"] = float(config.get("rsp_parameter", 1.0))
    raw_policy_backend = config.get("policy_backend", "training_core")
    if raw_policy_backend != "training_core":
        raise ValueError(f"unsupported policy_backend for maintained path: {raw_policy_backend}")
    raw_embedding_backend = config.get("embedding_backend", "upstream_path2vec")
    if raw_embedding_backend != "upstream_path2vec":
        raise ValueError(f"unsupported embedding_backend for maintained path: {raw_embedding_backend}")
    config["policy_backend"] = "training_core"
    config["embedding_backend"] = "upstream_path2vec"
    config["embedding_dim"] = int(config.get("embedding_dim", 16))
    config["train_episodes"] = int(config.get("train_episodes", 10))
    config["batch_size"] = int(config.get("batch_size", 8))
    config["layer_size"] = int(config.get("layer_size", 128))
    config["buffer_size"] = int(config.get("buffer_size", 2000))
    config["learning_rate"] = float(config.get("learning_rate", 1e-3))
    config["tau"] = float(config.get("tau", 1e-2))
    config["gamma"] = float(config.get("gamma", 1.0))
    config["n_step"] = int(config.get("n_step", 1))
    config["num_quantiles"] = int(config.get("num_quantiles", 32))
    config["embedding_num_walks"] = int(config.get("embedding_num_walks", 200))
    config["embedding_walk_length"] = int(config.get("embedding_walk_length", 100))
    config["epsilon_episodes"] = int(config.get("epsilon_episodes", max(config["train_episodes"], 1)))
    config["min_epsilon"] = float(config.get("min_epsilon", 0.05))
    if config["rsp_parameter"] <= 0:
        raise ValueError(f"rsp_parameter must be > 0, got {config['rsp_parameter']}")
    if config["embedding_dim"] <= 0:
        raise ValueError(f"embedding_dim must be > 0, got {config['embedding_dim']}")
    if config["train_episodes"] <= 0:
        raise ValueError(f"train_episodes must be > 0, got {config['train_episodes']}")
    if config["batch_size"] <= 0:
        raise ValueError(f"batch_size must be > 0, got {config['batch_size']}")
    if config["layer_size"] <= 0:
        raise ValueError(f"layer_size must be > 0, got {config['layer_size']}")
    if config["buffer_size"] <= 0:
        raise ValueError(f"buffer_size must be > 0, got {config['buffer_size']}")
    if config["learning_rate"] <= 0:
        raise ValueError(f"learning_rate must be > 0, got {config['learning_rate']}")
    if config["tau"] <= 0:
        raise ValueError(f"tau must be > 0, got {config['tau']}")
    if config["gamma"] <= 0:
        raise ValueError(f"gamma must be > 0, got {config['gamma']}")
    if config["n_step"] <= 0:
        raise ValueError(f"n_step must be > 0, got {config['n_step']}")
    if config["num_quantiles"] <= 1:
        raise ValueError(f"num_quantiles must be > 1, got {config['num_quantiles']}")
    if config["embedding_num_walks"] <= 0:
        raise ValueError(f"embedding_num_walks must be > 0, got {config['embedding_num_walks']}")
    if config["embedding_walk_length"] <= 1:
        raise ValueError(f"embedding_walk_length must be > 1, got {config['embedding_walk_length']}")
    if config["epsilon_episodes"] <= 0:
        raise ValueError(f"epsilon_episodes must be > 0, got {config['epsilon_episodes']}")
    if config["min_epsilon"] < 0 or config["min_epsilon"] > 1:
        raise ValueError(f"min_epsilon must be in [0, 1], got {config['min_epsilon']}")

    config["benchmark"] = _normalize_benchmark(config)
    config["output"] = _normalize_output(config, config_path=config_path)
    config["od_path"] = _resolve_repo_path(str(config.get("od_path") or SHARED_ODLIST_PATH.as_posix())).as_posix()
    od_pairs = _resolve_od_pairs(config)
    config["od_pairs"] = od_pairs
    if mode == "single":
        config["origin"] = int(config.get("origin", od_pairs[0][0]))
        config["destination"] = int(config.get("destination", od_pairs[0][1]))
    else:
        config["origin"] = None
        config["destination"] = None
    config["episodes"] = int(config.get("episodes", 32))
    if config["episodes"] <= 0:
        raise ValueError(f"episodes must be > 0, got {config['episodes']}")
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
    output = dict(matrix_config.get("output") or {})
    output.setdefault("result_path", f"GE_DDRL_R/artifacts/official/{matrix_path.stem}.json")
    output.setdefault("log_dir", "GE_DDRL_R/artifacts/logs")
    return {
        "mode": "matrix",
        "matrix_name": str(matrix_config.get("matrix_name", matrix_path.stem)),
        "run_paths": [str(_resolve_config_path(run_ref)) for run_ref in runs],
        "config_path": matrix_path.as_posix(),
        "output": output,
        "benchmark": _normalize_benchmark(matrix_config) if matrix_config.get("benchmark") is not None else None,
    }
