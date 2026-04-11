from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ddp_r.app.config import (
    BenchmarkConfig,
    DdpConfig,
    OutputConfig,
    RunConfig,
    _deep_update,
    _load_optional_reference_mapping,
    _load_yaml_mapping,
    load_ddp_config,
    load_output_config,
)
from ddp_r.app.result_schema import ALGORITHM_NAME, SCHEMA_VERSION
from ddp_r.app.runlog import create_run_logger, planned_checkpoint_path
from ddp_r.app.runner import run_batch


@dataclass
class MatrixScenario:
    name: str
    network_path: Path
    od_path: Path
    dataset_mode: str | None = None
    od_mode: str | None = None
    train_ods_ref: str | None = None
    eval_ods_ref: str | None = None
    od_pairs: tuple[tuple[int, int], ...] | None = None
    benchmark: BenchmarkConfig | None = None


@dataclass
class MatrixConfig:
    matrix_name: str
    output_root: Path
    zetas: list[float]
    budget_alpha: float
    max_times: int
    seed: int
    od_limit: int
    seed_stride: int
    scenarios: list[MatrixScenario]
    output: OutputConfig
    ddp: DdpConfig
    config_path: Path | None = None


def load_matrix_config(config_path: str | Path) -> MatrixConfig:
    config_file = Path(config_path).resolve()
    raw_config = _load_yaml_mapping(config_file, "matrix config")
    merged_config = _compose_matrix_config(raw_config=raw_config, config_dir=config_file.parent)

    _validate_matrix_config(merged_config)
    config_dir = config_file.parent
    output_root = _resolve_path(config_dir, merged_config["output_root"])
    scenarios = _load_matrix_scenarios(config_dir=config_dir, raw_scenarios=merged_config["scenarios"])
    return MatrixConfig(
        matrix_name=str(merged_config["matrix_name"]),
        output_root=output_root,
        zetas=[float(value) for value in merged_config["zetas"]],
        budget_alpha=float(merged_config.get("budget_alpha", 1.05)),
        max_times=int(merged_config["max_times"]),
        seed=int(merged_config["seed"]),
        od_limit=int(merged_config["od_limit"]),
        seed_stride=int(merged_config.get("seed_stride", 1)),
        scenarios=scenarios,
        output=load_output_config(
            config_dir=config_dir,
            output_root=output_root,
            raw_output=merged_config.get("output"),
        ),
        ddp=load_ddp_config(merged_config.get("ddp")),
        config_path=config_file,
    )


