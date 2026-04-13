from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
from typing import Dict, List, Mapping, Union

from gp3_r.algo.gp3 import run_gp3
from gp3_r.app.config import BatchRunConfig, BenchmarkConfig, MatrixRunConfig, PathLike, RuntimeConfig, SingleRunConfig, SourceSpec, load_batch_run_config, load_matrix_run_config, load_scenario_config, load_single_run_config
from gp3_r.app.result_schema import ALGORITHM_NAME, SCHEMA_VERSION
from gp3_r.app.runlog import annotate_runtime_summary, create_runtime_session, load_latest_checkpoint
from gp3_r.eval.io import load_network
from gp3_r.eval.metrics import calculate_metrics, evaluate_path_rollout, summarize_records
from gp3_r.eval.network import format_edge_ids_1based, format_node_ids_1based

PRIMARY_METRIC_NAME = "empirical_mean_std_objective"
TASK_FAMILY = "Mean-Std"
PRIOR_KNOWLEDGE = "covariance"
OUTPUT_TYPE = "a_priori_path"
SUPPORTS_UNSEEN_DESTINATION = False
SUPPORTS_DYNAMIC_POLICY = False
SINGLE_MEAN_STD_OBJECTIVE_SOURCE = "empirical_path_rollout_mean_plus_zeta_std"
BATCH_MEAN_STD_OBJECTIVE_SOURCE = "equal_weight_mean_of_child_empirical_path_rollout_mean_plus_zeta_std"
POOLED_MEAN_STD_OBJECTIVE_SOURCE = "pooled_empirical_path_rollout_mean_plus_zeta_std_audit_only"
SINGLE_EVALUATION_CONTRACT = "single_stage_solve_plus_gaussian_path_rollout_eval"
BATCH_EVALUATION_CONTRACT = "shared_eval_equal_weight_mean_of_single_stage_solve_plus_gaussian_path_rollout_eval"
SINGLE_TIME_CONTRACT = "offline_solve_plus_online_gaussian_rollout_eval"
BATCH_TIME_CONTRACT = "batch_sum_of_offline_solve_plus_online_gaussian_rollout_eval"


def run_single(config: Union[PathLike, SingleRunConfig]) -> Dict[str, object]:
    resolved_config = config if isinstance(config, SingleRunConfig) else load_single_run_config(config)
    runtime = resolved_config.runtime
    with create_runtime_session(
        mode="single",
        run_name=resolved_config.run_name,
        scenario_name=resolved_config.scenario_name,
        output=resolved_config.output,
        checkpoint=runtime.checkpoint,
        resume=runtime.resume,
        name_token=resolved_config.run_name,
    ) as session:
        try:
            session.logger.log(
                "run_start",
                mode=resolved_config.mode,
                scenario=resolved_config.scenario_name,
                origin=resolved_config.origin,
                destination=resolved_config.destination,
                zeta=resolved_config.zeta,
                gap_tolerance=resolved_config.gap_tolerance,
                solver=resolved_config.solver_backend,
            )
            network = load_network(
                dataset_kind=resolved_config.dataset_kind,
                dataset_options=resolved_config.dataset_options,
                origin=resolved_config.origin,
                destination=resolved_config.destination,
                scenario_name=resolved_config.scenario_name,
            )
            session.logger.log(
                "network_loaded",
                dataset_kind=resolved_config.dataset_kind,
                node_count=network.node_count,
                link_count=network.link_count,
                exact_fallback_enabled=network.exact_fallback_allowed,
            )
            initial_state = _load_resume_state(config=resolved_config, session=session)
            run_identity = _single_run_identity(resolved_config)
            solve_started = perf_counter()
            algorithm_result = run_gp3(
                network=network,
                zeta=resolved_config.zeta,
                gap_tolerance=resolved_config.gap_tolerance,
                max_iterations=resolved_config.max_iterations,
                solver_backend=resolved_config.solver_backend,
                progress_callback=_single_progress_callback(session=session, name_token=resolved_config.run_name, run_identity=run_identity),
                initial_state=initial_state,
            )
            solve_time_s = perf_counter() - solve_started
            metrics = calculate_metrics(network=network, path_metrics=algorithm_result["path"], zeta=resolved_config.zeta)
            evaluation_started = perf_counter()
            empirical_eval = evaluate_path_rollout(
                path_metrics=algorithm_result["path"],
                let_cost=float(metrics["let_cost"]),
                zeta=resolved_config.zeta,
                budget_alpha=resolved_config.budget_alpha,
                sample_count=resolved_config.evaluation_samples,
                seed=resolved_config.origin * 100000 + resolved_config.destination,
            )
            evaluation_time_s = perf_counter() - evaluation_started
            result = _build_single_result(
                config=resolved_config,
                network=network,
                algorithm_result=algorithm_result,
                log_path=session.logger.log_path,
                solve_time_s=solve_time_s,
                evaluation_time_s=evaluation_time_s,
                empirical_eval=empirical_eval,
                metrics=metrics,
            )
            annotate_runtime_summary(result, session)
            _attach_benchmark_report(result, config=resolved_config)
            _write_json(result, resolved_config.output_path)
            session.logger.log(
                "run_converged" if result["status"] == "converged" else "run_done",
                status=result["status"],
                objective=result["objective_value"],
                iterations=result["iteration_count"],
                solve_time_s=solve_time_s,
                output_path=resolved_config.output_path,
                log_path=session.logger.log_path,
            )
            return result
        except Exception as exc:
            session.logger.log(
                "run_failed",
                level="error",
                error_type=type(exc).__name__,
                error_message=str(exc),
            )
            raise


