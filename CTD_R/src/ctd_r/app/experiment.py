from __future__ import annotations

import json
from pathlib import Path

from ctd_r.algo.td_learning import write_json_summary
from ctd_r.app.config import BatchRunConfig, MatrixRunConfig, load_batch_run_config, load_matrix_run_config
from ctd_r.app.runlog import CheckpointConfig, EarlyStopConfig, ResumeConfig, close_runtime_session, create_runtime_session
from ctd_r.app.runner import (
    SINGLE_PRIMARY_EVALUATION_CONTRACT,
    SINGLE_SUPPLEMENTARY_SUCCESS_EVAL_CONTRACT,
    _resolve_device,
    _benchmark_report_path,
    _empirical_mean_std_objective,
    execute_single_config,
    single_config_from_batch,
)


BATCH_PRIMARY_EVALUATION_CONTRACT = "shared_eval_equal_weight_mean_of_single_od_empirical_mean_plus_zeta_std"
BATCH_SUPPLEMENTARY_SUCCESS_EVAL_CONTRACT = (
    "shared_eval_equal_weight_mean_of_single_od_post_train_success_rate_at_let_path_mean_cost_times_budget_alpha"
)


def run_batch(config: str | Path | BatchRunConfig) -> dict[str, object]:
    resolved_config = config if isinstance(config, BatchRunConfig) else load_batch_run_config(config)
    if resolved_config.batch_kind == "shared_od_benchmark":
        return _run_shared_od_benchmark_batch(resolved_config)
    runtime_session = create_runtime_session(
        mode="batch",
        run_name=resolved_config.run_name,
        output=resolved_config.output,
        checkpoint=resolved_config.checkpoint,
        early_stop=resolved_config.early_stop,
        resume=resolved_config.resume,
    )
    try:
        runtime_session.logger.log(
            "run_start",
            mode="batch",
            run_name=resolved_config.run_name,
            scenario=resolved_config.scenario_name,
            batch_kind=resolved_config.batch_kind,
            sweep_axis=resolved_config.sweep_axis,
            sweep_values=",".join(f"{value:g}" for value in resolved_config.sweep_values),
            output_path=resolved_config.output_path,
        )
        value_results: dict[str, dict[str, object]] = {}
        cross_audit = {
            "axis": resolved_config.sweep_axis,
            "value_order": list(resolved_config.sweep_values),
            "algorithms": {
                algorithm_name: {
                    "final_policy_objective": [],
                    "episodes_to_reference_objective": [],
                    "episodes_to_within_1pct": [],
                }
                for algorithm_name in resolved_config.algorithms
            },
        }
        for index, sweep_value in enumerate(resolved_config.sweep_values):
            value_key = f"{sweep_value:g}"
            if resolved_config.sweep_axis == "zeta":
                run_name = f"{resolved_config.run_name}_zeta_{value_key}"
                seed_offset = 1000 * index
                single_config = single_config_from_batch(
                    resolved_config,
                    run_name=run_name,
                    output_path=resolved_config.output_path,
                    zeta=sweep_value,
                    lambda_variance=None,
                    seed_offset=seed_offset,
                )
            else:
                run_name = f"{resolved_config.run_name}_lambda_var_{value_key.replace('.', 'p')}"
                single_config = single_config_from_batch(
                    resolved_config,
                    run_name=run_name,
                    output_path=resolved_config.output_path,
                    zeta=None,
                    lambda_variance=sweep_value,
                )
            single_summary = execute_single_config(single_config)
            value_results[value_key] = single_summary
            for algorithm_name in resolved_config.algorithms:
                algorithm_summary = single_summary["algorithms"][algorithm_name]
                cross_audit["algorithms"][algorithm_name]["final_policy_objective"].append(
                    algorithm_summary["final_policy_objective"]
                )
                cross_audit["algorithms"][algorithm_name]["episodes_to_reference_objective"].append(
                    algorithm_summary["convergence"]["episodes_to_reference_objective"]
                )
                cross_audit["algorithms"][algorithm_name]["episodes_to_within_1pct"].append(
                    algorithm_summary["convergence"]["episodes_to_within_1pct"]
                )

        summary = {
            "schema_version": "ctd_r.v1",
            "algorithm": "CTD",
            "mode": "batch",
            "run_name": resolved_config.run_name,
            "scenario": resolved_config.scenario_name,
            "batch_kind": resolved_config.batch_kind,
            "od_mode": resolved_config.od_mode,
            "train_ods_ref": resolved_config.train_ods_ref,
            "eval_ods_ref": resolved_config.eval_ods_ref,
            "sweep_axis": resolved_config.sweep_axis,
            "output_path": str(resolved_config.output_path),
            "config": {
                "episodes": resolved_config.episodes,
                "average_runs": resolved_config.average_runs,
                "interval": resolved_config.interval,
                "epsilon": resolved_config.epsilon,
                "alpha": resolved_config.alpha,
                "beta": resolved_config.beta,
                "lambda_mean": resolved_config.lambda_mean,
                "lambda_variance": resolved_config.lambda_variance,
                "zeta": resolved_config.zeta,
                "seed": resolved_config.seed,
                "od_mode": resolved_config.od_mode,
                "train_ods_ref": resolved_config.train_ods_ref,
                "eval_ods_ref": resolved_config.eval_ods_ref,
                "train_ods": [list(item) for item in resolved_config.train_ods],
                "eval_ods": [list(item) for item in resolved_config.eval_ods],
                "origin": resolved_config.origin,
                "destination": resolved_config.destination,
                "network_path": str(resolved_config.network_path) if resolved_config.network_path is not None else None,
                "trips_path": str(resolved_config.trips_path) if resolved_config.trips_path is not None else None,
                "nu": resolved_config.nu,
                "algorithms": list(resolved_config.algorithms),
            },
            "results": value_results,
            "cross_audit": cross_audit,
            "log_path": str(runtime_session.logger.log_path),
        }
        if resolved_config.benchmark.name is not None:
            benchmark_rows: list[dict[str, object]] = []
            for single_summary in value_results.values():
                if isinstance(single_summary, dict):
                    benchmark_rows.extend(list(single_summary.get("benchmark_rows") or []))
            summary["benchmark_name"] = resolved_config.benchmark.name
            summary["benchmark_family"] = resolved_config.benchmark.family
            summary["benchmark_metric_name"] = resolved_config.benchmark.metric_name
            summary["benchmark_rows"] = benchmark_rows
            report_path = _benchmark_report_path(resolved_config.output_path)
            report_path.write_text(
                __import__("json").dumps(
                    {
                        "schema_version": "project_benchmark.v1",
                        "report_kind": "batch",
                        "is_aggregate": True,
                        "project": "CTD_R",
                        "benchmark_name": resolved_config.benchmark.name,
                        "benchmark_family": resolved_config.benchmark.family,
                        "metric_name": resolved_config.benchmark.metric_name,
                        "run_name": resolved_config.run_name,
                        "scenario": resolved_config.scenario_name,
                        "result_path": str(resolved_config.output_path),
                        "log_path": str(runtime_session.logger.log_path),
                        "benchmark_rows": benchmark_rows,
                        "native_metrics": {"cross_audit": cross_audit},
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            summary["benchmark_report_path"] = str(report_path)
        write_json_summary(summary, resolved_config.output_path)
        runtime_session.logger.log("run_done", mode="batch", run_name=resolved_config.run_name, log_path=runtime_session.logger.log_path)
        return summary
    finally:
        close_runtime_session(runtime_session)


def run_matrix(config: str | Path | MatrixRunConfig) -> dict[str, object]:
    resolved_config = config if isinstance(config, MatrixRunConfig) else load_matrix_run_config(config)
    runtime_session = create_runtime_session(
        mode="matrix",
        run_name=resolved_config.matrix_name,
        output=resolved_config.output,
        checkpoint=CheckpointConfig(enabled=False, every_episodes=1, save_latest=False, save_best=False),
        early_stop=EarlyStopConfig(
            enabled=False,
            metric="policy_gap",
            patience_intervals=1,
            min_delta=0.0,
            warmup_episodes=0,
        ),
        resume=ResumeConfig(enabled=False, checkpoint_dir=None),
    )
    try:
        runtime_session.logger.log("run_start", mode="matrix", matrix_name=resolved_config.matrix_name, output_path=resolved_config.output_path)
        rows = []
        benchmark_name: str | None = None
        benchmark_family: str | None = None
        benchmark_metric_name: str | None = None
        benchmark_rows: list[dict[str, object]] = []
        for run_ref in resolved_config.run_refs:
            batch_summary = run_batch(run_ref)
            rows.append(
                {
                    "run_ref": str(run_ref),
                    "run_name": batch_summary["run_name"],
                    "scenario": batch_summary["scenario"],
                    "batch_kind": batch_summary.get("batch_kind"),
                    "od_mode": batch_summary.get("od_mode"),
                    "train_ods_ref": batch_summary.get("train_ods_ref"),
                    "eval_ods_ref": batch_summary.get("eval_ods_ref"),
                    "sweep_axis": batch_summary.get("sweep_axis"),
                    "output_path": batch_summary["output_path"],
                    "log_path": batch_summary["log_path"],
                    "benchmark_report_path": batch_summary.get("benchmark_report_path"),
                }
            )
            benchmark_name = str(batch_summary.get("benchmark_name")) if batch_summary.get("benchmark_name") is not None else benchmark_name
            benchmark_family = str(batch_summary.get("benchmark_family")) if batch_summary.get("benchmark_family") is not None else benchmark_family
            benchmark_metric_name = (
                str(batch_summary.get("benchmark_metric_name"))
                if batch_summary.get("benchmark_metric_name") is not None
                else benchmark_metric_name
            )
            benchmark_rows.extend(list(batch_summary.get("benchmark_rows") or []))
        summary = {
            "schema_version": "ctd_r.v1",
            "algorithm": "CTD",
            "mode": "matrix",
            "matrix_name": resolved_config.matrix_name,
            "rows": rows,
            "log_path": str(runtime_session.logger.log_path),
        }
        if benchmark_name is not None:
            summary["benchmark_name"] = benchmark_name
            summary["benchmark_family"] = benchmark_family
            summary["benchmark_metric_name"] = benchmark_metric_name
            summary["benchmark_rows"] = benchmark_rows
            report_path = _benchmark_report_path(resolved_config.output_path)
            report_path.write_text(
                json.dumps(
                    {
                        "schema_version": "project_benchmark.v1",
                        "report_kind": "matrix",
                        "is_aggregate": True,
                        "project": "CTD_R",
                        "benchmark_name": benchmark_name,
                        "benchmark_family": benchmark_family,
                        "metric_name": benchmark_metric_name,
                        "run_name": resolved_config.matrix_name,
                        "scenario": resolved_config.matrix_name,
                        "result_path": str(resolved_config.output_path),
                        "log_path": str(runtime_session.logger.log_path),
                        "benchmark_rows": benchmark_rows,
                        "native_metrics": {"rows": rows},
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            summary["benchmark_report_path"] = str(report_path)
        write_json_summary(summary, resolved_config.output_path)
        runtime_session.logger.log("run_done", mode="matrix", matrix_name=resolved_config.matrix_name, row_count=len(rows))
        return summary
    finally:
        close_runtime_session(runtime_session)


def _run_shared_od_benchmark_batch(resolved_config: BatchRunConfig) -> dict[str, object]:
    runtime_session = create_runtime_session(
        mode="batch",
        run_name=resolved_config.run_name,
        output=resolved_config.output,
        checkpoint=resolved_config.checkpoint,
        early_stop=resolved_config.early_stop,
        resume=resolved_config.resume,
    )
    try:
        benchmark_pairs = _merge_shared_od_pairs(
            train_ods=resolved_config.train_ods,
            eval_ods=resolved_config.eval_ods,
        )
        if not benchmark_pairs:
            raise ValueError("shared_od_benchmark batch requires at least one shared OD pair")
        runtime_session.logger.log(
            "run_start",
            mode="batch",
            run_name=resolved_config.run_name,
            scenario=resolved_config.scenario_name,
            batch_kind=resolved_config.batch_kind,
            od_pair_count=len(benchmark_pairs),
            train_ods_ref=resolved_config.train_ods_ref,
            eval_ods_ref=resolved_config.eval_ods_ref,
            output_path=resolved_config.output_path,
        )
        requested_device = str(resolved_config.device or "auto")
        resolved_device = _resolve_device(requested_device)
        online_eval_device_requested = str(resolved_config.online_eval_device or "cpu")
        online_eval_device_resolved = _resolve_device(online_eval_device_requested)
        row_root = resolved_config.output_path.parent / "rows"
        pair_results: list[dict[str, object]] = []
        benchmark_child_rows: list[dict[str, object]] = []
        setup_time_total = 0.0
        offline_time_total = 0.0
        online_time_total = 0.0
        train_time_total = 0.0
        decision_time_total = 0.0
        total_time_total = 0.0

        for pair_index, (origin, destination) in enumerate(benchmark_pairs):
            pair_label = f"{int(origin)}_{int(destination)}"
            pair_run_name = f"{resolved_config.run_name}_od_{pair_label}"
            pair_output_path = row_root / pair_label / "result.json"
            runtime_session.logger.log(
                "pair_start",
                pair_index=pair_index,
                origin=int(origin),
                destination=int(destination),
                pair_run_name=pair_run_name,
            )
            single_config = single_config_from_batch(
                resolved_config,
                run_name=pair_run_name,
                output_path=pair_output_path,
                zeta=None,
                lambda_variance=None,
                seed_offset=1000 * pair_index,
                origin=int(origin),
                destination=int(destination),
                od_mode="single",
                train_ods=((
                    int(origin),
                    int(destination),
                ),),
                eval_ods=((
                    int(origin),
                    int(destination),
                ),),
            )
            single_summary = execute_single_config(single_config)
            algorithm_summary = single_summary["algorithms"][resolved_config.algorithms[0]]
            comparison_eval = dict(algorithm_summary.get("comparison_eval") or {})
            timing = dict(single_summary.get("timing") or {})
            child_benchmark_rows = list(single_summary.get("benchmark_rows") or [])
            if len(child_benchmark_rows) != 1:
                raise ValueError("shared_od_benchmark batch expects exactly one benchmark row per child single run")
            child_row = dict(child_benchmark_rows[0])
            metric_value = child_row.get("primary_metric_value", child_row.get("empirical_mean_std_objective"))
            pair_result = {
                "pair_index": pair_index,
                "origin": int(origin),
                "destination": int(destination),
                "run_name": pair_run_name,
                "metric_name": resolved_config.benchmark.metric_name,
                "metric_value": None if metric_value is None else float(metric_value),
                "primary_metric_name": child_row.get("primary_metric_name"),
                "primary_metric_value": None if metric_value is None else float(metric_value),
                "empirical_mean": child_row.get("empirical_mean"),
                "empirical_std": child_row.get("empirical_std"),
                "empirical_sota_at_T": child_row.get("empirical_sota_at_T"),
                "empirical_mean_std_objective": child_row.get("empirical_mean_std_objective"),
                "zeta": child_row.get("zeta", resolved_config.zeta),
                "result_path": str(single_config.output_path),
                "benchmark_report_path": single_summary.get("benchmark_report_path"),
                "setup_time_s": timing.get("setup_time_s"),
                "offline_time_s": timing.get("offline_time_s"),
                "online_time_s": timing.get("online_time_s"),
                "train_time_s": timing.get("train_time_s"),
                "decision_time_s": timing.get("decision_time_s"),
                "total_time_s": timing.get("total_time_s"),
                "dataset_mode": child_row.get("dataset_mode", single_summary.get("dataset_mode")),
                "data_audit": dict(single_summary.get("data_audit") or {}),
                "comparison_eval": comparison_eval,
                "primary_evaluation_contract": child_row.get("primary_evaluation_contract"),
                "supplementary_success_eval_contract": child_row.get("supplementary_success_eval_contract"),
                "algorithm_summary": algorithm_summary,
            }
            pair_results.append(pair_result)
            benchmark_child_rows.extend(child_benchmark_rows)
            setup_time_total += float(timing.get("setup_time_s") or 0.0)
            offline_time_total += float(timing.get("offline_time_s") or 0.0)
            online_time_total += float(timing.get("online_time_s") or 0.0)
            train_time_total += float(timing.get("train_time_s") or 0.0)
            decision_time_total += float(timing.get("decision_time_s") or 0.0)
            total_time_total += float(timing.get("total_time_s") or 0.0)
            runtime_session.logger.log(
                "pair_done",
                pair_index=pair_index,
                origin=int(origin),
                destination=int(destination),
                metric_value=pair_result["metric_value"],
                total_time_s=pair_result["total_time_s"],
            )

        metric_values = [float(result["metric_value"]) for result in pair_results if result["metric_value"] is not None]
        empirical_mean_values = [float(result["empirical_mean"]) for result in pair_results if result.get("empirical_mean") is not None]
        empirical_std_values = [float(result["empirical_std"]) for result in pair_results if result.get("empirical_std") is not None]
        empirical_sota_values = [float(result["empirical_sota_at_T"]) for result in pair_results if result.get("empirical_sota_at_T") is not None]
        if not metric_values:
            raise ValueError("shared_od_benchmark batch produced no comparable metric values")
        dataset_modes = {
            str(result.get("dataset_mode"))
            for result in pair_results
            if result.get("dataset_mode") is not None
        }
        if len(dataset_modes) != 1:
            raise ValueError("shared_od_benchmark batch requires one consistent dataset_mode across child runs")
        dataset_mode = dataset_modes.pop()
        edge_variance_sources = {
            str(result.get("data_audit", {}).get("edge_variance_source"))
            for result in pair_results
            if result.get("data_audit") is not None
        }
        if len(edge_variance_sources) != 1:
            raise ValueError("shared_od_benchmark batch requires one consistent edge_variance_source across child runs")
        edge_variance_source = edge_variance_sources.pop()
        empirical_mean_average = _mean(empirical_mean_values) if empirical_mean_values else None
        empirical_std_average = _mean(empirical_std_values) if empirical_std_values else None
        aggregate_recomputed_mean_std_objective = _empirical_mean_std_objective(
            empirical_mean=empirical_mean_average,
            empirical_std=empirical_std_average,
            zeta=resolved_config.zeta,
        )
        summary_row = {
            "schema_version": "benchmark_row.v1",
            "track": resolved_config.benchmark.name,
            "benchmark_name": resolved_config.benchmark.name,
            "benchmark_family": resolved_config.benchmark.family,
            "environment_name": "uv-py312",
            "track_group": "benchmark",
            "paper_role": "project_report",
            "maturity_level": "project_side",
            "algorithm": resolved_config.algorithms[0],
            "project": "CTD_R",
            "variant": resolved_config.algorithms[0],
            "run_name": resolved_config.run_name,
            "scenario": resolved_config.scenario_name,
            "origin": None,
            "destination": None,
            "zeta": resolved_config.zeta,
            "seed": resolved_config.seed,
            "requested_device": requested_device,
            "resolved_device": resolved_device,
            "training_device_requested": requested_device,
            "training_device_resolved": resolved_device,
            "online_eval_device_requested": online_eval_device_requested,
            "online_eval_device_resolved": online_eval_device_resolved,
            "setup_time_s": setup_time_total,
            "offline_time_s": offline_time_total,
            "online_time_s": online_time_total,
            "train_time_s": train_time_total,
            "decision_time_s": decision_time_total,
            "cpu_after_load_eval_time_s": online_time_total,
            "total_time_s": total_time_total,
            "status": "completed",
            "metric_name": resolved_config.benchmark.metric_name,
            "metric_value": _mean(metric_values),
            "task_family": "Mean-Std",
            "primary_metric_name": resolved_config.benchmark.metric_name,
            "primary_metric_value": _mean(metric_values),
            "empirical_mean": empirical_mean_average,
            "empirical_std": empirical_std_average,
            "empirical_t_alpha": None,
            "empirical_sota_at_T": _mean(empirical_sota_values) if empirical_sota_values else None,
            "empirical_mean_std_objective": _mean(metric_values),
            "prior_knowledge": "samples",
            "output_type": "policy_network",
            "supports_unseen_destination": False,
            "paper_supports_unseen_destination": False,
            "reproduction_supports_unseen_destination": False,
            "supports_dynamic_policy": True,
            "project_specific_metric_name": "episodes_ran",
            "project_specific_metric_value": resolved_config.episodes,
            "metric_std": _std(metric_values),
            "record_count": len(pair_results),
            "od_pair_count": len(benchmark_pairs),
            "episodes_to_within_1pct": None,
            "best_metric": None,
            "episodes_ran": resolved_config.episodes,
            "budget_alpha": resolved_config.comparison_eval.budget_alpha,
            "config_path": str(resolved_config.output_path),
            "dataset_mode": dataset_mode,
            "edge_variance_source": edge_variance_source,
            "mean_std_objective_source": "equal_weight_mean_of_child_empirical_rollout_mean_plus_zeta_std",
            "aggregate_recomputed_mean_std_objective": aggregate_recomputed_mean_std_objective,
            "evaluation_contract": BATCH_PRIMARY_EVALUATION_CONTRACT,
            "primary_evaluation_contract": BATCH_PRIMARY_EVALUATION_CONTRACT,
            "supplementary_success_eval_contract": BATCH_SUPPLEMENTARY_SUCCESS_EVAL_CONTRACT,
            "time_contract": "batch_sum_of_reference_prep_plus_offline_train_plus_online_eval",
            "device_note": "torch_q_table_training_plus_cpu_online_eval",
        }
        summary = {
            "schema_version": "ctd_r.v1",
            "algorithm": "CTD",
            "mode": "batch",
            "batch_kind": resolved_config.batch_kind,
            "run_name": resolved_config.run_name,
            "scenario": resolved_config.scenario_name,
            "od_mode": resolved_config.od_mode,
            "train_ods_ref": resolved_config.train_ods_ref,
            "eval_ods_ref": resolved_config.eval_ods_ref,
            "output_path": str(resolved_config.output_path),
            "config": {
                "episodes": resolved_config.episodes,
                "average_runs": resolved_config.average_runs,
                "interval": resolved_config.interval,
                "epsilon": resolved_config.epsilon,
                "alpha": resolved_config.alpha,
                "beta": resolved_config.beta,
                "lambda_mean": resolved_config.lambda_mean,
                "lambda_variance": resolved_config.lambda_variance,
                "zeta": resolved_config.zeta,
                "seed": resolved_config.seed,
                "od_mode": resolved_config.od_mode,
                "train_ods_ref": resolved_config.train_ods_ref,
                "eval_ods_ref": resolved_config.eval_ods_ref,
                "train_ods": [list(item) for item in resolved_config.train_ods],
                "eval_ods": [list(item) for item in resolved_config.eval_ods],
                "benchmark_ods": [list(item) for item in benchmark_pairs],
                "origin": resolved_config.origin,
                "destination": resolved_config.destination,
                "network_path": str(resolved_config.network_path) if resolved_config.network_path is not None else None,
                "trips_path": str(resolved_config.trips_path) if resolved_config.trips_path is not None else None,
                "nu": resolved_config.nu,
                "algorithms": list(resolved_config.algorithms),
            },
            "record_count": len(pair_results),
            "od_pair_count": len(benchmark_pairs),
            "metric_name": resolved_config.benchmark.metric_name,
            "metric_value": summary_row["metric_value"],
            "metric_std": summary_row["metric_std"],
            "dataset_mode": summary_row["dataset_mode"],
            "data_audit": {
                "edge_variance_source": edge_variance_source,
            },
            "evaluation_contract": summary_row["evaluation_contract"],
            "primary_evaluation_contract": summary_row["primary_evaluation_contract"],
            "supplementary_success_eval_contract": summary_row["supplementary_success_eval_contract"],
            "time_contract": summary_row["time_contract"],
            "aggregate_recomputed_mean_std_objective": aggregate_recomputed_mean_std_objective,
            "requested_device": requested_device,
            "resolved_device": resolved_device,
            "training_device_requested": requested_device,
            "training_device_resolved": resolved_device,
            "online_eval_device_requested": online_eval_device_requested,
            "online_eval_device_resolved": online_eval_device_resolved,
            "device_note": "torch_q_table_training_plus_cpu_online_eval",
            "timing": {
                "setup_time_s": setup_time_total,
                "offline_time_s": offline_time_total,
                "online_time_s": online_time_total,
                "train_time_s": train_time_total,
                "decision_time_s": decision_time_total,
                "cpu_after_load_eval_time_s": online_time_total if online_eval_device_resolved == "cpu" else None,
                "total_time_s": total_time_total,
            },
            "records": pair_results,
            "benchmark_name": resolved_config.benchmark.name,
            "benchmark_family": resolved_config.benchmark.family,
            "benchmark_metric_name": resolved_config.benchmark.metric_name,
            "benchmark_rows": [summary_row],
            "log_path": str(runtime_session.logger.log_path),
        }
        report_path = _benchmark_report_path(resolved_config.output_path)
        report_path.write_text(
            json.dumps(
                {
                    "schema_version": "project_benchmark.v1",
                    "report_kind": "batch",
                    "is_aggregate": True,
                    "project": "CTD_R",
                    "benchmark_name": resolved_config.benchmark.name,
                    "benchmark_family": resolved_config.benchmark.family,
                    "metric_name": resolved_config.benchmark.metric_name,
                    "run_name": resolved_config.run_name,
                    "scenario": resolved_config.scenario_name,
                    "result_path": str(resolved_config.output_path),
                    "log_path": str(runtime_session.logger.log_path),
                    "task_family": "Mean-Std",
                    "primary_metric_name": resolved_config.benchmark.metric_name,
                    "evaluation_contract": summary["evaluation_contract"],
                    "primary_evaluation_contract": summary["primary_evaluation_contract"],
                    "supplementary_success_eval_contract": summary["supplementary_success_eval_contract"],
                    "benchmark_rows": [summary_row],
                    "native_metrics": {
                        "data_audit": summary["data_audit"],
                        "aggregate_recomputed_mean_std_objective": aggregate_recomputed_mean_std_objective,
                        "records": pair_results,
                        "child_benchmark_rows": benchmark_child_rows,
                    },
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        summary["benchmark_report_path"] = str(report_path)
        write_json_summary(summary, resolved_config.output_path)
        runtime_session.logger.log(
            "run_done",
            mode="batch",
            run_name=resolved_config.run_name,
            batch_kind=resolved_config.batch_kind,
            od_pair_count=len(benchmark_pairs),
            metric_value=summary["metric_value"],
            log_path=runtime_session.logger.log_path,
        )
        return summary
    finally:
        close_runtime_session(runtime_session)


def _merge_shared_od_pairs(
    *,
    train_ods: tuple[tuple[int, int], ...],
    eval_ods: tuple[tuple[int, int], ...],
) -> list[tuple[int, int]]:
    merged_pairs: list[tuple[int, int]] = []
    seen_pairs: set[tuple[int, int]] = set()
    for pair in tuple(train_ods) + tuple(eval_ods):
        normalized_pair = (int(pair[0]), int(pair[1]))
        if normalized_pair in seen_pairs:
            continue
        seen_pairs.add(normalized_pair)
        merged_pairs.append(normalized_pair)
    return merged_pairs


def _mean(values: list[float]) -> float:
    return float(sum(values) / len(values))


def _std(values: list[float]) -> float:
    mean_value = _mean(values)
    variance = sum((float(value) - mean_value) ** 2 for value in values) / len(values)
    return float(variance ** 0.5)