def run_experiment_matrix(config: str | Path | MatrixConfig) -> dict[str, object]:
    matrix_config = config if isinstance(config, MatrixConfig) else load_matrix_config(config)
    matrix_config.output_root.mkdir(parents=True, exist_ok=True)
    with create_run_logger(
        mode="matrix",
        run_name=matrix_config.matrix_name,
        output=matrix_config.output,
        name_token=matrix_config.matrix_name,
    ) as logger:
        logger.log(
            "run_start",
            algorithm=ALGORITHM_NAME,
            mode="matrix",
            matrix_name=matrix_config.matrix_name,
            config_path=matrix_config.config_path,
            output_path=matrix_config.output_root,
            scenario_count=len(matrix_config.scenarios),
            zeta_count=len(matrix_config.zetas),
            output_root=matrix_config.output_root,
        )
        scenario_results = []
        for scenario in matrix_config.scenarios:
            for zeta in matrix_config.zetas:
                run_label = f"{scenario.name}__zeta_{_format_zeta(zeta)}"
                scenario_output_json = matrix_config.output_root / f"{run_label}.json"
                scenario_output_csv = matrix_config.output_root / f"{run_label}.csv"
                logger.log("matrix_case_start", scenario=scenario.name, zeta=zeta, run_name=run_label)
                batch_config = RunConfig(
                    run_name=run_label,
                    network_path=scenario.network_path,
                    od_path=scenario.od_path,
                    output_path=scenario_output_json,
                    output_csv_path=scenario_output_csv,
                    zeta=zeta,
                    budget_alpha=matrix_config.budget_alpha,
                    max_times=matrix_config.max_times,
                    seed=matrix_config.seed,
                    od_limit=matrix_config.od_limit,
                    seed_stride=matrix_config.seed_stride,
                    output=matrix_config.output,
                    ddp=matrix_config.ddp,
                    scenario_name=scenario.name,
                    dataset_mode=scenario.dataset_mode,
                    od_mode=scenario.od_mode,
                    train_ods_ref=scenario.train_ods_ref,
                    eval_ods_ref=scenario.eval_ods_ref,
                    od_pairs=scenario.od_pairs,
                    benchmark=scenario.benchmark,
                )
                batch_result = run_batch(batch_config)
                row = {
                    "schema_version": SCHEMA_VERSION,
                    "algorithm": ALGORITHM_NAME,
                    "scenario": scenario.name,
                    "network": str(scenario.network_path),
                    "od_path": str(scenario.od_path),
                    "zeta": zeta,
                    "batch_json": str(scenario_output_json),
                    "batch_csv": str(scenario_output_csv),
                    **batch_result["summary"],
                }
                scenario_results.append(row)
                logger.log(
                    "matrix_case_done",
                    scenario=scenario.name,
                    zeta=zeta,
                    mean_competitive_ratio=float(row["mean_competitive_ratio"]),
                    converged_count=int(row["converged_count"]),
                )

        output_payload = {
            "schema_version": SCHEMA_VERSION,
            "algorithm": ALGORITHM_NAME,
            "mode": "matrix",
            "matrix_name": matrix_config.matrix_name,
            "config_path": None if matrix_config.config_path is None else str(matrix_config.config_path),
            "output_root": str(matrix_config.output_root),
            "log_path": str(logger.log_path),
            "planned_checkpoint_path": str(planned_checkpoint_path(mode="matrix", output=matrix_config.output, name_token=matrix_config.matrix_name)),
            "scenario_count": len(matrix_config.scenarios),
            "zeta_count": len(matrix_config.zetas),
            "rows": scenario_results,
        }
        _write_json(matrix_config.output_root / f"{matrix_config.matrix_name}_summary.json", output_payload)
        _write_csv(matrix_config.output_root / f"{matrix_config.matrix_name}_summary.csv", scenario_results)
        _write_markdown(matrix_config.output_root / f"{matrix_config.matrix_name}_summary.md", matrix_config.matrix_name, scenario_results)
        logger.log(
            "result_written",
            output_path=matrix_config.output_root / f"{matrix_config.matrix_name}_summary.json",
            log_path=logger.log_path,
        )
        logger.log(
            "run_done",
            algorithm=ALGORITHM_NAME,
            mode="matrix",
            output_path=matrix_config.output_root,
            rows=len(scenario_results),
            log_path=logger.log_path,
        )
        return output_payload


def _validate_matrix_config(raw_config: dict[str, Any]) -> None:
    required_keys = ["matrix_name", "output_root", "zetas", "max_times", "seed", "od_limit", "scenarios"]
    missing_keys = [key for key in required_keys if key not in raw_config]
    if missing_keys:
        raise KeyError(f"missing required matrix config keys: {missing_keys}")
    if not raw_config["scenarios"]:
        raise ValueError("matrix config must include at least one scenario")
    if not raw_config["zetas"]:
        raise ValueError("matrix config must include at least one zeta")
    if int(raw_config["max_times"]) <= 0:
        raise ValueError("max_times must be positive")
    if int(raw_config["od_limit"]) <= 0:
        raise ValueError("od_limit must be positive")
    if int(raw_config.get("seed_stride", 1)) <= 0:
        raise ValueError("seed_stride must be positive")
    raw_output = raw_config.get("output")
    if raw_output is not None and not isinstance(raw_output, dict):
        raise TypeError("output must be a mapping when provided")
    raw_ddp = raw_config.get("ddp")
    if raw_ddp is not None and not isinstance(raw_ddp, dict):
        raise TypeError("ddp must be a mapping when provided")


def _compose_matrix_config(*, raw_config: dict[str, Any], config_dir: Path) -> dict[str, Any]:
    preset_layer = _load_optional_reference_mapping(
        config_dir=config_dir,
        raw_reference=raw_config.get("preset"),
        label="preset",
    )
    local_layer = {
        key: value
        for key, value in raw_config.items()
        if key != "preset"
    }
    # Matrix config only layers preset + local runtime controls.
    merged_config: dict[str, Any] = {}
    _deep_update(merged_config, preset_layer)
    _deep_update(merged_config, local_layer)
    return merged_config