def run_batch(config: Union[PathLike, BatchRunConfig]) -> Dict[str, object]:
    resolved_config = config if isinstance(config, BatchRunConfig) else load_batch_run_config(config)
    _assert_non_single_runtime(mode="batch", runtime=resolved_config.runtime)
    with create_runtime_session(
        mode="batch",
        run_name=resolved_config.run_name,
        scenario_name=resolved_config.scenario_name,
        output=resolved_config.output,
        checkpoint=resolved_config.runtime.checkpoint,
        resume=resolved_config.runtime.resume,
        name_token=resolved_config.run_name,
    ) as session:
        try:
            session.logger.log(
                "run_start",
                mode=resolved_config.mode,
                scenario=resolved_config.scenario_name,
                zeta=resolved_config.zeta,
                pair_count=len(resolved_config.od_pairs),
            )
            records: List[Dict[str, object]] = []
            for pair_index, (origin, destination) in enumerate(resolved_config.od_pairs):
                session.logger.log("pair_start", pair_index=pair_index, origin=origin, destination=destination)
                network = load_network(
                    dataset_kind=resolved_config.dataset_kind,
                    dataset_options=resolved_config.dataset_options,
                    origin=origin,
                    destination=destination,
                    scenario_name=resolved_config.scenario_name,
                )
                solve_started = perf_counter()
                algorithm_result = run_gp3(
                    network=network,
                    zeta=resolved_config.zeta,
                    gap_tolerance=resolved_config.gap_tolerance,
                    max_iterations=resolved_config.max_iterations,
                    solver_backend=resolved_config.solver_backend,
                )
                solve_time_s = perf_counter() - solve_started
                metrics = calculate_metrics(network=network, path_metrics=algorithm_result["path"], zeta=resolved_config.zeta)
                evaluation_started = perf_counter()
                empirical_eval = evaluate_path_rollout(
                    path_metrics=algorithm_result["path"],
                    let_cost=float(metrics["let_cost"]),
                    zeta=resolved_config.zeta,
                    budget_alpha=resolved_config.budget_alpha,
                    sample_count=resolved_config.evaluation_samples,
                    seed=pair_index + origin * 100000 + destination,
                )
                evaluation_time_s = perf_counter() - evaluation_started
                record = _build_record(
                    pair_index=pair_index,
                    origin=origin,
                    destination=destination,
                    zeta=resolved_config.zeta,
                    network=network,
                    algorithm_result=algorithm_result,
                    solve_time_s=solve_time_s,
                    evaluation_time_s=evaluation_time_s,
                    empirical_eval=empirical_eval,
                    metrics=metrics,
                    budget_alpha=resolved_config.budget_alpha,
                    evaluation_samples=resolved_config.evaluation_samples,
                    dataset_kind=resolved_config.dataset_kind,
                    dataset_options=resolved_config.dataset_options,
                    source=resolved_config.source,
                    solver_backend=resolved_config.solver_backend,
                )
                records.append(record)
                session.logger.log(
                    "pair_done",
                    pair_index=pair_index,
                    origin=origin,
                    destination=destination,
                    status=record["status"],
                    objective=record["objective_value"],
                    solve_time_s=solve_time_s,
                )
            summary = summarize_records(records)
            offline_time_s = sum(float(record["timing"]["offline_time_s"]) for record in records)
            online_time_s = sum(float(record["timing"]["online_time_s"]) for record in records)
            total_time_s = sum(float(record["timing"]["total_time_s"]) for record in records)
            result = {
                "schema_version": SCHEMA_VERSION,
                "algorithm": ALGORITHM_NAME,
                "mode": "batch",
                "run_name": resolved_config.run_name,
                "scenario": resolved_config.scenario_name,
                "zeta": resolved_config.zeta,
                "budget_alpha": resolved_config.budget_alpha,
                "evaluation_samples": resolved_config.evaluation_samples,
                "gap_tolerance": resolved_config.gap_tolerance,
                "max_iterations": resolved_config.max_iterations,
                "solver_backend": resolved_config.solver_backend,
                "requested_device": records[0].get("requested_device", "cuda" if resolved_config.solver_backend == "cuosqp" else "cpu") if records else ("cuda" if resolved_config.solver_backend == "cuosqp" else "cpu"),
                "solver_backend_resolved": records[0].get("solver_backend_resolved", resolved_config.solver_backend) if records else resolved_config.solver_backend,
                "resolved_device": records[0].get("resolved_device", "cuda" if resolved_config.solver_backend == "cuosqp" else "cpu") if records else ("cuda" if resolved_config.solver_backend == "cuosqp" else "cpu"),
                "dataset_options": dict(resolved_config.dataset_options),
                **_source_payload(resolved_config.source),
                **_comparison_contract_payload(
                    dataset_kind=resolved_config.dataset_kind,
                    dataset_options=resolved_config.dataset_options,
                    source=resolved_config.source,
                    mode="batch",
                ),
                "summary": summary,
                "records": records,
                "record_count": len(records),
                "od_pair_count": len(records),
                "objective_value": summary["mean_objective_value"],
                "competitive_ratio": summary["mean_competitive_ratio"],
                "status": "completed",
                "timing": {
                    "offline_time_s": offline_time_s,
                    "online_time_s": online_time_s,
                    "decision_time_s": online_time_s,
                    "total_time_s": total_time_s,
                },
                "log_path": str(session.logger.log_path),
                "config_paths": dict(resolved_config.config_paths),
                "od_mode": resolved_config.od_mode,
                "train_ods_ref": resolved_config.train_ods_ref,
                "eval_ods_ref": resolved_config.eval_ods_ref,
                "metric_name": PRIMARY_METRIC_NAME,
                "metric_value": summary["mean_empirical_mean_std_objective"],
                "empirical_mean": summary["mean_empirical_mean"],
                "empirical_std": summary["mean_empirical_std"],
                "empirical_mean_std_objective": summary["mean_empirical_mean_std_objective"],
                "empirical_sota_at_T": summary["mean_empirical_sota_at_T"],
                "mean_std_objective_source": BATCH_MEAN_STD_OBJECTIVE_SOURCE,
            }
            annotate_runtime_summary(result, session)
            _attach_benchmark_report(result, config=resolved_config)
            _write_json(result, resolved_config.output_path)
            session.logger.log(
                "run_done",
                status="completed",
                records=len(records),
                output_path=resolved_config.output_path,
                log_path=session.logger.log_path,
            )
            return result
        except Exception as exc:
            session.logger.log("run_failed", level="error", error_type=type(exc).__name__, error_message=str(exc))
            raise


