from pathlib import Path
from typing import Mapping, Optional, Union

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent
CONFIG_ROOT = PROJECT_ROOT / "configs"
SHARED_SIOUX_ODLISTS_PATH = REPO_ROOT / "data" / "datasets" / "siouxfalls" / "odlists.yaml"


def _read_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fp:
        payload = yaml.safe_load(fp)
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
    return CONFIG_ROOT / layer / ref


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
    config_path = Path(config_path)
    if not config_path.is_absolute():
        project_relative = PROJECT_ROOT / config_path
        repo_relative = REPO_ROOT / config_path
        if project_relative.exists():
            config_path = project_relative.resolve()
        else:
            config_path = repo_relative.resolve()
    return config_path


def _normalize_od_pairs(raw_pairs: object, *, config_path: Path) -> list[list[int]]:
    if raw_pairs is None:
        return []
    if not isinstance(raw_pairs, list):
        raise ValueError(f"od_pairs must be a list: {config_path}")
    normalized_pairs: list[list[int]] = []
    for pair in raw_pairs:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError(f"each od_pairs entry must contain exactly two integers: {config_path}")
        normalized_pairs.append([int(pair[0]), int(pair[1])])
    return normalized_pairs


def _resolve_repo_path(value: str) -> Path:
    candidate = Path(value)
    if candidate.is_absolute():
        return candidate.resolve()
    if str(value).startswith(f"{PROJECT_ROOT.name}/"):
        return (REPO_ROOT / value).resolve()
    return (REPO_ROOT / candidate).resolve()


def _materialize_shared_od_contract(merged: dict) -> dict:
    train_ods_ref = merged.get("train_ods_ref")
    eval_ods_ref = merged.get("eval_ods_ref")
    od_mode = merged.get("od_mode")
    if train_ods_ref is None and eval_ods_ref is None and od_mode is None:
        return dict(merged)
    if not isinstance(train_ods_ref, str) or not train_ods_ref:
        raise ValueError("shared SiouxFalls config requires non-empty train_ods_ref")
    if not isinstance(eval_ods_ref, str) or not eval_ods_ref:
        raise ValueError("shared SiouxFalls config requires non-empty eval_ods_ref")
    normalized_od_mode = str(od_mode or "").strip().lower()
    if normalized_od_mode not in {"single", "multi"}:
        raise ValueError("shared SiouxFalls config requires od_mode=single|multi")

    odlists_path = _resolve_repo_path(str(merged.get("od_path") or SHARED_SIOUX_ODLISTS_PATH.as_posix()))
    odlists_payload = _read_yaml(odlists_path)
    od_lists = odlists_payload.get("od_lists")
    if not isinstance(od_lists, dict):
        raise ValueError(f"shared odlists missing `od_lists`: {odlists_path}")
    if train_ods_ref not in od_lists:
        raise KeyError(f"unknown train_ods_ref '{train_ods_ref}' in {odlists_path}")
    if eval_ods_ref not in od_lists:
        raise KeyError(f"unknown eval_ods_ref '{eval_ods_ref}' in {odlists_path}")

    train_ods = _normalize_od_pairs(od_lists[train_ods_ref], config_path=SHARED_SIOUX_ODLISTS_PATH)
    eval_ods = _normalize_od_pairs(od_lists[eval_ods_ref], config_path=SHARED_SIOUX_ODLISTS_PATH)
    if normalized_od_mode == "single":
        train_ods = train_ods[:1]
        eval_ods = eval_ods[:1]

    updated = dict(merged)
    updated["od_mode"] = normalized_od_mode
    updated["train_ods_ref"] = train_ods_ref
    updated["eval_ods_ref"] = eval_ods_ref
    updated["od_path"] = odlists_path.as_posix()
    updated["train_ods"] = train_ods
    updated["eval_ods"] = eval_ods
    if ("origin" not in updated or "destination" not in updated) and train_ods:
        updated["origin"] = int(train_ods[0][0])
        updated["destination"] = int(train_ods[0][1])
    if "od_pairs" not in updated and str(updated.get("mode", "single")) == "batch":
        updated["od_pairs"] = [list(pair) for pair in _merge_od_pairs(train_ods, eval_ods)]
    return updated


def _merge_od_pairs(train_ods: list[list[int]], eval_ods: list[list[int]]) -> list[list[int]]:
    merged_pairs: list[list[int]] = []
    seen_pairs: set[tuple[int, int]] = set()
    for raw_pair in list(train_ods) + list(eval_ods):
        normalized_pair = (int(raw_pair[0]), int(raw_pair[1]))
        if normalized_pair in seen_pairs:
            continue
        seen_pairs.add(normalized_pair)
        merged_pairs.append([normalized_pair[0], normalized_pair[1]])
    return merged_pairs