def _load_matrix_scenarios(*, config_dir: Path, raw_scenarios: list[Any]) -> list[MatrixScenario]:
    scenarios: list[MatrixScenario] = []
    for item in raw_scenarios:
        scenario_mapping = _resolve_matrix_scenario_mapping(config_dir=config_dir, raw_scenario=item)
        scenarios.append(
            MatrixScenario(
                name=str(scenario_mapping["name"]),
                network_path=_resolve_path(config_dir, scenario_mapping["network_path"]),
                od_path=_resolve_path(config_dir, scenario_mapping["od_path"]),
                dataset_mode=None if scenario_mapping.get("dataset_mode") is None else str(scenario_mapping["dataset_mode"]),
                od_mode=None if scenario_mapping.get("od_mode") is None else str(scenario_mapping["od_mode"]),
                train_ods_ref=None if scenario_mapping.get("train_ods_ref") is None else str(scenario_mapping["train_ods_ref"]),
                eval_ods_ref=None if scenario_mapping.get("eval_ods_ref") is None else str(scenario_mapping["eval_ods_ref"]),
                od_pairs=_load_matrix_od_pairs(scenario_mapping.get("od_pairs")),
                benchmark=_load_matrix_benchmark(scenario_mapping.get("benchmark")),
            )
        )
    return scenarios


def _resolve_matrix_scenario_mapping(*, config_dir: Path, raw_scenario: Any) -> dict[str, Any]:
    if isinstance(raw_scenario, (str, Path)):
        scenario_mapping = _load_yaml_mapping(_resolve_path(config_dir, raw_scenario), "scenario")
    elif isinstance(raw_scenario, dict):
        if "path" in raw_scenario:
            scenario_mapping = _load_yaml_mapping(_resolve_path(config_dir, raw_scenario["path"]), "scenario")
            inline_override = {
                key: value
                for key, value in raw_scenario.items()
                if key != "path"
            }
            _deep_update(scenario_mapping, inline_override)
        else:
            scenario_mapping = dict(raw_scenario)
    else:
        raise TypeError("scenario must be a path or mapping")

    required_keys = ["network_path", "od_path"]
    missing_keys = [key for key in required_keys if key not in scenario_mapping]
    if missing_keys:
        raise KeyError(f"matrix scenario missing required keys: {missing_keys}")
    if "name" not in scenario_mapping:
        scenario_mapping["name"] = Path(str(scenario_mapping["network_path"])).stem
    return scenario_mapping


def _load_matrix_od_pairs(raw_od_pairs: Any) -> tuple[tuple[int, int], ...] | None:
    if raw_od_pairs is None:
        return None
    if not isinstance(raw_od_pairs, list) or not raw_od_pairs:
        raise ValueError("matrix scenario od_pairs must be a non-empty list")
    return tuple((int(raw_pair[0]), int(raw_pair[1])) for raw_pair in raw_od_pairs)


def _load_matrix_benchmark(raw_benchmark: Any) -> BenchmarkConfig | None:
    if raw_benchmark is None:
        return None
    if not isinstance(raw_benchmark, dict):
        raise TypeError("matrix scenario benchmark must be a mapping")
    if raw_benchmark.get("name") is None:
        return None
    return BenchmarkConfig(
        name=str(raw_benchmark["name"]),
        family=None if raw_benchmark.get("family") is None else str(raw_benchmark["family"]),
        metric_name=str(raw_benchmark.get("metric_name", "empirical_mean_std_objective")),
    )


def _resolve_path(config_dir: Path, raw_path: str | Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (config_dir / path).resolve()


def _format_zeta(zeta: float) -> str:
    return str(zeta).replace(".", "p")


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError("cannot write matrix CSV without rows")
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _write_markdown(path: Path, matrix_name: str, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header = [
        f"# {matrix_name} Summary",
        "",
        "| scenario | zeta | mean objective | mean CR | converged | reached |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    body = [
        (
            f"| {row['scenario']} | {row['zeta']:.1f} | "
            f"{row['mean_empirical_mean_std_objective']:.6f} | {row['mean_competitive_ratio']:.6f} | "
            f"{row['converged_count']} | {row['fully_reached_pairs']} |"
        )
        for row in rows
    ]
    path.write_text("\n".join(header + body) + "\n", encoding="utf-8")