def run_matrix(config: Union[PathLike, MatrixRunConfig]) -> Dict[str, object]:
    resolved_config = config if isinstance(config, MatrixRunConfig) else load_matrix_run_config(config)
    _assert_non_single_runtime(mode="matrix", runtime=resolved_config.runtime)
    with create_runtime_session(
        mode="matrix",
        run_name=resolved_config.matrix_name,
        scenario_name=resolved_config.matrix_name,
        output=resolved_config.output,
        checkpoint=resolved_config.runtime.checkpoint,
        resume=resolved_config.runtime.resume,
        name_token=resolved_config.matrix_name,
    ) as session:
        try:
            session.logger.log(
                "run_start",
                mode=resolved_config.mode,
                matrix_name=resolved_config.matrix_name,
                scenario_count=len(resolved_config.scenario_paths),
                zeta_count=len(resolved_config.zetas),
            )
            rows: List[Dict[str, object]] = []
            benchmark_rows: List[Dict[str, object]] = []
            for scenario_path in resolved_config.scenario_paths:
                scenario = load_scenario_config(scenario_path)
                for zeta in resolved_config.zetas:
                    output_dir = resolved_config.output_root / scenario.name
                    output_path = output_dir / ("%s_zeta_%s.json" % (scenario.name, _format_zeta(zeta)))
                    batch_config = BatchRunConfig(
                        mode="batch",
                        run_name="%s_%s" % (scenario.name, _format_zeta(zeta)),
                        scenario_name=scenario.name,
                        dataset_kind=scenario.dataset_kind,
                        dataset_options=scenario.dataset_options,
                        od_pairs=scenario.od_pairs,
                        zeta=zeta,
                        gap_tolerance=resolved_config.gap_tolerance,
                        max_iterations=resolved_config.max_iterations,
                        solver_backend=resolved_config.solver_backend,
                        budget_alpha=resolved_config.budget_alpha,
                        evaluation_samples=resolved_config.evaluation_samples,
                        output_path=output_path,
                        output=resolved_config.output,
                        runtime=resolved_config.runtime,
                        od_mode=scenario.od_mode,
                        train_ods_ref=scenario.train_ods_ref,
                        eval_ods_ref=scenario.eval_ods_ref,
                        benchmark=resolved_config.benchmark,
                        source=scenario.source,
                        config_paths={
                            "run": resolved_config.config_paths["run"],
                            "scenario": str(scenario_path),
                            "preset": resolved_config.config_paths["preset"],
                        },
                    )
                    batch_result = run_batch(batch_config)
                    benchmark_rows.extend(list(batch_result.get("benchmark_rows") or []))
                    rows.append(
                        {
                            "scenario": scenario.name,
                            "zeta": zeta,
                            "batch_json": str(output_path),
                            "mean_objective_value": batch_result["summary"]["mean_objective_value"],
                            "mean_empirical_mean_std_objective": batch_result["summary"]["mean_empirical_mean_std_objective"],
                            "mean_competitive_ratio": batch_result["summary"]["mean_competitive_ratio"],
                            "mean_iteration_count": batch_result["summary"]["mean_iteration_count"],
                            "record_count": batch_result["summary"]["record_count"],
                            "max_relative_gap": batch_result["summary"]["max_relative_gap"],
                            "source_map_id": scenario.source.map_id,
                            "source_dataset_name": scenario.source.dataset_name,
                            "source_alignment_mode": scenario.source.alignment_mode,
                            "dataset_mode": _infer_dataset_mode(dataset_kind=scenario.dataset_kind, source=scenario.source),
                            "covariance_mode": _infer_covariance_mode(
                                dataset_kind=scenario.dataset_kind,
                                dataset_options=scenario.dataset_options,
                            ),
                            "evaluation_contract": "single_stage_solve_only",
                            "time_contract": "offline_equals_total",
                        }
                    )
                    session.logger.log("matrix_cell_done", scenario=scenario.name, zeta=zeta, batch_json=output_path)
            summary_path = resolved_config.output_root / ("%s_summary.json" % resolved_config.matrix_name)
            result = {
                "schema_version": SCHEMA_VERSION,
                "algorithm": ALGORITHM_NAME,
                "mode": "matrix",
                "matrix_name": resolved_config.matrix_name,
                "output_root": str(resolved_config.output_root),
                "rows": rows,
                "log_path": str(session.logger.log_path),
                "config_paths": dict(resolved_config.config_paths),
            }
            annotate_runtime_summary(result, session)
            _write_json(result, summary_path)
            if resolved_config.benchmark is not None:
                report_path = _benchmark_report_path(summary_path)
                report = {
                    "schema_version": "project_benchmark.v1",
                    "report_kind": "matrix",
                    "is_aggregate": True,
                    "project": "GP3_R",
                    "benchmark_name": resolved_config.benchmark.name,
                    "benchmark_family": resolved_config.benchmark.family,
                    "metric_name": resolved_config.benchmark.metric_name,
                    "task_family": TASK_FAMILY,
                    "primary_metric_name": resolved_config.benchmark.metric_name,
                    "run_name": resolved_config.matrix_name,
                    "scenario": resolved_config.matrix_name,
                    "result_path": str(summary_path),
                    "log_path": str(session.logger.log_path),
                    "evaluation_contract": BATCH_EVALUATION_CONTRACT,
                    "benchmark_rows": benchmark_rows,
                    "native_metrics": {"rows": rows},
                }
                _write_json(report, report_path)
                result["benchmark_name"] = resolved_config.benchmark.name
                result["benchmark_family"] = resolved_config.benchmark.family
                result["benchmark_metric_name"] = resolved_config.benchmark.metric_name
                result["benchmark_rows"] = benchmark_rows
                result["benchmark_report_path"] = str(report_path)
            session.logger.log(
                "run_done",
                status="completed",
                rows=len(rows),
                output_path=summary_path,
                log_path=session.logger.log_path,
            )
            return result
        except Exception as exc:
            session.logger.log("run_failed", level="error", error_type=type(exc).__name__, error_message=str(exc))
            raise


