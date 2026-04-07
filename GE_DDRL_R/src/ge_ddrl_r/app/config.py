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
    config["rsp_parameter"] = float(config.get("rsp_parameter", 1.0))
    config["policy_backend"] = str(config.get("policy_backend", "training_core"))
    config["embedding_backend"] = str(config.get("embedding_backend", "upstream_path2vec"))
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
    config["fqf_scorer_backend"] = str(config.get("fqf_scorer_backend", "numpy_shell"))
    raw_checkpoint_mode = config.get("fqf_scorer_checkpoint_mode", "off")
    if raw_checkpoint_mode is False:
        # YAML implicit bool parsing can turn unquoted "off" into False.
        raw_checkpoint_mode = "off"
    elif raw_checkpoint_mode is True:
        raise ValueError(
            "fqf_scorer_checkpoint_mode cannot be boolean true; "
            "use one of: off/load/save/load_or_save"
        )
    config["fqf_scorer_checkpoint_mode"] = str(raw_checkpoint_mode)
    config["fqf_scorer_checkpoint_path"] = (
        None
        if config.get("fqf_scorer_checkpoint_path") in {None, ""}
        else str(config.get("fqf_scorer_checkpoint_path"))
    )
    config["fqf_num_quantiles"] = int(config.get("fqf_num_quantiles", 32))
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
    if config["fqf_num_quantiles"] <= 1:
        raise ValueError(f"fqf_num_quantiles must be > 1, got {config['fqf_num_quantiles']}")
    if config["fqf_scorer_backend"] not in {"numpy_shell", "torch_shell"}:
        raise ValueError(f"unsupported fqf_scorer_backend: {config['fqf_scorer_backend']}")
    if config["fqf_scorer_checkpoint_mode"] not in {"off", "load", "save", "load_or_save"}:
        raise ValueError(f"unsupported fqf_scorer_checkpoint_mode: {config['fqf_scorer_checkpoint_mode']}")

    for key in ["origin", "destination", "episodes"]:
        if key in config and config[key] is not None:
            config[key] = int(config[key])

    output = dict(config.get("output", {}))
    output.setdefault("result_path", f"GE_DDRL_R/artifacts/official/{config['run_name']}.json")
    output.setdefault("log_dir", "GE_DDRL_R/artifacts/logs")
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