def _resolve_output_mapping(output: dict, *, run_name: str, mode: str) -> dict:
    resolved_output = dict(output)
    resolved_output.setdefault("result_path", f"artifacts/official/{run_name}.json")
    resolved_output.setdefault("log_dir", "artifacts/official/logs")
    resolved_output.setdefault("log_name_pattern", "{run_name}_{mode}_{ts}.log")
    resolved_output["result_path"] = _resolve_optional_path(resolved_output.get("result_path"))
    resolved_output["log_dir"] = _resolve_optional_path(resolved_output.get("log_dir"))
    resolved_output["csv_path"] = _resolve_optional_path(resolved_output.get("csv_path"))
    resolved_output["summary_path"] = _resolve_optional_path(resolved_output.get("summary_path"))
    resolved_output["output_root"] = _resolve_optional_path(resolved_output.get("output_root"))
    return resolved_output


def _validate_run_config(merged: dict, *, config_path: Path) -> dict:
    mode = str(merged.get("mode", "single"))
    run_name = str(merged.get("run_name", config_path.stem))
    merged["mode"] = mode
    merged["run_name"] = run_name

    for key in ["map_name", "kappa", "tf", "K", "seed"]:
        if key not in merged:
            raise ValueError(f"merged config missing required field: {key}")

    if mode == "single":
        for key in ["origin", "destination"]:
            if key not in merged:
                raise ValueError(f"merged config missing required field: {key}")
    elif mode == "batch":
        normalized_pairs = _normalize_od_pairs(merged.get("od_pairs"), config_path=config_path)
        if normalized_pairs:
            merged["od_pairs"] = normalized_pairs
        elif isinstance(merged.get("eval_ods"), list) and merged["eval_ods"]:
            merged["od_pairs"] = _normalize_od_pairs(merged.get("eval_ods"), config_path=config_path)
        elif "origin" in merged and "destination" in merged:
            merged["od_pairs"] = [[int(merged["origin"]), int(merged["destination"])]]
        else:
            raise ValueError("batch config must provide od_pairs or origin/destination")
        merged["seed_stride"] = int(merged.get("seed_stride", 1))
        if merged["seed_stride"] <= 0:
            raise ValueError("seed_stride must be positive")
    else:
        raise ValueError(f"unsupported run mode: {mode}")

    merged["origin"] = int(merged["origin"]) if "origin" in merged else None
    merged["destination"] = int(merged["destination"]) if "destination" in merged else None
    merged["kappa"] = float(merged["kappa"])
    merged["tf"] = float(merged["tf"])
    merged["K"] = int(merged["K"])
    merged["seed"] = int(merged["seed"])

    merged["output"] = _resolve_output_mapping(dict(merged.get("output", {})), run_name=run_name, mode=mode)
    return merged


def load_run_config(config_path: Union[str, Path]) -> dict:
    config_path = _resolve_config_path(config_path)

    run_config = _read_yaml(config_path)

    scenario_ref = run_config.get("scenario")
    preset_ref = run_config.get("preset")

    if not scenario_ref:
        raise ValueError("run config missing required field: scenario")
    if not preset_ref:
        raise ValueError("run config missing required field: preset")

    scenario_path = _resolve_layer_path("scenarios", scenario_ref)
    preset_path = _resolve_layer_path("presets", preset_ref)

    scenario_config = _read_yaml(scenario_path)
    preset_config = _read_yaml(preset_path)

    merged = _deep_merge(scenario_config, preset_config)
    merged = _deep_merge(merged, run_config)
    merged = _materialize_shared_od_contract(merged)

    merged["config_path"] = config_path.as_posix()
    merged["scenario_path"] = scenario_path.resolve().as_posix()
    merged["preset_path"] = preset_path.resolve().as_posix()
    return _validate_run_config(merged, config_path=config_path)


def merge_run_config_with_overrides(config: Mapping[str, object], overrides: Mapping[str, object]) -> dict:
    merged = _deep_merge(dict(config), dict(overrides))
    merged = _materialize_shared_od_contract(merged)
    config_path = Path(str(merged.get("config_path", PROJECT_ROOT / "configs" / "runs" / "in_memory.yaml")))
    return _validate_run_config(merged, config_path=config_path)


def load_matrix_config(config_path: Union[str, Path]) -> dict:
    resolved_path = _resolve_config_path(config_path)
    matrix_config = _read_yaml(resolved_path)
    run_refs = matrix_config.get("runs")
    if not isinstance(run_refs, list) or not run_refs:
        raise ValueError("matrix config must provide a non-empty runs list")
    matrix_name = str(matrix_config.get("matrix_name") or resolved_path.stem)
    output = _resolve_output_mapping(
        dict(matrix_config.get("output", {})),
        run_name=matrix_name,
        mode="matrix",
    )
    run_paths = [_resolve_config_path(Path(str(run_ref))) for run_ref in run_refs]
    return {
        "mode": "matrix",
        "matrix_name": matrix_name,
        "config_path": resolved_path.as_posix(),
        "run_paths": [run_path.as_posix() for run_path in run_paths],
        "output": output,
    }