def _load_resume_state(*, config: SingleRunConfig, session) -> Dict[str, object] | None:
    if not config.runtime.resume.enabled:
        return None
    checkpoint_payload = load_latest_checkpoint(
        checkpoint_dir=config.runtime.resume.checkpoint_dir,
        run_name=config.run_name,
        scenario_name=config.scenario_name,
        origin=config.origin,
        destination=config.destination,
        zeta=config.zeta,
        solver_backend=config.solver_backend,
    )
    checkpoint_path = Path(checkpoint_payload["checkpoint_path"])
    session.record_resume_loaded(checkpoint_path)
    algorithm_state = checkpoint_payload.get("algorithm_state")
    if not isinstance(algorithm_state, dict):
        raise ValueError("checkpoint is missing algorithm_state: %s" % checkpoint_path)
    return algorithm_state


def _single_run_identity(config: SingleRunConfig) -> Dict[str, object]:
    return {
        "run_name": config.run_name,
        "scenario_name": config.scenario_name,
        "origin": config.origin,
        "destination": config.destination,
        "zeta": config.zeta,
        "solver_backend": config.solver_backend,
        "dataset_kind": config.dataset_kind,
        "dataset_options": dict(config.dataset_options),
        "source_alignment_mode": config.source.alignment_mode,
        "source_map_id": config.source.map_id,
        "source_dataset_name": config.source.dataset_name,
    }


