from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
from typing import Any, Mapping, Union

import torch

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


def _mean_optional(values: list[float]) -> float | None:
    if not values:
        return None
    return float(sum(values) / len(values))


def _record_float_mean(records: list[Mapping[str, object]], key: str) -> float | None:
    values = [float(record[key]) for record in records if record.get(key) is not None]
    return _mean_optional(values)


def _record_success_std(records: list[Mapping[str, object]]) -> float:
    return _metric_std([float(record["success_rate"]) for record in records]) if records else 0.0


def _summarize_record_split(records: list[Mapping[str, object]], *, metric_name: str) -> dict[str, Any]:
    metric_values = [float(record["success_rate"]) for record in records]
    return {
        "metric_name": metric_name,
        "mean_metric_value": _mean_optional(metric_values),
        "std_metric_value": _metric_std(metric_values) if metric_values else 0.0,
        "record_count": len(records),
        "empirical_mean": _record_float_mean(records, "empirical_mean_time"),
        "empirical_std": _record_float_mean(records, "empirical_std_time"),
        "empirical_t_alpha": _record_float_mean(records, "empirical_t_alpha"),
    }


def _with_record_split(records: list[dict[str, Any]], split: str) -> list[dict[str, Any]]:
    enriched: list[dict[str, Any]] = []
    for record in records:
        updated = dict(record)
        updated["record_split"] = split
        enriched.append(updated)
    return enriched


def _extract_origin_list(od_pairs: object) -> tuple[int, ...]:
    if not isinstance(od_pairs, list) or not od_pairs:
        return ()
    return tuple(int(pair[0]) for pair in od_pairs)


def _extract_unique_destination(od_pairs: object) -> int:
    if not isinstance(od_pairs, list) or not od_pairs:
        raise ValueError("od_pairs must be a non-empty list")
    destinations = {int(pair[1]) for pair in od_pairs}
    if len(destinations) != 1:
        raise ValueError(f"GE_DDRL_R maintained batch path requires one shared destination, got {sorted(destinations)}")
    return int(next(iter(destinations)))


