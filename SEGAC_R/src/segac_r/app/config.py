from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent
CONFIG_ROOT = PROJECT_ROOT / "configs"
DEFAULT_ODLIST_PATH = REPO_ROOT / "data" / "datasets" / "siouxfalls" / "odlists.yaml"


def _read_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        payload = yaml.safe_load(file)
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


def _resolve_layer_path(layer: str, ref: str) -> Path:
    candidate = Path(ref)
    if candidate.is_absolute():
        return candidate
    if str(ref).startswith(f"{PROJECT_ROOT.name}/"):
        return (REPO_ROOT / ref).resolve()
    return (CONFIG_ROOT / layer / ref).resolve()


def _resolve_optional_path(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    candidate = Path(value)
    if candidate.is_absolute():
        return candidate.as_posix()
    if str(value).startswith(f"{PROJECT_ROOT.name}/"):
        return (REPO_ROOT / value).resolve().as_posix()
    return (PROJECT_ROOT / value).resolve().as_posix()


def _resolve_config_path(config_path: Union[str, Path]) -> Path:
    candidate = Path(config_path)
    if candidate.is_absolute():
        return candidate
    project_relative = PROJECT_ROOT / candidate
    repo_relative = REPO_ROOT / candidate
    if project_relative.exists():
        return project_relative.resolve()
    return repo_relative.resolve()


def _resolve_repo_path(value: str) -> Path:
    candidate = Path(value)
    if candidate.is_absolute():
        return candidate.resolve()
    if str(value).startswith(f"{PROJECT_ROOT.name}/"):
        return (REPO_ROOT / value).resolve()
    return (REPO_ROOT / candidate).resolve()


def _read_odlists(path: Path) -> dict:
    payload = _read_yaml(path)
    od_lists = payload.get("od_lists")
    if not isinstance(od_lists, dict):
        raise ValueError(f"shared odlists missing `od_lists`: {path}")
    return od_lists


def load_run_config(config_path: Union[str, Path]) -> dict:
    config_path = _resolve_config_path(config_path)

    run_config = _read_yaml(config_path)
    scenario_ref = run_config.get("scenario")
    preset_ref = run_config.get("preset")
    if not scenario_ref:
        raise ValueError("run config missing required field: scenario")
    if not preset_ref:
        raise ValueError("run config missing required field: preset")

    scenario_path = _resolve_layer_path("scenarios", str(scenario_ref))
    preset_path = _resolve_layer_path("presets", str(preset_ref))
    scenario_config = _read_yaml(scenario_path)
    preset_config = _read_yaml(preset_path)

    merged = _deep_merge(scenario_config, preset_config)
    merged = _deep_merge(merged, run_config)
    merged = _materialize_od_contract(merged)
    merged["config_path"] = config_path.as_posix()
    merged["scenario_path"] = scenario_path.as_posix()
    merged["preset_path"] = preset_path.as_posix()
    merged["execution_mode"] = str(merged.get("execution_mode", "single"))

    if "run_name" not in merged:
        raise ValueError("merged config missing required field: run_name")
    if "dataset" not in merged or not isinstance(merged["dataset"], dict):
        raise ValueError("merged config missing required field: dataset")
    if "mode" not in merged:
        raise ValueError("merged config missing required field: mode")

    output = dict(merged.get("output", {}))
    output.setdefault("result_path", f"artifacts/official/{merged['run_name']}.json")
    output.setdefault("log_dir", "artifacts/official/logs")
    output.setdefault("ckpt_dir", "artifacts/official/checkpoints")
    output.setdefault("log_name_pattern", "{run_name}_{mode}_{ts}.log")
    output.setdefault("ckpt_name_pattern", "{run_name}_{mode}.pt")
    output["result_path"] = _resolve_optional_path(output.get("result_path"))
    output["log_dir"] = _resolve_optional_path(output.get("log_dir"))
    output["ckpt_dir"] = _resolve_optional_path(output.get("ckpt_dir"))
    merged["output"] = output
    return merged


def load_matrix_config(config_path: Union[str, Path]) -> dict:
    resolved_path = _resolve_config_path(config_path)
    matrix_config = _read_yaml(resolved_path)
    run_refs = matrix_config.get("runs")
    if not isinstance(run_refs, list) or not run_refs:
        raise ValueError("matrix config must provide a non-empty runs list")

    matrix_name = str(matrix_config.get("matrix_name") or resolved_path.stem)
    output = dict(matrix_config.get("output", {}))
    output.setdefault("result_path", f"artifacts/official/{matrix_name}.json")
    output.setdefault("csv_path", f"artifacts/official/{matrix_name}.csv")
    output.setdefault("log_dir", "artifacts/official/logs")
    output.setdefault("log_name_pattern", "{run_name}_{mode}_{ts}.log")
    output["result_path"] = _resolve_optional_path(output.get("result_path"))
    output["csv_path"] = _resolve_optional_path(output.get("csv_path"))
    output["log_dir"] = _resolve_optional_path(output.get("log_dir"))

    return {
        "execution_mode": "matrix",
        "matrix_name": matrix_name,
        "config_path": resolved_path.as_posix(),
        "run_paths": [_resolve_config_path(run_ref).as_posix() for run_ref in run_refs],
        "output": output,
    }


def _materialize_od_contract(config: dict) -> dict:
    train_ods_ref = config.get("train_ods_ref")
    eval_ods_ref = config.get("eval_ods_ref")
    supplementary_unseen_eval_ods_ref = config.get("supplementary_unseen_eval_ods_ref")
    od_mode = str(config.get("od_mode", "")).strip().lower()
    if not isinstance(train_ods_ref, str) or not train_ods_ref:
        raise ValueError("formal run config missing required field: train_ods_ref")
    if not isinstance(eval_ods_ref, str) or not eval_ods_ref:
        raise ValueError("formal run config missing required field: eval_ods_ref")
    if od_mode not in {"single", "multi"}:
        raise ValueError("formal run config missing required field: od_mode=single|multi")

    odlists_path = _resolve_repo_path(str(config.get("od_path") or DEFAULT_ODLIST_PATH.as_posix()))
    od_lists = _read_odlists(odlists_path)
    if train_ods_ref not in od_lists:
        raise KeyError(f"unknown train_ods_ref '{train_ods_ref}' in {odlists_path}")
    if eval_ods_ref not in od_lists:
        raise KeyError(f"unknown eval_ods_ref '{eval_ods_ref}' in {odlists_path}")

    train_ods = _normalize_od_pairs(train_ods_ref, od_lists[train_ods_ref])
    eval_ods = _normalize_od_pairs(eval_ods_ref, od_lists[eval_ods_ref])
    supplementary_unseen_eval_ods: list[list[int]] = []
    if supplementary_unseen_eval_ods_ref is not None:
        if not isinstance(supplementary_unseen_eval_ods_ref, str) or not supplementary_unseen_eval_ods_ref:
            raise ValueError("supplementary_unseen_eval_ods_ref must be a non-empty string when provided")
        if supplementary_unseen_eval_ods_ref not in od_lists:
            raise KeyError(f"unknown supplementary_unseen_eval_ods_ref '{supplementary_unseen_eval_ods_ref}' in {odlists_path}")
        supplementary_unseen_eval_ods = _normalize_od_pairs(
            supplementary_unseen_eval_ods_ref,
            od_lists[supplementary_unseen_eval_ods_ref],
        )
    if od_mode == "single":
        train_ods = train_ods[:1]
        eval_ods = eval_ods[:1]
        supplementary_unseen_eval_ods = supplementary_unseen_eval_ods[:1]

    merged = dict(config)
    dataset = dict(merged.get("dataset", {}))
    dataset["origin"] = int(train_ods[0][0])
    dataset["destination"] = int(train_ods[0][1])
    merged["dataset"] = dataset
    merged["od_mode"] = od_mode
    merged["train_ods_ref"] = train_ods_ref
    merged["eval_ods_ref"] = eval_ods_ref
    merged["supplementary_unseen_eval_ods_ref"] = supplementary_unseen_eval_ods_ref
    merged["od_path"] = odlists_path.as_posix()
    merged["ods"] = {
        "train": train_ods,
        "eval": eval_ods,
        "supplementary_unseen_eval": supplementary_unseen_eval_ods,
    }
    return merged


def _normalize_od_pairs(name: str, payload: object) -> list[list[int]]:
    if not isinstance(payload, list) or not payload:
        raise ValueError(f"shared od list `{name}` must be a non-empty list")
    normalized: list[list[int]] = []
    for item in payload:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError(f"invalid od pair in shared list `{name}`: {item!r}")
        normalized.append([int(item[0]), int(item[1])])
    return normalized