def _single_progress_callback(*, session, name_token: str, run_identity: Mapping[str, object]):
    def callback(snapshot: Dict[str, object]) -> None:
        event = str(snapshot["event"])
        if event == "let_ready":
            session.logger.log(
                "let_ready",
                zeta=snapshot["zeta"],
                path_edge_ids=snapshot["path_edge_ids"],
                objective=snapshot["path_objective"],
            )
            return
        if event == "variance_path_ready":
            session.logger.log(
                "variance_path_ready",
                zeta=snapshot["zeta"],
                variance_path_edge_ids=snapshot["variance_path_edge_ids"],
                objective=snapshot["variance_path_objective"],
                used_fallback=snapshot["used_fallback"],
            )
            return
        if event == "iteration":
            session.logger.log(
                "iteration",
                iteration=snapshot["iteration_count"],
                candidate_t=snapshot["candidate_t"],
                t_min=snapshot["t_min"],
                t_max=snapshot["t_max"],
                current_gap=snapshot["current_gap"],
                best_objective=snapshot["best_objective"],
                qp_fallback_count=snapshot["qp_fallback_count"],
            )
            if bool(snapshot["used_fallback"]):
                session.logger.log(
                    "qp_fallback",
                    iteration=snapshot["iteration_count"],
                    recovered_path_count=snapshot["recovered_path_count"],
                    qp_fallback_count=snapshot["qp_fallback_count"],
                )
            if session.checkpoint.enabled and int(snapshot["iteration_count"]) % session.checkpoint.every_iterations == 0:
                session.checkpoint_payload(name_token=name_token, snapshot=snapshot, run_identity=run_identity)
            return
        if event == "terminal":
            session.logger.log(
                "run_converged" if snapshot["status"] == "converged" else "run_done",
                status=snapshot["status"],
                iteration_count=snapshot["iteration_count"],
                relative_gap=snapshot.get("relative_gap", snapshot["final_gap"]),
                best_objective=snapshot["best_objective"],
            )
            return
        raise ValueError("unsupported runtime event: %s" % event)

    return callback


def _assert_non_single_runtime(*, mode: str, runtime: RuntimeConfig) -> None:
    if runtime.checkpoint.enabled:
        raise ValueError("%s mode does not support runtime checkpointing" % mode)
    if runtime.resume.enabled:
        raise ValueError("%s mode does not support runtime resume" % mode)


