from __future__ import annotations

import csv
import inspect
import json
import math
from pathlib import Path
from time import perf_counter
from typing import Mapping, Union

import numpy as np

from fma_r.algo.fma import run_baseline_fma, run_public_surrogate_baseline, run_rfma_reproduction, supports_upstream_baseline
from fma_r.app.config import PROJECT_ROOT, load_matrix_config, load_run_config, merge_run_config_with_overrides
from fma_r.app.runlog import create_run_logger


def _benchmark_report_path(result_path: Path) -> Path:
    return result_path.parent / "benchmark_report.json"


def _optional_float(value: object) -> float | None:
    if value is None:
        return None
    return float(value)


def _standardize_timing(timing: Mapping[str, object]) -> dict[str, float | None]:
    reference_time_s = float(timing.get("reference_time_s", 0.0) or 0.0)
    reproduction_time_s = float(timing.get("reproduction_time_s", 0.0) or 0.0)
    decision_time_s = _optional_float(timing.get("decision_time_s"))
    if decision_time_s is None:
        decision_time_s = reproduction_time_s
    total_time_s = float(timing.get("total_time_s", reference_time_s + reproduction_time_s) or 0.0)
    offline_time_s = _optional_float(timing.get("offline_time_s"))
    if offline_time_s is None:
        offline_time_s = total_time_s
    return {
        "setup_time_s": _optional_float(timing.get("setup_time_s")),
        "reference_time_s": reference_time_s,
        "reproduction_time_s": reproduction_time_s,
        "policy_evaluation_time_s": _optional_float(timing.get("policy_evaluation_time_s")),
        "candidate_search_time_s": _optional_float(timing.get("candidate_search_time_s")),
        "train_time_s": _optional_float(timing.get("train_time_s")),
        "decision_time_s": decision_time_s,
        "offline_time_s": offline_time_s,
        "online_time_s": _optional_float(timing.get("online_time_s")),
        "total_time_s": total_time_s,
    }


