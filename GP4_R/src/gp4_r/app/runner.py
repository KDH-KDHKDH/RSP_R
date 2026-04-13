from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
from typing import Any, Mapping, Union

from gp4_r.algo.gp4 import run_gp4_single
from gp4_r.app.config import load_matrix_config, load_run_config
from gp4_r.app.runlog import create_run_logger
from gp4_r.eval.io import load_graph


def _write_json(path: Path, payload: Mapping[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _benchmark_report_path(result_path: Path) -> Path:
    return result_path.parent / "benchmark_report.json"


def _optional_float(value: object) -> float | None:
    if value is None:
        return None
    return float(value)


def _standardize_timing(*, setup_time_s: float, decision_time_s: float) -> dict[str, float | None]:
    return {
        "setup_time_s": float(setup_time_s),
        "offline_time_s": float(setup_time_s),
        "online_time_s": float(decision_time_s),
        "train_time_s": None,
        "decision_time_s": float(decision_time_s),
        "total_time_s": float(setup_time_s + decision_time_s),
    }


def _build_benchmark_rows(result: Mapping[str, object], *, benchmark: Mapping[str, object] | None) -> list[dict[str, object]]:
    if not isinstance(benchmark, Mapping) or not benchmark.get("name"):
        return []
    timing = dict(result.get("timing") or {})
    is_batch = str(result.get("mode")) == "batch"
    summary = dict(result.get("summary") or {})
    metric_value = result.get("metric_value")
    if metric_value is None:
        metric_value = summary.get("mean_metric_value")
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
            "algorithm": str(result.get("algorithm", "GP4")),
            "project": "GP4_R",
            "variant": str(result.get("algorithm", "GP4")),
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
            "metric_name": str(benchmark.get("metric_name", "empirical_sota_at_T")),
            "metric_value": _optional_float(metric_value),
            "task_family": "SOTA",
            "primary_metric_name": str(benchmark.get("metric_name", "empirical_sota_at_T")),
            "primary_metric_value": _optional_float(metric_value),
            "empirical_mean": _optional_float(result.get("empirical_mean")),
            "empirical_std": _optional_float(result.get("empirical_std")),
            "empirical_t_alpha": _optional_float(result.get("empirical_t_alpha")),
            "empirical_sota_at_T": _optional_float(result.get("empirical_sota_at_T", metric_value)),
            "empirical_mean_std_objective": _optional_float(result.get("empirical_mean_std_objective")),
            "prior_knowledge": "covariance",
            "output_type": "dynamic_policy",
            "supports_unseen_destination": False,
            "paper_supports_unseen_destination": False,
            "reproduction_supports_unseen_destination": False,
            "supports_dynamic_policy": True,
            "project_specific_metric_name": "backbone_sample_count",
            "project_specific_metric_value": result.get("backbone_sample_count"),
            "record_count": result.get("record_count"),
            "od_pair_count": result.get("od_pair_count", result.get("record_count")),
            "episodes_to_within_1pct": None,
            "best_metric": None,
            "episodes_ran": result.get("evaluation_samples"),
            "budget_alpha": result.get("zeta"),
            "config_path": result.get("config_path"),
            "dataset_mode": result.get("dataset_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
        }
    ]


def _attach_benchmark_report(
    result: dict[str, Any],
    *,
    benchmark: Mapping[str, object] | None,
    result_path: Path,
    log_path: str,
) -> None:
    if not isinstance(benchmark, Mapping) or not benchmark.get("name"):
        return
    benchmark_rows = _build_benchmark_rows(result, benchmark=benchmark)
    report_path = _benchmark_report_path(result_path)
    report_payload = {
        "schema_version": "project_benchmark.v1",
        "report_kind": str(result.get("mode", "single")),
        "is_aggregate": bool(result.get("mode") in {"batch", "matrix"}),
        "project": "GP4_R",
        "benchmark_name": benchmark.get("name"),
        "benchmark_family": benchmark.get("family"),
        "metric_name": benchmark.get("metric_name", "empirical_sota_at_T"),
        "run_name": result.get("run_name"),
        "scenario": result.get("scenario"),
        "result_path": result_path.as_posix(),
        "log_path": log_path,
        "task_family": "SOTA",
        "primary_metric_name": result.get("primary_metric_name", benchmark.get("metric_name", "empirical_sota_at_T")),
        "benchmark_rows": benchmark_rows,
        "native_metrics": result.get("native_metrics", {}),
    }
    _write_json(report_path, report_payload)
    result["benchmark_name"] = benchmark.get("name")
    result["benchmark_family"] = benchmark.get("family")
    result["benchmark_metric_name"] = benchmark.get("metric_name", "empirical_sota_at_T")
    result["benchmark_rows"] = benchmark_rows
    result["benchmark_report_path"] = report_path.as_posix()


def _resolve_result_path(output: Mapping[str, object], fallback: str) -> Path:
    return Path(str(output.get("result_path", fallback)))


def _default_batch_single_result_path(*, batch_result_path: Path, origin: int, destination: int) -> Path:
    return batch_result_path.parent / "children" / f"od_{origin}_{destination}" / "result.json"


def _estimate_remaining_s(*, completed_units: int, total_units: int, elapsed_s: float) -> float | None:
    if total_units <= 0:
        return None
    if completed_units >= total_units:
        return 0.0
    if completed_units <= 0 or elapsed_s <= 0.0:
        return None
    return float((elapsed_s / completed_units) * (total_units - completed_units))


def _single_progress_callback(*, logger: Any):
    def _callback(progress: Mapping[str, object]) -> None:
        logger.log("eval_progress", **progress)

    return _callback


def run_single(config: Union[str, Path, Mapping[str, object]]) -> dict[str, Any]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "single":
        raise ValueError("run_single requires mode=single")

    output = dict(payload.get("output") or {})
    result_path = _resolve_result_path(output, "GP4_R/artifacts/official/gp4_single/result.json")
    with create_run_logger(str(payload["run_name"]), "single", output) as logger:
        logger.log(
            "run_start",
            algorithm="GP4",
            mode="single",
            run_name=payload["run_name"],
            config_path=payload.get("config_path"),
            origin=payload.get("origin"),
            destination=payload.get("destination"),
            zeta=payload.get("zeta"),
            evaluation_samples=payload.get("evaluation_samples"),
            sampling_count=payload.get("sampling_count"),
            backbone_sample_count=payload.get("backbone_sample_count"),
        )

        t0 = perf_counter()
        graph = load_graph(payload)
        setup_time_s = perf_counter() - t0
        logger.log(
            "setup_done",
            graph_name=graph.graph_name,
            origin=graph.origin,
            destination=graph.destination,
            edge_count=len(graph.edges),
            variance_source=graph.variance_source,
            setup_time_s=setup_time_s,
        )

        t1 = perf_counter()
        gp4_result = run_gp4_single(
            payload,
            graph,
            progress_callback=_single_progress_callback(logger=logger),
        )
        decision_time_s = perf_counter() - t1
        timing = _standardize_timing(setup_time_s=setup_time_s, decision_time_s=decision_time_s)

        representative_episode = dict(gp4_result["native_metrics"]["representative_episode"])
        result = {
            "schema_version": "gp4_r.v2",
            "algorithm": str(payload.get("algorithm", "GP4")),
            "mode": "single",
            "run_name": str(payload["run_name"]),
            "scenario": str(payload.get("scenario_name", "unknown")),
            "origin": int(payload["origin"]),
            "destination": int(payload["destination"]),
            "seed": int(payload.get("seed", 0)),
            "zeta": float(payload.get("zeta", 1.0)),
            "metric_name": str(gp4_result["metric_name"]),
            "metric_value": float(gp4_result["metric_value"]),
            "primary_metric_name": str(gp4_result["metric_name"]),
            "primary_metric_value": float(gp4_result["metric_value"]),
            "empirical_mean": float(gp4_result["empirical_mean"]),
            "empirical_std": float(gp4_result["empirical_std"]),
            "empirical_t_alpha": float(gp4_result["empirical_t_alpha"]),
            "empirical_sota_at_T": float(gp4_result["metric_value"]),
            "empirical_mean_std_objective": float(
                gp4_result["empirical_mean"] + float(payload.get("zeta", 1.0)) * gp4_result["empirical_std"]
            ),
            "evaluation_samples": int(gp4_result["evaluation_samples"]),
            "sample_count": int(gp4_result["sample_count"]),
            "backbone_sample_count": int(gp4_result["backbone_sample_count"]),
            "reached_count": int(gp4_result["reached_count"]),
            "time_budget": float(gp4_result["time_budget"]),
            "baseline_shortest_path": list(gp4_result["baseline_shortest_path"]),
            "baseline_path_mean": float(gp4_result["baseline_path_mean"]),
            "baseline_path_var": float(gp4_result["baseline_path_var"]),
            "selected_edge_id": gp4_result["selected_edge_id"],
            "selected_path_edge_ids": list(gp4_result["selected_path_edge_ids"]),
            "decision_value": float(gp4_result["decision_value"]),
            "dataset_mode": str(payload.get("dataset_mode", "unknown")),
            "distribution_mode": str(gp4_result["distribution_mode"]),
            "variance_source": str(payload.get("variance_source", graph.variance_source)),
            "evaluation_contract": str(gp4_result["evaluation_contract"]),
            "time_contract": str(gp4_result["time_contract"]),
            "status": str(gp4_result["status"]),
            "timing": timing,
            "config_path": str(payload.get("config_path", "")),
            "result_path": result_path.as_posix(),
            "log_path": logger.log_path.as_posix(),
            "native_metrics": {
                "representative_episode": representative_episode,
                "candidate_scores": list(gp4_result["candidate_scores"]),
                "backbone_sample_count": int(gp4_result["backbone_sample_count"]),
                "mean_observed_total_cost": gp4_result["native_metrics"]["mean_observed_total_cost"],
                "expected_positive_part_reference": gp4_result["native_metrics"]["expected_positive_part_reference"],
                "episode_records": gp4_result["native_metrics"]["episode_records"],
                "graph_name": graph.graph_name,
                "graph_variance_source": graph.variance_source,
            },
        }

        _attach_benchmark_report(
            result,
            benchmark=payload.get("benchmark") if isinstance(payload.get("benchmark"), Mapping) else None,
            result_path=result_path,
            log_path=logger.log_path.as_posix(),
        )
        _write_json(result_path, result)
        logger.log(
            "result",
            metric_name=result["metric_name"],
            metric_value=result["metric_value"],
            empirical_mean=result["empirical_mean"],
            empirical_std=result["empirical_std"],
            reached_count=result["reached_count"],
            evaluation_samples=result["evaluation_samples"],
            total_time_s=timing["total_time_s"],
        )
        logger.log(
            "result_written",
            result_path=result_path.as_posix(),
            benchmark_report_path=result.get("benchmark_report_path"),
            log_path=logger.log_path,
        )
        logger.log(
            "run_done",
            result_path=result_path.as_posix(),
            metric_name=result["metric_name"],
            metric_value=result["metric_value"],
            total_time_s=timing["total_time_s"],
        )
        return result


def run_batch(config: Union[str, Path, Mapping[str, object]]) -> dict[str, Any]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "batch":
        raise ValueError("run_batch requires mode=batch")

    output = dict(payload.get("output") or {})
    batch_result_path = _resolve_result_path(output, "GP4_R/artifacts/official/gp4_batch/result.json")
    total_pairs = len(payload.get("od_pairs") or [])
    with create_run_logger(str(payload["run_name"]), "batch", output) as logger:
        logger.log(
            "run_start",
            algorithm="GP4",
            mode="batch",
            run_name=payload["run_name"],
            config_path=payload.get("config_path"),
            od_pair_count=total_pairs,
            zeta=payload.get("zeta"),
            evaluation_samples=payload.get("evaluation_samples"),
        )

        batch_start = perf_counter()
        records: list[dict[str, Any]] = []
        total_setup_time_s = 0.0
        total_offline_time_s = 0.0
        total_online_time_s = 0.0
        total_decision_time_s = 0.0
        total_evaluation_samples = 0
        seen_result_paths: set[str] = set()

        for pair_index, od_pair in enumerate(payload.get("od_pairs") or [], start=1):
            origin, destination = int(od_pair[0]), int(od_pair[1])
            logger.log(
                "pair_start",
                pair_index=pair_index,
                total_pairs=total_pairs,
                origin=origin,
                destination=destination,
            )
            child_result_path = _default_batch_single_result_path(
                batch_result_path=batch_result_path,
                origin=origin,
                destination=destination,
            )
            if child_result_path.as_posix() in seen_result_paths:
                raise ValueError(f"duplicate child result path generated for GP4_R batch: {child_result_path}")
            seen_result_paths.add(child_result_path.as_posix())

            child_payload = dict(payload)
            child_payload["mode"] = "single"
            child_payload["origin"] = origin
            child_payload["destination"] = destination
            child_payload["run_name"] = f"{payload['run_name']}_od_{origin}_{destination}"
            child_output = dict(output)
            child_output["result_path"] = child_result_path.as_posix()
            child_output.setdefault("log_dir", output.get("log_dir", "GP4_R/artifacts/logs"))
            child_payload["output"] = child_output
            child_result = run_single(child_payload)
            records.append(child_result)

            timing = dict(child_result.get("timing") or {})
            total_setup_time_s += float(timing.get("setup_time_s", 0.0) or 0.0)
            total_offline_time_s += float(timing.get("offline_time_s", 0.0) or 0.0)
            total_online_time_s += float(timing.get("online_time_s", 0.0) or 0.0)
            total_decision_time_s += float(timing.get("decision_time_s", 0.0) or 0.0)
            total_evaluation_samples += int(child_result.get("evaluation_samples", 0) or 0)

            batch_elapsed_s = perf_counter() - batch_start
            batch_eta_s = _estimate_remaining_s(
                completed_units=pair_index,
                total_units=total_pairs,
                elapsed_s=batch_elapsed_s,
            )
            logger.log(
                "pair_done",
                pair_index=pair_index,
                total_pairs=total_pairs,
                origin=origin,
                destination=destination,
                child_metric_name=child_result["metric_name"],
                child_metric_value=child_result["metric_value"],
                child_total_time_s=timing.get("total_time_s"),
                batch_elapsed_s=batch_elapsed_s,
                batch_eta_s=batch_eta_s,
                child_log_path=child_result["log_path"],
            )

        batch_wall_time_s = perf_counter() - batch_start
        metric_values = [float(record["metric_value"]) for record in records]
        batch_result = {
            "schema_version": "gp4_r.v2",
            "algorithm": str(payload.get("algorithm", "GP4")),
            "mode": "batch",
            "run_name": str(payload["run_name"]),
            "scenario": str(payload.get("scenario_name", "unknown")),
            "seed": int(payload.get("seed", 0)),
            "zeta": float(payload.get("zeta", 1.0)),
            "backbone_sample_count": int(payload.get("backbone_sample_count", 2)),
            "metric_name": "empirical_sota_at_T",
            "metric_value": float(sum(metric_values) / len(metric_values)) if metric_values else 0.0,
            "primary_metric_name": "empirical_sota_at_T",
            "primary_metric_value": float(sum(metric_values) / len(metric_values)) if metric_values else 0.0,
            "empirical_mean": (
                float(sum(float(record["empirical_mean"]) for record in records) / len(records))
                if records and all(record.get("empirical_mean") is not None for record in records)
                else None
            ),
            "empirical_std": (
                float(sum(float(record["empirical_std"]) for record in records) / len(records))
                if records and all(record.get("empirical_std") is not None for record in records)
                else None
            ),
            "empirical_t_alpha": (
                float(sum(float(record["empirical_t_alpha"]) for record in records) / len(records))
                if records and all(record.get("empirical_t_alpha") is not None for record in records)
                else None
            ),
            "empirical_sota_at_T": float(sum(metric_values) / len(metric_values)) if metric_values else 0.0,
            "empirical_mean_std_objective": (
                float(
                    sum(float(record["empirical_mean_std_objective"]) for record in records) / len(records)
                )
                if records and all(record.get("empirical_mean_std_objective") is not None for record in records)
                else None
            ),
            "dataset_mode": str(payload.get("dataset_mode", "unknown")),
            "distribution_mode": "gaussian_mean_covariance_link_model",
            "variance_source": str(payload.get("variance_source", "canonical_edge_var")),
            "record_count": len(records),
            "od_pair_count": len(records),
            "evaluation_samples": int(total_evaluation_samples),
            "evaluation_contract": "shared_eval_aggregate_of_single_gp4_rollouts",
            "time_contract": "batch_wall_time_with_child_time_sums",
            "status": "completed",
            "summary": {
                "metric_name": "empirical_sota_at_T",
                "mean_metric_value": float(sum(metric_values) / len(metric_values)) if metric_values else 0.0,
                "std_metric_value": (
                    0.0
                    if len(metric_values) < 2
                    else float(
                        (
                            sum(
                                (value - (sum(metric_values) / len(metric_values))) ** 2
                                for value in metric_values
                            )
                            / len(metric_values)
                        )
                        ** 0.5
                    )
                ),
                "od_pair_count": len(records),
            },
            "timing": {
                "setup_time_s": total_setup_time_s,
                "offline_time_s": total_offline_time_s,
                "online_time_s": total_online_time_s,
                "train_time_s": None,
                "decision_time_s": total_decision_time_s,
                "total_time_s": float(batch_wall_time_s),
            },
            "config_path": str(payload.get("config_path", "")),
            "result_path": batch_result_path.as_posix(),
            "log_path": logger.log_path.as_posix(),
            "records": records,
            "native_metrics": {
                "child_result_paths": [record["result_path"] for record in records],
                "child_benchmark_report_paths": [record.get("benchmark_report_path") for record in records],
            },
        }

        _attach_benchmark_report(
            batch_result,
            benchmark=payload.get("benchmark") if isinstance(payload.get("benchmark"), Mapping) else None,
            result_path=batch_result_path,
            log_path=logger.log_path.as_posix(),
        )
        _write_json(batch_result_path, batch_result)
        logger.log(
            "result",
            metric_name=batch_result["metric_name"],
            metric_value=batch_result["metric_value"],
            record_count=batch_result["record_count"],
            summary_mean_metric_value=batch_result["summary"]["mean_metric_value"],
            summary_std_metric_value=batch_result["summary"]["std_metric_value"],
            total_time_s=batch_result["timing"]["total_time_s"],
        )
        logger.log(
            "result_written",
            result_path=batch_result_path.as_posix(),
            benchmark_report_path=batch_result.get("benchmark_report_path"),
            log_path=logger.log_path,
        )
        logger.log(
            "run_done",
            result_path=batch_result_path.as_posix(),
            metric_name=batch_result["metric_name"],
            metric_value=batch_result["metric_value"],
            total_time_s=batch_result["timing"]["total_time_s"],
        )
        return batch_result


def run_matrix(config: Union[str, Path, Mapping[str, object]]) -> dict[str, Any]:
    payload = load_matrix_config(config) if not isinstance(config, Mapping) else dict(config)
    output = dict(payload.get("output") or {})
    result_path = _resolve_result_path(output, "GP4_R/artifacts/official/gp4_matrix/result.json")
    total_rows = len(payload["run_paths"])
    with create_run_logger(str(payload["matrix_name"]), "matrix", output) as logger:
        logger.log(
            "run_start",
            algorithm="GP4",
            mode="matrix",
            matrix_name=payload["matrix_name"],
            config_path=payload.get("config_path"),
            row_count=total_rows,
        )

        matrix_start = perf_counter()
        rows: list[dict[str, Any]] = []
        child_benchmark_rows: list[dict[str, Any]] = []
        for row_index, run_path in enumerate(payload["run_paths"], start=1):
            logger.log("row_start", row_index=row_index, total_rows=total_rows, run_path=run_path)
            run_payload = load_run_config(run_path)
            if str(run_payload["mode"]) == "single":
                row_result = run_single(run_payload)
            elif str(run_payload["mode"]) == "batch":
                row_result = run_batch(run_payload)
            else:
                raise ValueError(f"unsupported mode in matrix run list: {run_payload['mode']}")
            rows.append(
                {
                    "run_name": row_result["run_name"],
                    "mode": row_result["mode"],
                    "metric_name": row_result["metric_name"],
                    "metric_value": row_result["metric_value"],
                    "record_count": row_result.get("record_count", 1),
                    "result_path": row_result["result_path"],
                    "benchmark_report_path": row_result.get("benchmark_report_path"),
                }
            )
            child_benchmark_rows.extend(list(row_result.get("benchmark_rows") or []))
            matrix_elapsed_s = perf_counter() - matrix_start
            matrix_eta_s = _estimate_remaining_s(
                completed_units=row_index,
                total_units=total_rows,
                elapsed_s=matrix_elapsed_s,
            )
            logger.log(
                "row_done",
                row_index=row_index,
                total_rows=total_rows,
                run_name=row_result["run_name"],
                mode=row_result["mode"],
                metric_name=row_result["metric_name"],
                metric_value=row_result["metric_value"],
                matrix_elapsed_s=matrix_elapsed_s,
                matrix_eta_s=matrix_eta_s,
            )

        matrix_result = {
            "schema_version": "gp4_r.v2",
            "algorithm": "GP4",
            "mode": "matrix",
            "run_name": str(payload["matrix_name"]),
            "scenario": str(payload["matrix_name"]),
            "metric_name": "empirical_sota_at_T",
            "metric_value": rows[0]["metric_value"] if rows else None,
            "primary_metric_name": "empirical_sota_at_T",
            "primary_metric_value": rows[0]["metric_value"] if rows else None,
            "status": "completed",
            "row_count": len(rows),
            "rows": rows,
            "config_path": str(payload.get("config_path", "")),
            "result_path": result_path.as_posix(),
            "log_path": logger.log_path.as_posix(),
            "native_metrics": {
                "child_benchmark_rows": child_benchmark_rows,
            },
        }
        if child_benchmark_rows:
            matrix_result["benchmark_rows"] = child_benchmark_rows
            report_path = _benchmark_report_path(result_path)
            _write_json(
                report_path,
                {
                    "schema_version": "project_benchmark.v1",
                    "report_kind": "matrix",
                    "is_aggregate": True,
                    "project": "GP4_R",
                    "benchmark_name": matrix_result["benchmark_rows"][0].get("benchmark_name"),
                    "benchmark_family": matrix_result["benchmark_rows"][0].get("benchmark_family"),
                    "metric_name": "empirical_sota_at_T",
                    "run_name": matrix_result["run_name"],
                    "scenario": matrix_result["scenario"],
                    "result_path": result_path.as_posix(),
                    "log_path": logger.log_path.as_posix(),
                    "benchmark_rows": child_benchmark_rows,
                    "native_metrics": matrix_result["native_metrics"],
                },
            )
            matrix_result["benchmark_report_path"] = report_path.as_posix()
        _write_json(result_path, matrix_result)
        logger.log(
            "result",
            row_count=matrix_result["row_count"],
            first_metric_value=matrix_result["metric_value"],
        )
        logger.log(
            "result_written",
            result_path=result_path.as_posix(),
            benchmark_report_path=matrix_result.get("benchmark_report_path"),
            log_path=logger.log_path,
        )
        logger.log("run_done", result_path=result_path.as_posix(), row_count=len(rows))
        return matrix_result