def _build_single_result(
    config: SingleRunConfig,
    network,
    algorithm_result: Mapping[str, object],
    log_path: Path,
    solve_time_s: float,
    evaluation_time_s: float,
    empirical_eval: Mapping[str, object],
    metrics: Mapping[str, object],
) -> Dict[str, object]:
    let_path = algorithm_result["let_path"]
    best_path = algorithm_result["path"]
    variance_path = algorithm_result["variance_path"]
    return {
        "schema_version": SCHEMA_VERSION,
        "algorithm": ALGORITHM_NAME,
        "mode": "single",
        "run_name": config.run_name,
        "scenario": config.scenario_name,
        "origin": config.origin,
        "destination": config.destination,
        "zeta": config.zeta,
        "budget_alpha": config.budget_alpha,
        "evaluation_samples": config.evaluation_samples,
        "gap_tolerance": config.gap_tolerance,
        "max_iterations": config.max_iterations,
        "solver_backend": config.solver_backend,
        "solver_backend_resolved": algorithm_result.get("solver_backend_resolved", config.solver_backend),
        "requested_device": algorithm_result.get("requested_device", "cuda" if config.solver_backend == "cuosqp" else "cpu"),
        "resolved_device": algorithm_result.get("resolved_device", "cuda" if config.solver_backend == "cuosqp" else "cpu"),
        "dataset_options": dict(config.dataset_options),
        **_source_payload(config.source),
        **_comparison_contract_payload(
            dataset_kind=config.dataset_kind,
            dataset_options=config.dataset_options,
            source=config.source,
            mode="single",
        ),
        "od_mode": config.od_mode,
        "train_ods_ref": config.train_ods_ref,
        "eval_ods_ref": config.eval_ods_ref,
        "path_edge_indices": format_edge_ids_1based(best_path),
        "path_node_sequence": format_node_ids_1based(best_path),
        "let_path_edge_indices": format_edge_ids_1based(let_path),
        "let_path_node_sequence": format_node_ids_1based(let_path),
        "variance_path_edge_indices": format_edge_ids_1based(variance_path),
        "mean_cost": metrics["mean_cost"],
        "std_cost": metrics["std_cost"],
        "objective_value": metrics["objective_value"],
        "metric_name": PRIMARY_METRIC_NAME,
        "metric_value": empirical_eval["empirical_mean_std_objective"],
        "empirical_mean": empirical_eval["empirical_mean"],
        "empirical_std": empirical_eval["empirical_std"],
        "empirical_mean_std_objective": empirical_eval["empirical_mean_std_objective"],
        "empirical_sota_at_T": empirical_eval["empirical_sota_at_T"],
        "mean_std_objective_source": SINGLE_MEAN_STD_OBJECTIVE_SOURCE,
        "let_cost": metrics["let_cost"],
        "competitive_ratio": metrics["competitive_ratio"],
        "iteration_count": algorithm_result["iteration_count"],
        "relative_gap": algorithm_result["relative_gap"],
        "status": algorithm_result["status"],
        "qp_fallback_count": algorithm_result["qp_fallback_count"],
        "exact_fallback_enabled": algorithm_result["exact_fallback_enabled"],
        "exact_fallback_used": algorithm_result["exact_fallback_used"],
        "fallback_policy": algorithm_result["fallback_policy"],
        "t_min": algorithm_result["t_min"],
        "t_max": algorithm_result["t_max"],
        "lower_bound_history": algorithm_result["lower_bound_history"],
        "upper_bound_history": algorithm_result["upper_bound_history"],
        "gap_history": algorithm_result["gap_history"],
        "link_count": len(best_path.edge_vector),
        "timing": {
            "solve_time_s": solve_time_s,
            "offline_time_s": solve_time_s,
            "online_time_s": evaluation_time_s,
            "decision_time_s": evaluation_time_s,
            "total_time_s": solve_time_s + evaluation_time_s,
        },
        "log_path": str(log_path),
        "config_paths": dict(config.config_paths),
    }


def _build_record(
    pair_index: int,
    origin: int,
    destination: int,
    zeta: float,
    network,
    algorithm_result: Mapping[str, object],
    solve_time_s: float,
    evaluation_time_s: float,
    empirical_eval: Mapping[str, object],
    metrics: Mapping[str, object],
    budget_alpha: float,
    evaluation_samples: int,
    dataset_kind: str,
    dataset_options: Mapping[str, object],
    source: SourceSpec,
    solver_backend: str,
) -> Dict[str, object]:
    path = algorithm_result["path"]
    return {
        "pair_index": pair_index,
        "origin": origin,
        "destination": destination,
        "zeta": zeta,
        "budget_alpha": budget_alpha,
        "evaluation_samples": evaluation_samples,
        "solver_backend": solver_backend,
        "solver_backend_resolved": algorithm_result.get("solver_backend_resolved", solver_backend),
        "requested_device": algorithm_result.get("requested_device", "cuda" if solver_backend == "cuosqp" else "cpu"),
        "resolved_device": algorithm_result.get("resolved_device", "cuda" if solver_backend == "cuosqp" else "cpu"),
        **_comparison_contract_payload(dataset_kind=dataset_kind, dataset_options=dataset_options, source=source, mode="batch"),
        "path_edge_indices": format_edge_ids_1based(path),
        "path_node_sequence": format_node_ids_1based(path),
        "metric_name": PRIMARY_METRIC_NAME,
        "metric_value": empirical_eval["empirical_mean_std_objective"],
        "mean_cost": metrics["mean_cost"],
        "std_cost": metrics["std_cost"],
        "objective_value": metrics["objective_value"],
        "empirical_mean": empirical_eval["empirical_mean"],
        "empirical_std": empirical_eval["empirical_std"],
        "empirical_mean_std_objective": empirical_eval["empirical_mean_std_objective"],
        "empirical_sota_at_T": empirical_eval["empirical_sota_at_T"],
        "mean_std_objective_source": SINGLE_MEAN_STD_OBJECTIVE_SOURCE,
        "let_cost": metrics["let_cost"],
        "competitive_ratio": metrics["competitive_ratio"],
        "iteration_count": algorithm_result["iteration_count"],
        "relative_gap": algorithm_result["relative_gap"],
        "status": algorithm_result["status"],
        "timing": {
            "solve_time_s": solve_time_s,
            "offline_time_s": solve_time_s,
            "online_time_s": evaluation_time_s,
            "decision_time_s": evaluation_time_s,
            "total_time_s": solve_time_s + evaluation_time_s,
        },
    }