def _build_benchmark_rows(result: Mapping[str, object], *, benchmark: Mapping[str, object] | None) -> list[dict[str, object]]:
    if not isinstance(benchmark, Mapping) or not benchmark.get("name"):
        return []
    timing = _standardize_timing(dict(result.get("timing") or {}))
    is_batch = str(result.get("mode")) == "batch"
    summary = dict(result.get("summary") or {})
    metric_value = result.get("metric_value")
    if metric_value is None and summary.get("mean_metric_value") is not None:
        metric_value = summary.get("mean_metric_value")
    empirical_sota_at_t = result.get("empirical_sota_at_T")
    if empirical_sota_at_t is None:
        reproduction = dict(result.get("reproduction") or {})
        reproduction_metrics = dict(reproduction.get("metrics") or {})
        empirical_sota_at_t = reproduction_metrics.get("prob_true")
    bound_gap = result.get("sota_bound_gap")
    if bound_gap is None and metric_value is not None and empirical_sota_at_t is not None:
        bound_gap = float(empirical_sota_at_t) - float(metric_value)
    return [
        {
            "schema_version": "benchmark_row.v1",
            "track": str(benchmark["name"]),
            "benchmark_name": str(benchmark["name"]),
            "benchmark_family": benchmark.get("family"),
            "environment_name": "uv-py312",
            "track_group": "benchmark",
            "paper_role": "project_report",
            "maturity_level": "project_side",
            "algorithm": str(result.get("algorithm", "FMA_COMPARE")),
            "project": "FMA_R",
            "variant": "RFMA",
            "run_name": result.get("run_name"),
            "scenario": result.get("scenario"),
            "origin": None if is_batch else result.get("origin"),
            "destination": None if is_batch else result.get("destination"),
            "seed": result.get("seed"),
            "requested_device": "cpu",
            "resolved_device": "cpu",
            "setup_time_s": timing.get("setup_time_s"),
            "offline_time_s": timing.get("offline_time_s"),
            "online_time_s": timing.get("online_time_s"),
            "train_time_s": timing.get("train_time_s"),
            "decision_time_s": timing.get("decision_time_s"),
            "total_time_s": timing.get("total_time_s"),
            "status": str(result.get("status", "completed")),
            "metric_name": str(benchmark.get("metric_name", "metric")),
            "metric_value": float(metric_value if metric_value is not None else 0.0),
            "task_family": "Bound/Approximation",
            "primary_metric_name": str(result.get("primary_metric_name", benchmark.get("metric_name", "metric"))),
            "primary_metric_value": float(metric_value if metric_value is not None else 0.0),
            "empirical_mean": _optional_float(result.get("empirical_mean")),
            "empirical_std": _optional_float(result.get("empirical_std")),
            "empirical_t_alpha": _optional_float(result.get("empirical_t_alpha")),
            "empirical_sota_at_T": _optional_float(empirical_sota_at_t),
            "empirical_mean_std_objective": _optional_float(result.get("empirical_mean_std_objective")),
            "prior_knowledge": "moments",
            "output_type": "a_priori_path",
            "supports_unseen_destination": False,
            "paper_supports_unseen_destination": False,
            "reproduction_supports_unseen_destination": False,
            "supports_dynamic_policy": False,
            "public_surface_note": result.get("public_surface_note"),
            "project_specific_metric_name": "sota_bound_gap",
            "project_specific_metric_value": _optional_float(bound_gap),
            "metric_std": summary.get("std_metric_value"),
            "record_count": result.get("record_count"),
            "od_pair_count": summary.get("od_pair_count", result.get("record_count")),
            "episodes_to_within_1pct": None,
            "best_metric": None,
            "episodes_ran": None,
            "budget_alpha": result.get("tf"),
            "config_path": result.get("config_path"),
            "dataset_mode": result.get("dataset_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
        }
    ]


def _attach_benchmark_report(
    result: dict[str, object],
    *,
    benchmark: Mapping[str, object] | None,
    result_path: Path,
    log_path: str,
) -> None:
    if not isinstance(benchmark, Mapping) or not benchmark.get("name"):
        return
    benchmark_rows = _build_benchmark_rows(result, benchmark=benchmark)
    report_path = _benchmark_report_path(result_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(
            {
                "schema_version": "project_benchmark.v1",
                "report_kind": str(result.get("mode", "single")),
                "is_aggregate": bool(result.get("mode") in {"batch", "matrix"}),
                "project": "FMA_R",
                "benchmark_name": benchmark.get("name"),
                "benchmark_family": benchmark.get("family"),
                "metric_name": benchmark.get("metric_name", "metric"),
                "run_name": result.get("run_name"),
                "scenario": result.get("scenario"),
                "result_path": result_path.as_posix(),
                "log_path": log_path,
                "task_family": "Bound/Approximation",
                "primary_metric_name": result.get("primary_metric_name", benchmark.get("metric_name", "metric")),
                "benchmark_rows": benchmark_rows,
                "native_metrics": {
                    "baseline": result.get("baseline"),
                    "reproduction": result.get("reproduction"),
                    "diff": result.get("diff"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    result["benchmark_name"] = benchmark.get("name")
    result["benchmark_family"] = benchmark.get("family")
    result["benchmark_metric_name"] = benchmark.get("metric_name", "metric")
    result["benchmark_rows"] = benchmark_rows
    result["benchmark_report_path"] = report_path.as_posix()


def execute_single_config(
    config: Mapping[str, object],
    *,
    baseline_module=None,
    rng=None,
) -> dict[str, object]:
    resolved_config = merge_run_config_with_overrides(config, {})
    if str(resolved_config["mode"]) != "single":
        raise ValueError("execute_single_config requires mode=single")
    output = dict(resolved_config["output"])
    result_path = Path(str(output["result_path"]))
    log_dir = Path(str(output["log_dir"]))
    log_dir.mkdir(parents=True, exist_ok=True)
    result_path.parent.mkdir(parents=True, exist_ok=True)

    with create_run_logger(
        mode="single",
        run_name=str(resolved_config["run_name"]),
        output=output,
        name_token=str(resolved_config["run_name"]),
        map_name=str(resolved_config["map_name"]),
    ) as logger:
        logger.log(
            "run_start",
            algorithm="FMA_COMPARE",
            mode="single",
            run_name=resolved_config["run_name"],
            scenario=resolved_config.get("scenario_name", resolved_config.get("map_name")),
            map_name=resolved_config["map_name"],
            origin=int(resolved_config["origin"]),
            destination=int(resolved_config["destination"]),
            kappa=float(resolved_config["kappa"]),
            tf=float(resolved_config["tf"]),
            K=int(resolved_config["K"]),
            seed=int(resolved_config["seed"]),
            config_path=resolved_config["config_path"],
            output_path=result_path,
        )
        result = _run_single_case(
            resolved_config,
            baseline_module=baseline_module,
            rng=rng,
            logger=logger,
        )
        result["timing"] = _standardize_timing(dict(result.get("timing") or {}))
        result["result_path"] = result_path.as_posix()
        result["log_path"] = logger.log_path.as_posix()
        _attach_benchmark_report(
            result,
            benchmark=resolved_config.get("benchmark") if isinstance(resolved_config.get("benchmark"), Mapping) else None,
            result_path=result_path,
            log_path=logger.log_path.as_posix(),
        )
        with result_path.open("w", encoding="utf-8") as result_fp:
            json.dump(result, result_fp, ensure_ascii=False, indent=2)
        logger.log("result_written", result_path=result_path, log_path=logger.log_path)
        logger.log(
            "run_done",
            result_path=result_path,
            log_path=logger.log_path,
            metric_name=result["metric_name"],
            metric_value=float(result["metric_value"]),
            total_time_s=float(result["timing"]["total_time_s"]),
        )
        return result


def run_single(
    config: Union[str, Path, Mapping[str, object]],
    baseline_module=None,
    rng=None,
) -> dict[str, object]:
    resolved_config = config if isinstance(config, Mapping) else load_run_config(config)
    return execute_single_config(resolved_config, baseline_module=baseline_module, rng=rng)


def run_batch(
    config: Union[str, Path, Mapping[str, object]],
    *,
    baseline_module=None,
    rng_factory=None,
) -> dict[str, object]:
    resolved_config = config if isinstance(config, Mapping) else load_run_config(config)
    resolved_config = merge_run_config_with_overrides(resolved_config, {})
    if str(resolved_config["mode"]) != "batch":
        raise ValueError("run_batch requires mode=batch")

    output = dict(resolved_config["output"])
    result_path = Path(str(output["result_path"]))
    csv_path = Path(str(output["csv_path"] or result_path.with_suffix(".csv")))
    log_dir = Path(str(output["log_dir"]))
    network_csv_path = _resolve_network_csv_path(resolved_config)
    result_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    od_pairs = list(resolved_config["od_pairs"])
    with create_run_logger(
        mode="batch",
        run_name=str(resolved_config["run_name"]),
        output=output,
        name_token=str(resolved_config["run_name"]),
        map_name=str(resolved_config["map_name"]),
    ) as logger:
        logger.log(
            "run_start",
            algorithm="FMA_COMPARE",
            mode="batch",
            run_name=resolved_config["run_name"],
            scenario=resolved_config.get("scenario_name", resolved_config.get("map_name")),
            map_name=resolved_config["map_name"],
            pair_count=len(od_pairs),
            kappa=float(resolved_config["kappa"]),
            tf=float(resolved_config["tf"]),
            K=int(resolved_config["K"]),
            seed=int(resolved_config["seed"]),
            seed_stride=int(resolved_config["seed_stride"]),
            config_path=resolved_config["config_path"],
            output_path=result_path,
        )
        records: list[dict[str, object]] = []
        for pair_index, pair in enumerate(od_pairs):
            origin = int(pair[0])
            destination = int(pair[1])
            effective_seed = int(resolved_config["seed"]) + pair_index * int(resolved_config["seed_stride"])
            logger.log(
                "pair_start",
                pair_index=pair_index,
                origin=origin,
                destination=destination,
                effective_seed=effective_seed,
            )
            pair_rng = rng_factory(pair_index, origin, destination, effective_seed) if rng_factory is not None else None
            pair_config = dict(resolved_config)
            pair_config["mode"] = "single"
            pair_config["origin"] = origin
            pair_config["destination"] = destination
            pair_config["seed"] = effective_seed
            pair_config["output"] = dict(resolved_config["output"])
            single_result = _run_single_case(
                pair_config,
                baseline_module=baseline_module,
                rng=pair_rng,
                logger=None,
            )
            record = {
                "schema_version": single_result["schema_version"],
                "algorithm": single_result["algorithm"],
                "run_name": str(resolved_config["run_name"]),
                "scenario": single_result["scenario"],
                "pair_index": pair_index,
                "origin": origin,
                "destination": destination,
                "seed": effective_seed,
                "map_name": single_result["map_name"],
                "od_mode": single_result.get("od_mode"),
                "train_ods_ref": single_result.get("train_ods_ref"),
                "eval_ods_ref": single_result.get("eval_ods_ref"),
                "kappa": single_result["kappa"],
                "tf": single_result["tf"],
                "K": single_result["K"],
                "metric_name": single_result["metric_name"],
                "metric_value": single_result["metric_value"],
                "baseline_metric_value": single_result["baseline"]["prob_true"],
                "reference_time_s": single_result["timing"]["reference_time_s"],
                "reproduction_time_s": single_result["timing"]["reproduction_time_s"],
                "policy_evaluation_time_s": single_result["timing"].get("policy_evaluation_time_s"),
                "candidate_search_time_s": single_result["timing"].get("candidate_search_time_s"),
                "setup_time_s": single_result["timing"]["setup_time_s"],
                "offline_time_s": single_result["timing"]["offline_time_s"],
                "online_time_s": single_result["timing"]["online_time_s"],
                "train_time_s": single_result["timing"]["train_time_s"],
                "decision_time_s": single_result["timing"]["decision_time_s"],
                "total_time_s": single_result["timing"]["total_time_s"],
                "status": single_result["status"],
                "dataset_mode": single_result["dataset_mode"],
                "variance_mode": single_result["variance_mode"],
                "evaluation_contract": single_result["evaluation_contract"],
                "time_contract": single_result["time_contract"],
                "prob_true_diff": single_result["diff"]["prob_true_diff"],
                "g_delay_bound_diff": single_result["diff"]["g_delay_bound_diff"],
                "on_time_lower_diff": single_result["diff"]["on_time_lower_diff"],
                "baseline_node_path": single_result["baseline"]["node_path"],
                "reproduction_node_path": single_result["reproduction"]["node_path"],
            }
            records.append(record)
            logger.log(
                "pair_done",
                pair_index=pair_index,
                origin=origin,
                destination=destination,
                effective_seed=effective_seed,
                metric_name=record["metric_name"],
                metric_value=float(record["metric_value"]),
                total_time_s=float(record["total_time_s"]),
            )

        summary = _build_batch_summary(records)
        result = {
            "schema_version": "fma_r.v1",
            "algorithm": "FMA_COMPARE",
            "mode": "batch",
            "run_name": resolved_config["run_name"],
            "scenario": resolved_config.get("scenario_name", resolved_config.get("map_name")),
            "map_name": resolved_config["map_name"],
            "kappa": float(resolved_config["kappa"]),
            "tf": float(resolved_config["tf"]),
            "K": int(resolved_config["K"]),
            "seed": int(resolved_config["seed"]),
            "seed_stride": int(resolved_config["seed_stride"]),
            "od_mode": resolved_config.get("od_mode"),
            "train_ods_ref": resolved_config.get("train_ods_ref"),
            "eval_ods_ref": resolved_config.get("eval_ods_ref"),
            "config_path": resolved_config["config_path"],
            "scenario_path": resolved_config["scenario_path"],
            "preset_path": resolved_config["preset_path"],
            **_comparison_contract_payload(resolved_config, network_csv_path=network_csv_path),
            "variance_mode": _infer_variance_mode(str(resolved_config["map_name"])),
            "record_count": len(records),
            "metric_name": summary["metric_name"],
            "metric_value": summary["mean_metric_value"],
            "metric_std": summary["std_metric_value"],
            "primary_metric_name": "sota_lower_bound",
            "primary_metric_value": summary["mean_metric_value"],
            "empirical_sota_at_T": _mean([float(record["baseline_metric_value"]) + float(record["prob_true_diff"]) for record in records]),
            "empirical_mean": None,
            "empirical_std": None,
            "empirical_t_alpha": None,
            "empirical_mean_std_objective": None,
            "sota_bound_gap": _mean(
                [float(record["baseline_metric_value"]) + float(record["prob_true_diff"]) - float(record["metric_value"]) for record in records]
            ),
            "public_surface_note": "Shared public row is a bound-focused approximation summary over the reproduced final path selected by policy iteration; it is not a dynamic-policy benchmark row.",
            "timing": {
                "setup_time_s": None,
                "reference_time_s": summary["total_reference_time_s"],
                "reproduction_time_s": summary["total_reproduction_time_s"],
                "policy_evaluation_time_s": summary["total_policy_evaluation_time_s"],
                "candidate_search_time_s": summary["total_candidate_search_time_s"],
                "train_time_s": None,
                "decision_time_s": summary["total_reproduction_time_s"],
                "offline_time_s": summary["total_time_s"],
                "online_time_s": None,
                "total_time_s": summary["total_time_s"],
            },
            "summary": summary,
            "records": records,
            "baseline": {
                "surface": "upstream_reference_policy_iteration",
                "mean_prob_true": _mean([float(record["baseline_metric_value"]) for record in records]),
                "sample_node_paths": [record["baseline_node_path"] for record in records[:2]],
            },
            "reproduction": {
                "surface": "rfma_reproduced_final_path_summary",
                "mean_prob_true": _mean(
                    [float(record["baseline_metric_value"]) + float(record["prob_true_diff"]) for record in records]
                ),
                "mean_on_time_lower": summary["mean_metric_value"],
                "sample_node_paths": [record["reproduction_node_path"] for record in records[:2]],
            },
            "diff": {
                "mean_prob_true_diff": summary["mean_prob_true_diff"],
                "mean_g_delay_bound_diff": summary["mean_g_delay_bound_diff"],
                "mean_on_time_lower_diff": summary["mean_on_time_lower_diff"],
            },
            "result_path": result_path.as_posix(),
            "csv_path": csv_path.as_posix(),
            "log_path": logger.log_path.as_posix(),
        }
        result["timing"] = _standardize_timing(dict(result.get("timing") or {}))
        _attach_benchmark_report(
            result,
            benchmark=resolved_config.get("benchmark") if isinstance(resolved_config.get("benchmark"), Mapping) else None,
            result_path=result_path,
            log_path=logger.log_path.as_posix(),
        )
        _write_json(result_path, result)
        _write_csv(csv_path, records)
        logger.log("result_written", result_path=result_path, csv_path=csv_path, log_path=logger.log_path)
        logger.log(
            "run_done",
            result_path=result_path,
            csv_path=csv_path,
            log_path=logger.log_path,
            record_count=len(records),
            metric_name=summary["metric_name"],
            mean_metric_value=float(summary["mean_metric_value"]),
            total_time_s=float(summary["total_time_s"]),
        )
        return result


def run_matrix(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    resolved_config = config if isinstance(config, Mapping) else load_matrix_config(config)
    output = dict(resolved_config["output"])
    result_path = Path(str(output["result_path"]))
    log_dir = Path(str(output["log_dir"]))
    result_path.parent.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    with create_run_logger(
        mode="matrix",
        run_name=str(resolved_config["matrix_name"]),
        output=output,
        name_token=str(resolved_config["matrix_name"]),
        map_name=str(resolved_config["matrix_name"]),
    ) as logger:
        logger.log(
            "run_start",
            algorithm="FMA_COMPARE",
            mode="matrix",
            run_name=resolved_config["matrix_name"],
            matrix_name=resolved_config["matrix_name"],
            batch_run_count=len(resolved_config["run_paths"]),
            config_path=resolved_config["config_path"],
            output_path=result_path,
        )
        rows: list[dict[str, object]] = []
        for run_index, run_path in enumerate(resolved_config["run_paths"]):
            batch_result = run_batch(run_path)
            summary = dict(batch_result["summary"])
            row = {
                "batch_index": run_index,
                "run_name": batch_result["run_name"],
                "scenario": batch_result["scenario"],
                "map_name": batch_result["map_name"],
                "od_mode": batch_result.get("od_mode"),
                "train_ods_ref": batch_result.get("train_ods_ref"),
                "eval_ods_ref": batch_result.get("eval_ods_ref"),
                "kappa": batch_result["kappa"],
                "tf": batch_result["tf"],
                "K": batch_result["K"],
                "record_count": batch_result["record_count"],
                "metric_name": summary["metric_name"],
                "mean_metric_value": summary["mean_metric_value"],
                "std_metric_value": summary["std_metric_value"],
                "mean_offline_time_s": summary["mean_reproduction_time_s"],
                "mean_total_time_s": summary["mean_total_time_s"],
                "batch_result_path": batch_result["result_path"],
                "dataset_mode": batch_result["dataset_mode"],
                "variance_mode": batch_result["variance_mode"],
                "evaluation_contract": batch_result["evaluation_contract"],
                "time_contract": batch_result["time_contract"],
            }
            rows.append(row)
            logger.log(
                "matrix_cell_done",
                batch_index=run_index,
                run_name=row["run_name"],
                metric_name=row["metric_name"],
                mean_metric_value=float(row["mean_metric_value"]),
                batch_result_path=row["batch_result_path"],
            )
        result = {
            "schema_version": "fma_r.v1",
            "algorithm": "FMA_COMPARE",
            "mode": "matrix",
            "matrix_name": resolved_config["matrix_name"],
            "config_path": resolved_config["config_path"],
            "rows": rows,
            "result_path": result_path.as_posix(),
            "log_path": logger.log_path.as_posix(),
        }
        benchmark_rows: list[dict[str, object]] = []
        benchmark_name = None
        benchmark_family = None
        benchmark_metric_name = None
        for row in rows:
            batch_result_path = row.get("batch_result_path")
            if not isinstance(batch_result_path, str):
                continue
            report_path = _benchmark_report_path(Path(batch_result_path))
            if not report_path.is_file():
                continue
            report_payload = json.loads(report_path.read_text(encoding="utf-8"))
            benchmark_name = report_payload.get("benchmark_name", benchmark_name)
            benchmark_family = report_payload.get("benchmark_family", benchmark_family)
            benchmark_metric_name = report_payload.get("metric_name", benchmark_metric_name)
            benchmark_rows.extend(list(report_payload.get("benchmark_rows") or []))
        if benchmark_name is not None:
            result["benchmark_name"] = benchmark_name
            result["benchmark_family"] = benchmark_family
            result["benchmark_metric_name"] = benchmark_metric_name
            result["benchmark_rows"] = benchmark_rows
            report_path = _benchmark_report_path(result_path)
            report_path.write_text(
                json.dumps(
                    {
                        "schema_version": "project_benchmark.v1",
                        "report_kind": "matrix",
                        "is_aggregate": True,
                        "project": "FMA_R",
                        "benchmark_name": benchmark_name,
                        "benchmark_family": benchmark_family,
                        "metric_name": benchmark_metric_name,
                        "run_name": resolved_config["matrix_name"],
                        "scenario": resolved_config["matrix_name"],
                        "result_path": result_path.as_posix(),
                        "log_path": logger.log_path.as_posix(),
                        "benchmark_rows": benchmark_rows,
                        "native_metrics": {"rows": rows},
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            result["benchmark_report_path"] = report_path.as_posix()
        _write_json(result_path, result)
        logger.log("result_written", result_path=result_path, log_path=logger.log_path)
        logger.log(
            "run_done",
            result_path=result_path,
            log_path=logger.log_path,
            row_count=len(rows),
        )
        return result


def _run_single_case(
    config: Mapping[str, object],
    *,
    baseline_module=None,
    rng=None,
    logger=None,
) -> dict[str, object]:
    np.random.seed(int(config["seed"]))
    scenario_name = config.get("scenario_name", config.get("map_name"))
    network_csv_path = _resolve_network_csv_path(config)
    variance_mode = _infer_variance_mode(str(config["map_name"]))
    if logger is not None:
        logger.log("baseline_start", map_name=config["map_name"])
    baseline_started = perf_counter()
    if supports_upstream_baseline(str(config["map_name"])):
        baseline = run_baseline_fma(
            project_root=PROJECT_ROOT,
            map_name=str(config["map_name"]),
            origin=int(config["origin"]),
            destination=int(config["destination"]),
            kappa=float(config["kappa"]),
            tf=float(config["tf"]),
            K=int(config["K"]),
            baseline_module=baseline_module,
            logger=logger,
        )
        baseline_source = "upstream_reference_policy_iteration"
    else:
        baseline = run_public_surrogate_baseline(
            project_root=PROJECT_ROOT,
            map_name=str(config["map_name"]),
            origin=int(config["origin"]),
            destination=int(config["destination"]),
            kappa=float(config["kappa"]),
            tf=float(config["tf"]),
            network_csv_path=network_csv_path,
            rng=rng,
            logger=logger,
        )
        baseline_source = "public_let_surrogate"
    baseline_time_s = perf_counter() - baseline_started
    if logger is not None:
        logger.log(
            "baseline_done",
            budget=float(baseline["T"]),
            prob_true=float(baseline["prob_true"]),
            g_delay_bound=float(baseline["g_delay_bound"]),
            node_path=baseline["node_path"],
        )
    variance = baseline.pop("variance")

    if logger is not None:
        logger.log("reproduction_start", budget=float(baseline["T"]))
    reproduction_started = perf_counter()
    reproduction_kwargs = {
        "project_root": PROJECT_ROOT,
        "map_name": str(config["map_name"]),
        "origin": int(config["origin"]),
        "destination": int(config["destination"]),
        "budget": float(baseline["T"]),
        "kappa": float(config["kappa"]),
        "K": int(config["K"]),
        "variance": variance,
        "rng": rng,
    }
    if network_csv_path is not None and _accepts_parameter(run_rfma_reproduction, "network_csv_path"):
        reproduction_kwargs["network_csv_path"] = network_csv_path
    if _accepts_parameter(run_rfma_reproduction, "logger"):
        reproduction_kwargs["logger"] = logger
    reproduction = run_rfma_reproduction(**reproduction_kwargs)
    reproduction_time_s = perf_counter() - reproduction_started
    if logger is not None:
        logger.log(
            "reproduction_done",
            prob_true=float(reproduction["metrics"]["on_time_true"]),
            g_delay_bound=float(reproduction["metrics"]["delay_bound"]),
            on_time_lower=float(reproduction["metrics"]["on_time_lower"]),
            node_path=reproduction["node_path"],
            policy_evaluation_time_s=float((reproduction.get("profile") or {}).get("policy_evaluation_time_s", 0.0)),
            candidate_search_time_s=float((reproduction.get("profile") or {}).get("candidate_search_time_s", 0.0)),
        )

    diff = {
        "prob_true_diff": reproduction["metrics"]["on_time_true"] - baseline["prob_true"],
        "g_delay_bound_diff": reproduction["metrics"]["delay_bound"] - baseline["g_delay_bound"],
        "on_time_lower_diff": reproduction["metrics"]["on_time_lower"] - baseline["on_time_lower"],
    }
    result = {
        "schema_version": "fma_r.v1",
        "algorithm": "FMA_COMPARE",
        "mode": "single",
        "run_name": config["run_name"],
        "scenario": scenario_name,
        "map_name": config["map_name"],
        "origin": int(config["origin"]),
        "destination": int(config["destination"]),
        "od_mode": config.get("od_mode"),
        "train_ods_ref": config.get("train_ods_ref"),
        "eval_ods_ref": config.get("eval_ods_ref"),
        "kappa": float(config["kappa"]),
        "tf": float(config["tf"]),
        "K": int(config["K"]),
        "seed": int(config["seed"]),
        "config_path": config["config_path"],
        "scenario_path": config["scenario_path"],
        "preset_path": config["preset_path"],
        **_comparison_contract_payload(config, network_csv_path=network_csv_path),
        "variance_mode": variance_mode,
        "metric_name": "sota_lower_bound",
        "metric_value": float(reproduction["metrics"]["on_time_lower"]),
        "primary_metric_name": "sota_lower_bound",
        "primary_metric_value": float(reproduction["metrics"]["on_time_lower"]),
        "empirical_sota_at_T": float(reproduction["metrics"]["on_time_true"]),
        "empirical_mean": None,
        "empirical_std": None,
        "empirical_t_alpha": None,
        "empirical_mean_std_objective": None,
        "sota_bound_gap": float(reproduction["metrics"]["on_time_true"] - reproduction["metrics"]["on_time_lower"]),
        "status": "completed",
        "baseline_source": baseline_source,
        "timing": {
            "setup_time_s": None,
            "reference_time_s": baseline_time_s,
            "reproduction_time_s": reproduction_time_s,
            "policy_evaluation_time_s": _optional_float((reproduction.get("profile") or {}).get("policy_evaluation_time_s")),
            "candidate_search_time_s": _optional_float((reproduction.get("profile") or {}).get("candidate_search_time_s")),
            "train_time_s": None,
            "decision_time_s": reproduction_time_s,
            "offline_time_s": baseline_time_s + reproduction_time_s,
            "online_time_s": None,
            "total_time_s": baseline_time_s + reproduction_time_s,
        },
        "baseline": {
            "budget": float(baseline["T"]),
            "time_s": float(baseline["time_s"]),
            "prob_true": float(baseline["prob_true"]),
            "g_delay_bound": float(baseline["g_delay_bound"]),
            "on_time_lower": float(baseline["on_time_lower"]),
            "node_path": [int(node) for node in baseline["node_path"]],
        },
        "reproduction": {
            "time_s": float(reproduction["time_s"]),
            "node_path": [int(node) for node in reproduction["node_path"]],
            "profile": dict(reproduction.get("profile") or {}),
            "metrics": {
                "prob_true": float(reproduction["metrics"]["on_time_true"]),
                "g_delay_bound": float(reproduction["metrics"]["delay_bound"]),
                "on_time_lower": float(reproduction["metrics"]["on_time_lower"]),
            },
        },
        "diff": diff,
        "result_path": None,
        "log_path": None,
    }
    return result


def _comparison_contract_payload(
    config: Mapping[str, object],
    *,
    network_csv_path: Path,
) -> dict[str, object]:
    dataset_mode = "root_shared_dataset_edges"
    if network_csv_path == (PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "edges.csv").resolve():
        dataset_mode = "root_siouxfalls_canonical_edges"
    elif (PROJECT_ROOT.parent / "data" / "datasets" / "chengdu").resolve() in network_csv_path.parents:
        dataset_mode = "root_chengdu_canonical_edges"
    elif network_csv_path == (PROJECT_ROOT.parent / "data" / "datasets" / "anaheim" / "edges.csv").resolve():
        dataset_mode = "root_anaheim_canonical_edges"
    return {
        "dataset_mode": dataset_mode,
        "evaluation_contract": "baseline_reference_plus_reproduction_recompute",
        "time_contract": "offline_is_reproduction_total_includes_reference",
    }


def _resolve_network_csv_path(config: Mapping[str, object]) -> Path:
    raw_path = config.get("network_csv_path")
    if raw_path in (None, ""):
        raise ValueError("FMA_R formal runs require network_csv_path from repository root data; project-local network fallback has been removed")
    candidate = Path(str(raw_path))
    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        resolved = (PROJECT_ROOT.parent / candidate).resolve()
    if not resolved.exists():
        raise FileNotFoundError(f"network csv not found: {resolved}")
    datasets_root = (PROJECT_ROOT.parent / "data" / "datasets").resolve()
    if datasets_root not in resolved.parents:
        raise ValueError(f"FMA_R formal runs only accept repository root datasets under {datasets_root}: {resolved}")
    return resolved


def _infer_variance_mode(map_name: str) -> str:
    variance_path = PROJECT_ROOT / "Networks" / map_name / "variance.npy"
    if variance_path.exists():
        return "variance_npy"
    return "canonical_edge_cost_var_or_randomized_from_kappa"


def _write_json(output_path: Path, payload: Mapping[str, object]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_csv(output_path: Path, records: list[dict[str, object]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not records:
        raise ValueError("cannot write CSV for empty record list")
    fieldnames = [
        "schema_version",
        "algorithm",
        "run_name",
        "scenario",
        "pair_index",
        "origin",
        "destination",
        "seed",
        "map_name",
        "od_mode",
        "train_ods_ref",
        "eval_ods_ref",
        "kappa",
        "tf",
        "K",
        "metric_name",
        "metric_value",
        "baseline_metric_value",
        "setup_time_s",
        "reference_time_s",
        "reproduction_time_s",
        "policy_evaluation_time_s",
        "candidate_search_time_s",
        "offline_time_s",
        "online_time_s",
        "train_time_s",
        "decision_time_s",
        "total_time_s",
        "status",
        "dataset_mode",
        "variance_mode",
        "evaluation_contract",
        "time_contract",
        "prob_true_diff",
        "g_delay_bound_diff",
        "on_time_lower_diff",
        "baseline_node_path",
        "reproduction_node_path",
    ]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(record)


def _build_batch_summary(records: list[dict[str, object]]) -> dict[str, object]:
    if not records:
        raise ValueError("cannot summarize empty FMA_R batch records")
    metric_values = [float(record["metric_value"]) for record in records]
    reference_times = [float(record["reference_time_s"]) for record in records]
    reproduction_times = [float(record["reproduction_time_s"]) for record in records]
    policy_evaluation_times = [float(record.get("policy_evaluation_time_s") or 0.0) for record in records]
    candidate_search_times = [float(record.get("candidate_search_time_s") or 0.0) for record in records]
    total_times = [float(record["total_time_s"]) for record in records]
    prob_true_diffs = [float(record["prob_true_diff"]) for record in records]
    g_delay_bound_diffs = [float(record["g_delay_bound_diff"]) for record in records]
    on_time_lower_diffs = [float(record["on_time_lower_diff"]) for record in records]
    return {
        "schema_version": "fma_r.v1",
        "metric_name": str(records[0]["metric_name"]),
        "record_count": len(records),
        "od_pair_count": len({(record["origin"], record["destination"]) for record in records}),
        "mean_metric_value": _mean(metric_values),
        "std_metric_value": _std(metric_values),
        "mean_prob_true_diff": _mean(prob_true_diffs),
        "std_prob_true_diff": _std(prob_true_diffs),
        "mean_g_delay_bound_diff": _mean(g_delay_bound_diffs),
        "std_g_delay_bound_diff": _std(g_delay_bound_diffs),
        "mean_on_time_lower_diff": _mean(on_time_lower_diffs),
        "std_on_time_lower_diff": _std(on_time_lower_diffs),
        "total_reference_time_s": sum(reference_times),
        "mean_reference_time_s": _mean(reference_times),
        "total_reproduction_time_s": sum(reproduction_times),
        "mean_reproduction_time_s": _mean(reproduction_times),
        "total_policy_evaluation_time_s": sum(policy_evaluation_times),
        "mean_policy_evaluation_time_s": _mean(policy_evaluation_times),
        "total_candidate_search_time_s": sum(candidate_search_times),
        "mean_candidate_search_time_s": _mean(candidate_search_times),
        "mean_total_time_s": _mean(total_times),
        "total_time_s": sum(total_times),
    }


def _mean(values: list[float]) -> float:
    return float(sum(values) / len(values))


def _std(values: list[float]) -> float:
    mean_value = _mean(values)
    variance = sum((float(value) - mean_value) ** 2 for value in values) / len(values)
    return float(math.sqrt(max(variance, 0.0)))


def _accepts_parameter(callable_obj, parameter_name: str) -> bool:
    try:
        signature = inspect.signature(callable_obj)
    except (TypeError, ValueError):
        return False
    return parameter_name in signature.parameters