def _run_grouped_batch(
    *,
    payload: dict[str, Any],
    logger,
    batch_result_path: Path,
    requested_device: str,
    resolved_device: str,
    online_eval_device_requested: str,
    online_eval_device_resolved: str,
) -> dict[str, Any]:
    od_groups = list(payload.get("od_groups") or [])
    if not od_groups:
        raise ValueError("grouped batch path requires non-empty od_groups")

    batch_start = perf_counter()
    setup_start = perf_counter()
    network = load_network_data(
        network_path=str(payload.get("network_path", "")),
        dataset_mode=str(payload.get("dataset_mode", "")),
        rsp_parameter=float(payload.get("rsp_parameter", 1.0)),
    )
    setup_time_s = perf_counter() - setup_start
    logger.log(
        "setup_done",
        network_path=network.network_path,
        node_count=network.node_count,
        edge_count=network.edge_count,
        dataset_mode=payload.get("dataset_mode"),
        setup_time_s=setup_time_s,
    )

    records: list[dict[str, Any]] = []
    train_eval_records: list[dict[str, Any]] = []
    eval_records: list[dict[str, Any]] = []
    group_summaries: list[dict[str, Any]] = []
    training_losses: list[float] = []
    total_train_time_s = 0.0
    total_decision_time_s = 0.0
    total_supplementary_time_s = 0.0

    for group_index, group in enumerate(od_groups, start=1):
        group_name = str(group["group_name"])
        train_od_pairs = [list(pair) for pair in group["train_od_pairs"]]
        eval_od_pairs = [list(pair) for pair in group["eval_od_pairs"]]
        destination = int(group["destination"])
        group_seed = int(payload.get("seed", 0)) + group_index * 1000
        logger.log(
            "group_start",
            group_index=group_index,
            group_count=len(od_groups),
            group_name=group_name,
            destination=destination,
            train_od_count=len(train_od_pairs),
            eval_od_count=len(eval_od_pairs),
            train_ods_ref=group.get("train_ods_ref"),
            eval_ods_ref=group.get("eval_ods_ref"),
            seed=group_seed,
        )
        training_result = run_training_core(
            network=network,
            origin=None,
            destination=destination,
            rsp_type=str(payload.get("rsp_type", "LET")),
            rsp_parameter=float(payload.get("rsp_parameter", 1.0)),
            seed=group_seed,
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
            device=resolved_device,
            online_eval_device=online_eval_device_resolved,
            train_origins=_extract_origin_list(train_od_pairs),
            eval_origins=_extract_origin_list(eval_od_pairs),
            supplementary_eval_origins=(),
            include_train_eval=True,
            logger=logger,
        )
        group_train_records = _with_record_split([dict(record) for record in training_result.train_eval_records], "train")
        group_eval_records = _with_record_split([dict(record) for record in training_result.primary_eval_records], "eval")
        group_records = group_train_records + group_eval_records
        for record in group_records:
            record["group_name"] = group_name
            record["group_index"] = group_index
            record["group_seed"] = group_seed
            record["group_train_ods_ref"] = group.get("train_ods_ref")
            record["group_eval_ods_ref"] = group.get("eval_ods_ref")
        records.extend(group_records)
        train_eval_records.extend(group_train_records)
        eval_records.extend(group_eval_records)
        total_train_time_s += float(training_result.train_time_s)
        total_decision_time_s += float(training_result.decision_time_s)
        total_supplementary_time_s += float(training_result.supplementary_unseen_eval_time_s)
        training_last_loss = training_result.training_meta.get("training_last_loss")
        if training_last_loss is not None:
            training_losses.append(float(training_last_loss))
        group_summary = {
            "group_name": group_name,
            "group_index": group_index,
            "destination": destination,
            "train_ods_ref": group.get("train_ods_ref"),
            "eval_ods_ref": group.get("eval_ods_ref"),
            "seed": group_seed,
            "train_od_count": len(train_od_pairs),
            "eval_od_count": len(eval_od_pairs),
            "record_count": len(group_records),
            "od_pair_count": len(group_records),
            "metric_name": "empirical_sota_at_T",
            "metric_value": _mean_optional([float(record["success_rate"]) for record in group_records]),
            "metric_std": _record_success_std(group_records),
            "train_eval_summary": _summarize_record_split(group_train_records, metric_name="empirical_sota_at_T_train_ods"),
            "eval_summary": _summarize_record_split(group_eval_records, metric_name="empirical_sota_at_T_eval_ods"),
            "training_meta": dict(training_result.training_meta),
        }
        group_summaries.append(group_summary)
        logger.log(
            "group_done",
            group_index=group_index,
            group_count=len(od_groups),
            group_name=group_name,
            destination=destination,
            metric_value=group_summary["metric_value"],
            record_count=len(group_records),
            train_time_s=training_result.train_time_s,
            decision_time_s=training_result.decision_time_s,
        )

    metric_values = [float(record["success_rate"]) for record in records]
    batch_wall_time_s = perf_counter() - batch_start
    metric_value = _mean_optional(metric_values) or 0.0
    train_eval_summary = _summarize_record_split(train_eval_records, metric_name="empirical_sota_at_T_train_ods")
    eval_summary = _summarize_record_split(eval_records, metric_name="empirical_sota_at_T_eval_ods")
    batch_result: dict[str, Any] = {
        "schema_version": "ge_ddrl_r.v2",
        "algorithm": str(payload.get("algorithm", "GE-DDRL")),
        "mode": "batch",
        "run_name": str(payload["run_name"]),
        "scenario": str(payload.get("scenario_name", "unknown")),
        "seed": int(payload.get("seed", 0)),
        "requested_device": requested_device,
        "resolved_device": resolved_device,
        "training_device_requested": requested_device,
        "training_device_resolved": resolved_device,
        "online_eval_device_requested": online_eval_device_requested,
        "online_eval_device_resolved": online_eval_device_resolved,
        "rsp_parameter": float(payload.get("rsp_parameter", 1.0)),
        "dataset_mode": str(payload.get("dataset_mode", "unknown")),
        "train_ods_ref": payload.get("train_ods_ref"),
        "eval_ods_ref": payload.get("eval_ods_ref"),
        "od_group_count": len(od_groups),
        "train_od_count": sum(len(group["train_od_pairs"]) for group in od_groups),
        "eval_od_count": sum(len(group["eval_od_pairs"]) for group in od_groups),
        "metric_name": "empirical_sota_at_T",
        "metric_value": metric_value,
        "primary_metric_name": "empirical_sota_at_T",
        "primary_metric_value": metric_value,
        "empirical_mean": _record_float_mean(records, "empirical_mean_time"),
        "empirical_std": _record_float_mean(records, "empirical_std_time"),
        "empirical_t_alpha": _record_float_mean(records, "empirical_t_alpha"),
        "empirical_sota_at_T": metric_value,
        "empirical_mean_std_objective": None,
        "record_count": len(records),
        "od_pair_count": len(records),
        "sample_count": int(sum(int(record.get("sample_count", 0)) for record in records)),
        "train_eval_records": train_eval_records,
        "eval_records": eval_records,
        "train_eval_summary": train_eval_summary,
        "eval_summary": eval_summary,
        "supplementary_unseen_eval_ods_ref": None,
        "supplementary_unseen_od_count": 0,
        "supplementary_unseen_metric_name": None,
        "supplementary_unseen_metric_value": None,
        "supplementary_unseen_metric_std": None,
        "supplementary_unseen_evaluation_contract": None,
        "evaluation_contract": "grouped_shared_destination_multi_model_eval_on_train_and_disjoint_eval_ods",
        "time_contract": "grouped_shared_training_plus_eval_wall_time",
        "device_note": "after_load_eval_uses_online_eval_device",
        "status": "completed",
        "summary": {
            "metric_name": "empirical_sota_at_T",
            "mean_metric_value": metric_value,
            "std_metric_value": _metric_std(metric_values),
            "od_pair_count": len(records),
            "total_sample_count": int(sum(int(record.get("sample_count", 0)) for record in records)),
            "group_count": len(od_groups),
            "train_eval_summary": train_eval_summary,
            "eval_summary": eval_summary,
        },
        "timing": {
            "setup_time_s": float(setup_time_s),
            "offline_time_s": float(setup_time_s + total_train_time_s),
            "online_time_s": float(total_decision_time_s),
            "train_time_s": float(total_train_time_s),
            "decision_time_s": float(total_decision_time_s),
            "cpu_after_load_eval_time_s": float(total_decision_time_s) if online_eval_device_resolved == "cpu" else None,
            "supplementary_unseen_eval_time_s": None,
            "total_time_s": float(batch_wall_time_s),
        },
        "config_path": str(payload.get("config_path", "")),
        "result_path": batch_result_path.as_posix(),
        "log_path": logger.log_path.as_posix(),
        "records": records,
        "native_metrics": {
            "od_groups": group_summaries,
            "train_eval_records": train_eval_records,
            "eval_records": eval_records,
            "paper_supports_unseen_destination": True,
            "reproduction_supports_unseen_destination": True,
            "comparison_view_note": "Universal method reported on the shared on-time view without changing its primary task family.",
            "supplementary_unseen_records": [],
            "supplementary_unseen_eval_ods_ref": None,
        },
        "project_specific_metric_value": _mean_optional(training_losses),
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


def _resolve_device(requested_device: object) -> str:
    device = str(requested_device or "auto").strip().lower()
    if device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if device.startswith("cuda") and not torch.cuda.is_available():
        return "cpu"
    return device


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
            "requested_device": result.get("requested_device"),
            "resolved_device": result.get("resolved_device"),
            "training_device_requested": result.get("training_device_requested", result.get("requested_device")),
            "training_device_resolved": result.get("training_device_resolved", result.get("resolved_device")),
            "online_eval_device_requested": result.get("online_eval_device_requested"),
            "online_eval_device_resolved": result.get("online_eval_device_resolved"),
            "setup_time_s": timing.get("setup_time_s"),
            "offline_time_s": timing.get("offline_time_s"),
            "online_time_s": timing.get("online_time_s"),
            "train_time_s": timing.get("train_time_s"),
            "decision_time_s": timing.get("decision_time_s"),
            "cpu_after_load_eval_time_s": timing.get("cpu_after_load_eval_time_s"),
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
            "device_note": result.get("device_note"),
            "supplementary_unseen_eval_ods_ref": result.get("supplementary_unseen_eval_ods_ref"),
            "supplementary_unseen_od_count": result.get("supplementary_unseen_od_count"),
            "supplementary_unseen_metric_name": result.get("supplementary_unseen_metric_name"),
            "supplementary_unseen_metric_value": result.get("supplementary_unseen_metric_value"),
            "supplementary_unseen_metric_std": result.get("supplementary_unseen_metric_std"),
            "supplementary_unseen_evaluation_contract": result.get("supplementary_unseen_evaluation_contract"),
            "supplementary_unseen_eval_time_s": timing.get("supplementary_unseen_eval_time_s"),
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
            "supplementary_unseen_records": result.get("supplementary_unseen_records"),
            "supplementary_unseen_eval_ods_ref": result.get("supplementary_unseen_eval_ods_ref"),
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
    requested_device = str(payload.get("device", "auto"))
    resolved_device = _resolve_device(requested_device)
    online_eval_device_requested = str(payload.get("online_eval_device", "cpu"))
    online_eval_device_resolved = _resolve_device(online_eval_device_requested)
    with create_run_logger(str(payload["run_name"]), "single", output) as logger:
        logger.log(
            "run_start",
            algorithm="GE-DDRL",
            mode="single",
            run_name=payload["run_name"],
            config_path=payload.get("config_path"),
            origin=payload.get("origin"),
            destination=payload.get("destination"),
            rsp_parameter=payload.get("rsp_parameter"),
            requested_device=requested_device,
            resolved_device=resolved_device,
            online_eval_device_requested=online_eval_device_requested,
            online_eval_device_resolved=online_eval_device_resolved,
        )
        logger.log(
            "setup",
            seed=payload.get("seed"),
            episodes=payload.get("episodes"),
            train_episodes=payload.get("train_episodes"),
            embedding_dim=payload.get("embedding_dim"),
            batch_size=payload.get("batch_size"),
            layer_size=payload.get("layer_size"),
            buffer_size=payload.get("buffer_size"),
            learning_rate=payload.get("learning_rate"),
            tau=payload.get("tau"),
            gamma=payload.get("gamma"),
            n_step=payload.get("n_step"),
            num_quantiles=payload.get("num_quantiles"),
            embedding_num_walks=payload.get("embedding_num_walks"),
            embedding_walk_length=payload.get("embedding_walk_length"),
            epsilon_episodes=payload.get("epsilon_episodes"),
            min_epsilon=payload.get("min_epsilon"),
            log_path=logger.log_path,
        )

        setup_start = perf_counter()
        network = load_network_data(
            network_path=str(payload.get("network_path", "")),
            dataset_mode=str(payload.get("dataset_mode", "")),
            rsp_parameter=float(payload.get("rsp_parameter", 1.0)),
        )
        setup_time_s = perf_counter() - setup_start
        logger.log(
            "setup_done",
            network_path=network.network_path,
            node_count=network.node_count,
            edge_count=network.edge_count,
            dataset_mode=payload.get("dataset_mode"),
            setup_time_s=setup_time_s,
        )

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
            device=resolved_device,
            online_eval_device=online_eval_device_resolved,
            train_origins=_extract_origin_list(payload.get("train_od_pairs")) or ((int(payload.get("origin", 0))),),
            eval_origins=_extract_origin_list(payload.get("eval_od_pairs")) or ((int(payload.get("origin", 0))),),
            supplementary_eval_origins=tuple(
                int(od_pair[0])
                for od_pair in (payload.get("supplementary_unseen_eval_od_pairs") or [])
                if int(od_pair[1]) == int(payload.get("destination", 0))
            ),
            logger=logger,
        )
        timing = _standardize_timing(
            setup_time_s=setup_time_s,
            train_time_s=training_result.train_time_s,
            decision_time_s=training_result.decision_time_s,
        )
        timing["cpu_after_load_eval_time_s"] = (
            float(training_result.decision_time_s) if training_result.online_eval_device_resolved == "cpu" else None
        )
        timing["supplementary_unseen_eval_time_s"] = (
            float(training_result.supplementary_unseen_eval_time_s)
            if training_result.supplementary_unseen_metric_value is not None
            else None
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
            "requested_device": requested_device,
            "resolved_device": training_result.training_device_resolved,
            "training_device_requested": requested_device,
            "training_device_resolved": training_result.training_device_resolved,
            "online_eval_device_requested": online_eval_device_requested,
            "online_eval_device_resolved": training_result.online_eval_device_resolved,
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
            "train_ods_ref": payload.get("train_ods_ref"),
            "eval_ods_ref": payload.get("eval_ods_ref"),
            "train_od_count": len(payload.get("train_od_pairs") or []),
            "eval_od_count": len(payload.get("eval_od_pairs") or []),
            "origin_selection_mode": str(training_result.origin_selection_mode),
            "candidate_origin_count": int(training_result.candidate_origin_count),
            "policy_backend": str(training_result.policy_backend),
            "decision_step_count": int(training_result.decision_step_count),
            "embedding_backend": training_result.embedding_backend,
            "train_episodes": int(payload.get("train_episodes", 10)),
            "supplementary_unseen_eval_ods_ref": payload.get("supplementary_unseen_eval_ods_ref"),
            "supplementary_unseen_od_count": len(training_result.supplementary_unseen_eval_records),
            "supplementary_unseen_metric_name": (
                "empirical_sota_at_T_unseen_ods" if training_result.supplementary_unseen_metric_value is not None else None
            ),
            "supplementary_unseen_metric_value": training_result.supplementary_unseen_metric_value,
            "supplementary_unseen_metric_std": (
                _metric_std([float(record["success_rate"]) for record in training_result.supplementary_unseen_eval_records])
                if training_result.supplementary_unseen_eval_records
                else None
            ),
            "supplementary_unseen_evaluation_contract": (
                "loaded_policy_eval_on_unseen_ods_same_destination" if training_result.supplementary_unseen_metric_value is not None else None
            ),
            "planned_mean_time": float(training_result.planned_mean_time),
            "time_budget": float(training_result.time_budget),
            "selected_path_nodes": list(training_result.selected_path_nodes),
            "selected_edge_ids": list(training_result.selected_edge_ids),
            "network_node_count": int(network.node_count),
            "network_edge_count": int(network.edge_count),
            "network_path": str(network.network_path),
            "evaluation_contract": "on_time_arrival_probability_under_rsp_budget",
            "time_contract": "setup_plus_training_plus_decision",
            "device_note": "after_load_eval_uses_online_eval_device",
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
            "records": [dict(record) for record in training_result.primary_eval_records],
            "supplementary_unseen_records": [dict(record) for record in training_result.supplementary_unseen_eval_records],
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
            "result",
            metric_name=result["metric_name"],
            metric_value=result["metric_value"],
            empirical_mean=result["empirical_mean"],
            empirical_std=result["empirical_std"],
            sample_count=result["sample_count"],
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


def run_batch(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "batch":
        raise ValueError("run_batch requires mode=batch")

    output = dict(payload.get("output") or {})
    batch_result_path = _resolve_result_path(output, "GE_DDRL_R/artifacts/official/ge_ddrl_batch/result.json")
    requested_device = str(payload.get("device", "auto"))
    resolved_device = _resolve_device(requested_device)
    online_eval_device_requested = str(payload.get("online_eval_device", "cpu"))
    online_eval_device_resolved = _resolve_device(online_eval_device_requested)
    od_groups = list(payload.get("od_groups") or [])
    if od_groups:
        with create_run_logger(str(payload["run_name"]), "batch", output) as logger:
            logger.log(
                "run_start",
                algorithm="GE-DDRL",
                mode="batch",
                run_name=payload["run_name"],
                config_path=payload.get("config_path"),
                od_group_count=len(od_groups),
                train_od_count=sum(len(group["train_od_pairs"]) for group in od_groups),
                eval_od_count=sum(len(group["eval_od_pairs"]) for group in od_groups),
                requested_device=requested_device,
                resolved_device=resolved_device,
                online_eval_device_requested=online_eval_device_requested,
                online_eval_device_resolved=online_eval_device_resolved,
            )
            logger.log(
                "setup",
                seed=payload.get("seed"),
                episodes=payload.get("episodes"),
                train_episodes=payload.get("train_episodes"),
                embedding_dim=payload.get("embedding_dim"),
                batch_size=payload.get("batch_size"),
                layer_size=payload.get("layer_size"),
                buffer_size=payload.get("buffer_size"),
                learning_rate=payload.get("learning_rate"),
                tau=payload.get("tau"),
                gamma=payload.get("gamma"),
                n_step=payload.get("n_step"),
                num_quantiles=payload.get("num_quantiles"),
                embedding_num_walks=payload.get("embedding_num_walks"),
                embedding_walk_length=payload.get("embedding_walk_length"),
                epsilon_episodes=payload.get("epsilon_episodes"),
                min_epsilon=payload.get("min_epsilon"),
                grouped_destinations=[int(group["destination"]) for group in od_groups],
                log_path=logger.log_path,
            )
            return _run_grouped_batch(
                payload=payload,
                logger=logger,
                batch_result_path=batch_result_path,
                requested_device=requested_device,
                resolved_device=resolved_device,
                online_eval_device_requested=online_eval_device_requested,
                online_eval_device_resolved=online_eval_device_resolved,
            )
    train_od_pairs = list(payload.get("train_od_pairs") or [])
    eval_od_pairs = list(payload.get("eval_od_pairs") or [])
    if not train_od_pairs:
        raise ValueError("GE_DDRL_R batch run requires non-empty train_od_pairs")
    if not eval_od_pairs:
        raise ValueError("GE_DDRL_R batch run requires non-empty eval_od_pairs")

    destination = _extract_unique_destination(train_od_pairs)
    if _extract_unique_destination(eval_od_pairs) != destination:
        raise ValueError("GE_DDRL_R maintained batch path requires train/eval ODs to share the same destination")
    with create_run_logger(str(payload["run_name"]), "batch", output) as logger:
        logger.log(
            "run_start",
            algorithm="GE-DDRL",
            mode="batch",
            run_name=payload["run_name"],
            config_path=payload.get("config_path"),
            train_od_count=len(train_od_pairs),
            eval_od_count=len(eval_od_pairs),
            requested_device=requested_device,
            resolved_device=resolved_device,
            online_eval_device_requested=online_eval_device_requested,
            online_eval_device_resolved=online_eval_device_resolved,
        )
        logger.log(
            "setup",
            seed=payload.get("seed"),
            episodes=payload.get("episodes"),
            train_episodes=payload.get("train_episodes"),
            embedding_dim=payload.get("embedding_dim"),
            batch_size=payload.get("batch_size"),
            layer_size=payload.get("layer_size"),
            buffer_size=payload.get("buffer_size"),
            learning_rate=payload.get("learning_rate"),
            tau=payload.get("tau"),
            gamma=payload.get("gamma"),
            n_step=payload.get("n_step"),
            num_quantiles=payload.get("num_quantiles"),
            embedding_num_walks=payload.get("embedding_num_walks"),
            embedding_walk_length=payload.get("embedding_walk_length"),
            epsilon_episodes=payload.get("epsilon_episodes"),
            min_epsilon=payload.get("min_epsilon"),
            destination=destination,
            log_path=logger.log_path,
        )

        batch_start = perf_counter()
        setup_start = perf_counter()
        network = load_network_data(
            network_path=str(payload.get("network_path", "")),
            dataset_mode=str(payload.get("dataset_mode", "")),
            rsp_parameter=float(payload.get("rsp_parameter", 1.0)),
        )
        setup_time_s = perf_counter() - setup_start
        logger.log(
            "setup_done",
            network_path=network.network_path,
            node_count=network.node_count,
            edge_count=network.edge_count,
            dataset_mode=payload.get("dataset_mode"),
            setup_time_s=setup_time_s,
        )

        training_result = run_training_core(
            network=network,
            origin=None,
            destination=destination,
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
            device=resolved_device,
            online_eval_device=online_eval_device_resolved,
            train_origins=_extract_origin_list(train_od_pairs),
            eval_origins=_extract_origin_list(eval_od_pairs),
            supplementary_eval_origins=tuple(
                int(od_pair[0])
                for od_pair in (payload.get("supplementary_unseen_eval_od_pairs") or [])
                if int(od_pair[1]) == destination
            ),
            include_train_eval=True,
            logger=logger,
        )
        batch_wall_time_s = perf_counter() - batch_start

        train_eval_records = _with_record_split([dict(record) for record in training_result.train_eval_records], "train")
        eval_records = _with_record_split([dict(record) for record in training_result.primary_eval_records], "eval")
        records = train_eval_records + eval_records
        supplementary_unseen_records = [dict(record) for record in training_result.supplementary_unseen_eval_records]
        metric_values = [float(record["success_rate"]) for record in records]
        mean_metric_value = float(sum(metric_values) / len(metric_values)) if metric_values else 0.0
        train_eval_summary = _summarize_record_split(train_eval_records, metric_name="empirical_sota_at_T_train_ods")
        eval_summary = _summarize_record_split(eval_records, metric_name="empirical_sota_at_T_eval_ods")
        evaluation_contract = "shared_destination_single_model_eval_on_train_and_disjoint_eval_ods"
        batch_result: dict[str, Any] = {
            "schema_version": "ge_ddrl_r.v2",
            "algorithm": str(payload.get("algorithm", "GE-DDRL")),
            "mode": "batch",
        "run_name": str(payload["run_name"]),
        "scenario": str(payload.get("scenario_name", "unknown")),
        "seed": int(payload.get("seed", 0)),
        "requested_device": requested_device,
        "resolved_device": resolved_device,
        "training_device_requested": requested_device,
        "training_device_resolved": resolved_device,
        "online_eval_device_requested": online_eval_device_requested,
        "online_eval_device_resolved": online_eval_device_resolved,
        "rsp_parameter": float(payload.get("rsp_parameter", 1.0)),
        "dataset_mode": str(payload.get("dataset_mode", "unknown")),
        "train_ods_ref": payload.get("train_ods_ref"),
        "eval_ods_ref": payload.get("eval_ods_ref"),
        "train_od_count": len(train_od_pairs),
        "eval_od_count": len(eval_od_pairs),
        "metric_name": "empirical_sota_at_T",
        "metric_value": mean_metric_value,
        "primary_metric_name": "empirical_sota_at_T",
        "primary_metric_value": mean_metric_value,
        "empirical_mean": (
            _record_float_mean(records, "empirical_mean_time")
        ),
        "empirical_std": (
            _record_float_mean(records, "empirical_std_time")
        ),
        "empirical_t_alpha": (
            _record_float_mean(records, "empirical_t_alpha")
        ),
        "empirical_sota_at_T": mean_metric_value,
        "empirical_mean_std_objective": None,
        "record_count": len(records),
        "od_pair_count": len(records),
        "sample_count": int(training_result.sample_count),
        "train_eval_records": train_eval_records,
        "eval_records": eval_records,
        "train_eval_summary": train_eval_summary,
        "eval_summary": eval_summary,
        "supplementary_unseen_eval_ods_ref": payload.get("supplementary_unseen_eval_ods_ref"),
        "supplementary_unseen_od_count": len(supplementary_unseen_records),
        "supplementary_unseen_metric_name": (
            "empirical_sota_at_T_unseen_ods" if supplementary_unseen_records else None
        ),
        "supplementary_unseen_metric_value": (
            float(sum(float(record["success_rate"]) for record in supplementary_unseen_records) / len(supplementary_unseen_records))
            if supplementary_unseen_records
            else None
        ),
        "supplementary_unseen_metric_std": (
            _metric_std([float(record["success_rate"]) for record in supplementary_unseen_records])
            if supplementary_unseen_records
            else None
        ),
        "supplementary_unseen_evaluation_contract": (
            "loaded_policy_eval_on_unseen_ods_same_destination" if supplementary_unseen_records else None
        ),
        "evaluation_contract": evaluation_contract,
        "time_contract": "shared_training_plus_eval_wall_time",
        "device_note": "after_load_eval_uses_online_eval_device",
        "status": "completed",
        "summary": {
            "metric_name": "empirical_sota_at_T",
            "mean_metric_value": mean_metric_value,
            "std_metric_value": _metric_std(metric_values),
            "od_pair_count": len(records),
            "total_sample_count": int(training_result.sample_count),
            "train_eval_summary": train_eval_summary,
            "eval_summary": eval_summary,
        },
        "timing": {
            "setup_time_s": float(setup_time_s),
            "offline_time_s": float(setup_time_s + training_result.train_time_s),
            "online_time_s": float(training_result.decision_time_s),
            "train_time_s": float(training_result.train_time_s),
            "decision_time_s": float(training_result.decision_time_s),
            "cpu_after_load_eval_time_s": (
                float(training_result.decision_time_s) if online_eval_device_resolved == "cpu" else None
            ),
            "supplementary_unseen_eval_time_s": (
                float(training_result.supplementary_unseen_eval_time_s) if supplementary_unseen_records else None
            ),
            "total_time_s": float(batch_wall_time_s),
        },
        "config_path": str(payload.get("config_path", "")),
        "result_path": batch_result_path.as_posix(),
        "log_path": logger.log_path.as_posix(),
        "records": records,
        "native_metrics": {
            "training_meta": dict(training_result.training_meta),
            "policy_trace_scores": list(training_result.policy_trace_scores),
            "train_eval_records": train_eval_records,
            "eval_records": eval_records,
            "supplementary_unseen_records": supplementary_unseen_records,
        },
            "project_specific_metric_value": training_result.training_meta.get("training_last_loss"),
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


def run_matrix(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_matrix_config(config) if not isinstance(config, Mapping) else dict(config)
    output = dict(payload.get("output") or {})
    result_path = _resolve_result_path(output, "GE_DDRL_R/artifacts/official/ge_ddrl_matrix/result.json")
    with create_run_logger(str(payload["matrix_name"]), "matrix", output) as logger:
        logger.log(
            "run_start",
            algorithm="GE-DDRL",
            mode="matrix",
            matrix_name=payload["matrix_name"],
            config_path=payload.get("config_path"),
            row_count=len(payload["run_paths"]),
        )

        rows: list[dict[str, Any]] = []
        child_benchmark_rows: list[dict[str, Any]] = []
        for row_index, run_path in enumerate(payload["run_paths"], start=1):
            logger.log("row_start", row_index=row_index, total_rows=len(payload["run_paths"]), run_path=run_path)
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
            logger.log(
                "row_done",
                row_index=row_index,
                total_rows=len(payload["run_paths"]),
                run_name=row_result["run_name"],
                mode=row_result["mode"],
                metric_value=row_result["metric_value"],
            )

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
        logger.log(
            "result_written",
            result_path=result_path.as_posix(),
            benchmark_report_path=matrix_result.get("benchmark_report_path"),
            log_path=logger.log_path,
        )
        logger.log("run_done", result_path=result_path.as_posix(), row_count=len(rows))
        return matrix_result