def _benchmark_report_path(output_path: Path) -> Path:
    return output_path.parent / "benchmark_report.json"


def _attach_benchmark_report(result: Dict[str, object], *, config: Union[SingleRunConfig, BatchRunConfig]) -> None:
    if config.benchmark is None:
        return
    report_path = _benchmark_report_path(config.output_path)
    benchmark_rows = _build_benchmark_rows(result=result, benchmark=config.benchmark)
    report = {
        "schema_version": "project_benchmark.v1",
        "report_kind": str(result.get("mode", "single")),
        "is_aggregate": bool(result.get("mode") in {"batch", "matrix"}),
        "project": "GP3_R",
        "benchmark_name": config.benchmark.name,
        "benchmark_family": config.benchmark.family,
        "metric_name": config.benchmark.metric_name,
        "task_family": TASK_FAMILY,
        "primary_metric_name": config.benchmark.metric_name,
        "run_name": result.get("run_name"),
        "scenario": result.get("scenario"),
        "result_path": str(config.output_path),
        "log_path": result.get("log_path"),
        "evaluation_contract": result.get("evaluation_contract"),
        "benchmark_rows": benchmark_rows,
        "native_metrics": _build_native_metrics(result),
    }
    _write_json(report, report_path)
    result["benchmark_name"] = config.benchmark.name
    result["benchmark_family"] = config.benchmark.family
    result["benchmark_metric_name"] = config.benchmark.metric_name
    result["benchmark_rows"] = benchmark_rows
    result["benchmark_report_path"] = str(report_path)


