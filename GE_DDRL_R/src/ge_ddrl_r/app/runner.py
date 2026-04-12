from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
from typing import Any, Mapping, Union

from ge_ddrl_r.algo.training_core import run_training_core
from ge_ddrl_r.app.config import load_matrix_config, load_run_config
from ge_ddrl_r.app.runlog import create_run_logger
from ge_ddrl_r.eval.io import load_network_data


def _write_json(path: Path, payload: Mapping[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _benchmark_report_path(result_path: Path) -> Path:
    return result_path.parent / "benchmark_report.json"


def _resolve_result_path(output: Mapping[str, object], fallback: str) -> Path:
    return Path(str(output.get("result_path", fallback)))


def _default_batch_single_result_path(*, batch_result_path: Path, origin: int, destination: int) -> Path:
    return batch_result_path.parent / "children" / f"od_{origin}_{destination}" / "result.json"


def _optional_float(value: object) -> float | None:
    if value is None:
        return None
    return float(value)


def _metric_std(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / len(values)
    return float(variance ** 0.5)


def _standardize_timing(*, setup_time_s: float, train_time_s: float, decision_time_s: float) -> dict[str, float | None]:
    offline_time_s = float(setup_time_s + train_time_s)
    return {
        "setup_time_s": float(setup_time_s),
        "offline_time_s": offline_time_s,
        "online_time_s": float(decision_time_s),
        "train_time_s": float(train_time_s),
        "decision_time_s": float(decision_time_s),
        "total_time_s": float(offline_time_s + decision_time_s),
    }


def _normalize_benchmark_metric_name(benchmark: Mapping[str, object]) -> str:
    return str(benchmark.get("metric_name", "empirical_sota_at_T"))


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
            "algorithm": str(result.get("algorithm", "GE-DDRL")),
            "project": "GE_DDRL_R",
            "variant": str(result.get("policy_backend", "training_core")),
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
            "metric_name": _normalize_benchmark_metric_name(benchmark),
            "metric_value": _optional_float(metric_value),
            "task_family": "Universal",
            "primary_metric_name": str(result.get("primary_metric_name", _normalize_benchmark_metric_name(benchmark))),
            "primary_metric_value": _optional_float(result.get("primary_metric_value", metric_value)),
            "empirical_mean": _optional_float(result.get("empirical_mean")),
            "empirical_std": _optional_float(result.get("empirical_std")),
            "empirical_t_alpha": _optional_float(result.get("empirical_t_alpha")),
            "empirical_sota_at_T": _optional_float(result.get("empirical_sota_at_T", metric_value)),
            "empirical_mean_std_objective": _optional_float(result.get("empirical_mean_std_objective")),
            "prior_knowledge": "samples",
            "output_type": "distribution_model",
            "supports_unseen_destination": True,
            "paper_supports_unseen_destination": True,
            "reproduction_supports_unseen_destination": True,
            "comparison_view_note": "Universal method reported on the shared on-time view without changing its primary task family.",
            "supports_dynamic_policy": True,
            "project_specific_metric_name": "distribution_train_loss",
            "project_specific_metric_value": _optional_float(result.get("project_specific_metric_value")),
            "record_count": result.get("record_count"),
            "od_pair_count": result.get("od_pair_count", result.get("record_count")),
            "episodes_to_within_1pct": None,
            "best_metric": None,
            "episodes_ran": result.get("sample_count", result.get("evaluation_samples")),
            "budget_alpha": result.get("rsp_parameter"),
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
        "project": "GE_DDRL_R",
        "benchmark_name": benchmark.get("name"),
        "benchmark_family": benchmark.get("family"),
        "metric_name": _normalize_benchmark_metric_name(benchmark),
        "run_name": result.get("run_name"),
        "scenario": result.get("scenario"),
        "result_path": result_path.as_posix(),
        "log_path": log_path,
        "task_family": "Universal",
        "primary_metric_name": result.get("primary_metric_name", _normalize_benchmark_metric_name(benchmark)),
        "benchmark_rows": benchmark_rows,
        "native_metrics": {
            **dict(result.get("native_metrics", {})),
            "paper_supports_unseen_destination": True,
            "reproduction_supports_unseen_destination": True,
            "comparison_view_note": "Universal method reported on the shared on-time view without changing its primary task family.",
        },
    }
    _write_json(report_path, report_payload)
    result["benchmark_name"] = benchmark.get("name")
    result["benchmark_family"] = benchmark.get("family")
    result["benchmark_metric_name"] = _normalize_benchmark_metric_name(benchmark)
    result["benchmark_rows"] = benchmark_rows
    result["benchmark_report_path"] = report_path.as_posix()


def _write_matrix_benchmark_report(
    result: dict[str, Any],
    *,
    benchmark: Mapping[str, object] | None,
    result_path: Path,
    log_path: str,
) -> None:
    if not isinstance(benchmark, Mapping) or not benchmark.get("name"):
        return
    child_benchmark_rows = list(result.get("benchmark_rows") or [])
    report_path = _benchmark_report_path(result_path)
    report_payload = {
        "schema_version": "project_benchmark.v1",
        "report_kind": "matrix",
        "is_aggregate": True,
        "project": "GE_DDRL_R",
        "benchmark_name": benchmark.get("name"),
        "benchmark_family": benchmark.get("family"),
        "metric_name": _normalize_benchmark_metric_name(benchmark),
        "run_name": result.get("run_name"),
        "scenario": result.get("scenario"),
        "result_path": result_path.as_posix(),
        "log_path": log_path,
        "benchmark_rows": child_benchmark_rows,
        "native_metrics": result.get("native_metrics", {}),
    }
    _write_json(report_path, report_payload)
    result["benchmark_report_path"] = report_path.as_posix()


def run_single(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "single":
        raise ValueError("run_single requires mode=single")

    output = dict(payload.get("output") or {})
    result_path = _resolve_result_path(output, "GE_DDRL_R/artifacts/official/ge_ddrl_single/result.json")
    logger = create_run_logger(str(payload["run_name"]), "single", output)

    logger.log(
        "run_start",
        algorithm="GE-DDRL",
        mode="single",
        run_name=payload["run_name"],
        config_path=payload.get("config_path"),
        origin=payload.get("origin"),
        destination=payload.get("destination"),
        rsp_parameter=payload.get("rsp_parameter"),
    )

    setup_start = perf_counter()
    network = load_network_data(
        network_path=str(payload.get("network_path", "")),
        dataset_mode=str(payload.get("dataset_mode", "")),
        rsp_parameter=float(payload.get("rsp_parameter", 1.0)),
    )
    setup_time_s = perf_counter() - setup_start

    training_result = run_training_core(
        network=network,
        origin=(None if payload.get("origin") is None else int(payload.get("origin"))),
        destination=int(payload.get("destination", 0)),
        rsp_type=str(payload.get("rsp_type", "LET")),
        rsp_parameter=float(payload.get("rsp_parameter", 1.0)),
        seed=int(payload.get("seed", 0)),
        episodes=int(payload.get("episodes", 0)),
        train_episodes=int(payload.get("train_episodes", 10)),
        embedding_dim=int(payload.get("embedding_dim", 16)),
        batch_size=int(payload.get("batch_size", 8)),
        layer_size=int(payload.get("layer_size", 128)),
        buffer_size=int(payload.get("buffer_size", 2000)),
        learning_rate=float(payload.get("learning_rate", 1e-3)),
        tau=float(payload.get("tau", 1e-2)),
        gamma=float(payload.get("gamma", 1.0)),
        n_step=int(payload.get("n_step", 1)),
        num_quantiles=int(payload.get("num_quantiles", 32)),
        epsilon_episodes=int(payload.get("epsilon_episodes", int(payload.get("train_episodes", 10)))),
        min_epsilon=float(payload.get("min_epsilon", 0.05)),
        embedding_num_walks=int(payload.get("embedding_num_walks", 200)),
        embedding_walk_length=int(payload.get("embedding_walk_length", 100)),
    )
    timing = _standardize_timing(
        setup_time_s=setup_time_s,
        train_time_s=training_result.train_time_s,
        decision_time_s=training_result.decision_time_s,
    )

    result: dict[str, Any] = {
        "schema_version": "ge_ddrl_r.v2",
        "algorithm": str(payload.get("algorithm", "GE-DDRL")),
        "mode": "single",
        "run_name": str(payload["run_name"]),
        "scenario": str(payload.get("scenario_name", "unknown")),
        "origin": int(training_result.selected_origin),
        "destination": int(training_result.destination),
        "seed": int(payload.get("seed", 0)),
        "rsp_type": str(payload.get("rsp_type", "LET")),
        "rsp_parameter": float(payload.get("rsp_parameter", 1.0)),
        "episodes": int(payload.get("episodes", 0)),
        "dataset_mode": str(payload.get("dataset_mode", "unknown")),
        "metric_name": "empirical_sota_at_T",
        "metric_value": float(training_result.success_rate),
        "primary_metric_name": "empirical_sota_at_T",
        "primary_metric_value": float(training_result.success_rate),
        "empirical_mean": float(training_result.empirical_mean_time),
        "empirical_std": float(training_result.empirical_std_time),
        "empirical_t_alpha": float(training_result.empirical_t_alpha),
        "empirical_sota_at_T": float(training_result.success_rate),
        "empirical_mean_std_objective": None,
        "sample_count": int(training_result.sample_count),
        "origin_selection_mode": str(training_result.origin_selection_mode),
        "candidate_origin_count": int(training_result.candidate_origin_count),
        "policy_backend": str(training_result.policy_backend),
        "decision_step_count": int(training_result.decision_step_count),
        "embedding_backend": training_result.embedding_backend,
        "train_episodes": int(payload.get("train_episodes", 10)),
        "planned_mean_time": float(training_result.planned_mean_time),
        "time_budget": float(training_result.time_budget),
        "selected_path_nodes": list(training_result.selected_path_nodes),
        "selected_edge_ids": list(training_result.selected_edge_ids),
        "network_node_count": int(network.node_count),
        "network_edge_count": int(network.edge_count),
        "network_path": str(network.network_path),
        "evaluation_contract": "on_time_arrival_probability_under_rsp_budget",
        "time_contract": "setup_plus_training_plus_decision",
        "status": "completed",
        "timing": timing,
        "config_path": str(payload.get("config_path", "")),
        "result_path": result_path.as_posix(),
        "log_path": logger.log_path.as_posix(),
        "native_metrics": {
            "training_meta": dict(training_result.training_meta),
            "policy_trace_scores": list(training_result.policy_trace_scores),
            "policy_trace_quantiles": list(training_result.policy_trace_quantiles),
        },
        "project_specific_metric_value": training_result.training_meta.get("training_last_loss"),
    }

    _attach_benchmark_report(
        result,
        benchmark=payload.get("benchmark") if isinstance(payload.get("benchmark"), Mapping) else None,
        result_path=result_path,
        log_path=logger.log_path.as_posix(),
    )
    _write_json(result_path, result)
    logger.log(
        "run_done",
        result_path=result_path.as_posix(),
        metric_name=result["metric_name"],
        metric_value=result["metric_value"],
        total_time_s=timing["total_time_s"],
    )
    return result


def run_batch(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "batch":
        raise ValueError("run_batch requires mode=batch")

    output = dict(payload.get("output") or {})
    batch_result_path = _resolve_result_path(output, "GE_DDRL_R/artifacts/official/ge_ddrl_batch/result.json")
    logger = create_run_logger(str(payload["run_name"]), "batch", output)
    logger.log(
        "run_start",
        algorithm="GE-DDRL",
        mode="batch",
        run_name=payload["run_name"],
        config_path=payload.get("config_path"),
        od_pair_count=len(payload.get("od_pairs") or []),
    )

    batch_start = perf_counter()
    records: list[dict[str, Any]] = []
    total_setup_time_s = 0.0
    total_offline_time_s = 0.0
    total_online_time_s = 0.0
    total_train_time_s = 0.0
    total_decision_time_s = 0.0
    total_sample_count = 0
    seen_result_paths: set[str] = set()

    for od_pair in payload.get("od_pairs") or []:
        origin, destination = int(od_pair[0]), int(od_pair[1])
        child_result_path = _default_batch_single_result_path(
            batch_result_path=batch_result_path,
            origin=origin,
            destination=destination,
        )
        if child_result_path.as_posix() in seen_result_paths:
            raise ValueError(f"duplicate child result path generated for GE_DDRL_R batch: {child_result_path}")
        seen_result_paths.add(child_result_path.as_posix())

        child_payload = dict(payload)
        child_payload["mode"] = "single"
        child_payload["origin"] = origin
        child_payload["destination"] = destination
        child_payload["run_name"] = f"{payload['run_name']}_od_{origin}_{destination}"
        child_output = dict(output)
        child_output["result_path"] = child_result_path.as_posix()
        child_output.setdefault("log_dir", output.get("log_dir", "GE_DDRL_R/artifacts/logs"))
        child_payload["output"] = child_output
        child_result = run_single(child_payload)
        records.append(child_result)

        timing = dict(child_result.get("timing") or {})
        total_setup_time_s += float(timing.get("setup_time_s", 0.0) or 0.0)
        total_offline_time_s += float(timing.get("offline_time_s", 0.0) or 0.0)
        total_online_time_s += float(timing.get("online_time_s", 0.0) or 0.0)
        total_train_time_s += float(timing.get("train_time_s", 0.0) or 0.0)
        total_decision_time_s += float(timing.get("decision_time_s", 0.0) or 0.0)
        total_sample_count += int(child_result.get("sample_count", 0) or 0)

    batch_wall_time_s = perf_counter() - batch_start
    metric_values = [float(record["metric_value"]) for record in records]
    mean_metric_value = float(sum(metric_values) / len(metric_values)) if metric_values else 0.0
    batch_result: dict[str, Any] = {
        "schema_version": "ge_ddrl_r.v2",
        "algorithm": str(payload.get("algorithm", "GE-DDRL")),
        "mode": "batch",
        "run_name": str(payload["run_name"]),
        "scenario": str(payload.get("scenario_name", "unknown")),
        "seed": int(payload.get("seed", 0)),
        "rsp_parameter": float(payload.get("rsp_parameter", 1.0)),
        "dataset_mode": str(payload.get("dataset_mode", "unknown")),
        "metric_name": "empirical_sota_at_T",
        "metric_value": mean_metric_value,
        "primary_metric_name": "empirical_sota_at_T",
        "primary_metric_value": mean_metric_value,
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
        "empirical_sota_at_T": mean_metric_value,
        "empirical_mean_std_objective": None,
        "record_count": len(records),
        "od_pair_count": len(records),
        "sample_count": int(total_sample_count),
        "evaluation_contract": "shared_eval_aggregate_of_single_training_core_runs",
        "time_contract": "batch_wall_time_with_child_time_sums",
        "status": "completed",
        "summary": {
            "metric_name": "empirical_sota_at_T",
            "mean_metric_value": mean_metric_value,
            "std_metric_value": _metric_std(metric_values),
            "od_pair_count": len(records),
            "total_sample_count": int(total_sample_count),
        },
        "timing": {
            "setup_time_s": float(total_setup_time_s),
            "offline_time_s": float(total_offline_time_s),
            "online_time_s": float(total_online_time_s),
            "train_time_s": float(total_train_time_s),
            "decision_time_s": float(total_decision_time_s),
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
        "project_specific_metric_value": (
            float(
                sum(float(record["project_specific_metric_value"]) for record in records if record.get("project_specific_metric_value") is not None)
                / len([record for record in records if record.get("project_specific_metric_value") is not None])
            )
            if any(record.get("project_specific_metric_value") is not None for record in records)
            else None
        ),
    }

    _attach_benchmark_report(
        batch_result,
        benchmark=payload.get("benchmark") if isinstance(payload.get("benchmark"), Mapping) else None,
        result_path=batch_result_path,
        log_path=logger.log_path.as_posix(),
    )
    _write_json(batch_result_path, batch_result)
    logger.log(
        "run_done",
        result_path=batch_result_path.as_posix(),
        metric_name=batch_result["metric_name"],
        metric_value=batch_result["metric_value"],
        total_time_s=batch_result["timing"]["total_time_s"],
    )
    return batch_result


def run_matrix(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_matrix_config(config) if not isinstance(config, Mapping) else dict(config)
    output = dict(payload.get("output") or {})
    result_path = _resolve_result_path(output, "GE_DDRL_R/artifacts/official/ge_ddrl_matrix/result.json")
    logger = create_run_logger(str(payload["matrix_name"]), "matrix", output)
    logger.log(
        "run_start",
        algorithm="GE-DDRL",
        mode="matrix",
        matrix_name=payload["matrix_name"],
        config_path=payload.get("config_path"),
    )

    rows: list[dict[str, Any]] = []
    child_benchmark_rows: list[dict[str, Any]] = []
    for run_path in payload["run_paths"]:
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

    matrix_result: dict[str, Any] = {
        "schema_version": "ge_ddrl_r.v2",
        "algorithm": "GE-DDRL",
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
        "benchmark_rows": child_benchmark_rows,
        "native_metrics": {
            "child_benchmark_rows": child_benchmark_rows,
        },
    }
    _write_matrix_benchmark_report(
        matrix_result,
        benchmark=payload.get("benchmark") if isinstance(payload.get("benchmark"), Mapping) else None,
        result_path=result_path,
        log_path=logger.log_path.as_posix(),
    )
    _write_json(result_path, matrix_result)
    logger.log("run_done", result_path=result_path.as_posix(), row_count=len(rows))
    return matrix_result