def _build_benchmark_rows(*, result: Mapping[str, object], benchmark: BenchmarkConfig) -> List[Dict[str, object]]:
    timing = dict(result.get("timing") or {})
    summary = dict(result.get("summary") or {})
    is_batch = str(result.get("mode")) == "batch"
    project_specific_name = "max_relative_gap" if is_batch else "relative_gap"
    project_specific_value = summary.get("max_relative_gap") if is_batch else result.get("relative_gap")
    return [
        {
            "schema_version": "benchmark_row.v1",
            "track": benchmark.name,
            "benchmark_name": benchmark.name,
            "benchmark_family": benchmark.family,
            "environment_name": "uv-py312",
            "track_group": "benchmark",
            "paper_role": "project_report",
            "maturity_level": "project_side",
            "algorithm": str(result.get("algorithm", ALGORITHM_NAME)),
            "project": "GP3_R",
            "variant": str(result.get("algorithm", ALGORITHM_NAME)),
            "run_name": result.get("run_name"),
            "scenario": result.get("scenario"),
            "origin": None if is_batch else result.get("origin"),
            "destination": None if is_batch else result.get("destination"),
            "zeta": result.get("zeta"),
            "seed": None,
            "requested_device": result.get("requested_device", "cpu"),
            "resolved_device": result.get("resolved_device", "cpu"),
            "training_device_requested": result.get("requested_device", "cpu"),
            "training_device_resolved": result.get("resolved_device", "cpu"),
            "solver_backend": result.get("solver_backend"),
            "solver_backend_resolved": result.get("solver_backend_resolved", result.get("solver_backend")),
            "setup_time_s": None,
            "offline_time_s": timing.get("offline_time_s"),
            "online_time_s": timing.get("online_time_s"),
            "train_time_s": None,
            "decision_time_s": timing.get("decision_time_s"),
            "total_time_s": timing.get("total_time_s"),
            "status": result.get("status", "completed"),
            "metric_name": benchmark.metric_name,
            "metric_value": result.get("metric_value"),
            "task_family": TASK_FAMILY,
            "primary_metric_name": benchmark.metric_name,
            "primary_metric_value": result.get("metric_value"),
            "empirical_mean": result.get("empirical_mean"),
            "empirical_std": result.get("empirical_std"),
            "empirical_t_alpha": None,
            "empirical_sota_at_T": result.get("empirical_sota_at_T"),
            "empirical_mean_std_objective": result.get("empirical_mean_std_objective"),
            "prior_knowledge": PRIOR_KNOWLEDGE,
            "output_type": OUTPUT_TYPE,
            "supports_unseen_destination": SUPPORTS_UNSEEN_DESTINATION,
            "paper_supports_unseen_destination": SUPPORTS_UNSEEN_DESTINATION,
            "reproduction_supports_unseen_destination": SUPPORTS_UNSEEN_DESTINATION,
            "supports_dynamic_policy": SUPPORTS_DYNAMIC_POLICY,
            "project_specific_metric_name": project_specific_name,
            "project_specific_metric_value": project_specific_value,
            "record_count": summary.get("record_count") if is_batch else None,
            "od_pair_count": summary.get("record_count") if is_batch else None,
            "episodes_to_within_1pct": None,
            "best_metric": None,
            "episodes_ran": result.get("evaluation_samples"),
            "budget_alpha": result.get("budget_alpha"),
            "config_path": result.get("config_paths", {}).get("run") if isinstance(result.get("config_paths"), Mapping) else None,
            "dataset_mode": result.get("dataset_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "mean_std_objective_source": result.get("mean_std_objective_source"),
            "time_contract": result.get("time_contract"),
            "metric_std": summary.get("std_empirical_mean_std_objective") if is_batch else None,
        }
    ]


def _build_native_metrics(result: Mapping[str, object]) -> Dict[str, object]:
    native_metrics: Dict[str, object] = {
        "objective_value": result.get("objective_value"),
        "competitive_ratio": result.get("competitive_ratio"),
        "let_cost": result.get("let_cost"),
    }
    if result.get("mode") == "batch":
        native_metrics["summary"] = result.get("summary")
        native_metrics["records"] = result.get("records")
    else:
        native_metrics["single_run"] = {
            "relative_gap": result.get("relative_gap"),
            "iteration_count": result.get("iteration_count"),
            "qp_fallback_count": result.get("qp_fallback_count"),
        }
    return native_metrics


def _write_json(payload: Mapping[str, object], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _format_zeta(zeta: float) -> str:
    return ("%g" % zeta).replace(".", "p")


def _source_payload(source: SourceSpec) -> Dict[str, object]:
    return {
        "source_repo": source.repo,
        "source_entrypoints": dict(source.entrypoints),
        "source_alignment_mode": source.alignment_mode,
        "source_map_id": source.map_id,
        "source_dataset_name": source.dataset_name,
    }


def _comparison_contract_payload(
    *,
    dataset_kind: str,
    dataset_options: Mapping[str, object],
    source: SourceSpec,
    mode: str = "single",
) -> Dict[str, object]:
    return {
        "dataset_mode": _infer_dataset_mode(dataset_kind=dataset_kind, source=source),
        "covariance_mode": _infer_covariance_mode(dataset_kind=dataset_kind, dataset_options=dataset_options),
        "evaluation_contract": SINGLE_EVALUATION_CONTRACT if mode == "single" else BATCH_EVALUATION_CONTRACT,
        "time_contract": SINGLE_TIME_CONTRACT if mode == "single" else BATCH_TIME_CONTRACT,
    }


def _infer_dataset_mode(*, dataset_kind: str, source: SourceSpec) -> str:
    if dataset_kind == "root_siouxfalls_canonical_edges":
        return "root_siouxfalls_canonical_edges"
    if dataset_kind == "root_chengdu_canonical_edges":
        return "root_chengdu_canonical_edges"
    if dataset_kind != "gp3_source_dataset":
        return dataset_kind
    return "public_source_aligned"


def _infer_covariance_mode(*, dataset_kind: str, dataset_options: Mapping[str, object]) -> str:
    covariance_strategy = dataset_options.get("covariance_strategy")
    if covariance_strategy is not None:
        return str(covariance_strategy)
    if dataset_kind == "root_siouxfalls_canonical_edges":
        return "diagonal_from_edge_cost_var"
    if dataset_kind == "root_chengdu_canonical_edges":
        return "diagonal_from_edge_cost_var"
    if dataset_kind == "root_anaheim_canonical_edges":
        return "diagonal_from_edge_cost_var"
    if dataset_kind == "gp3_source_dataset":
        return "full_covariance_from_source"
    return "unspecified"
