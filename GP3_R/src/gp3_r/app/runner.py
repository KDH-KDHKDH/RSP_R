from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
from typing import Dict, List, Mapping, Union

from gp3_r.algo.gp3 import run_gp3
from gp3_r.app.config import BatchRunConfig, MatrixRunConfig, PathLike, RuntimeConfig, SingleRunConfig, SourceSpec, load_batch_run_config, load_matrix_run_config, load_scenario_config, load_single_run_config
from gp3_r.app.result_schema import ALGORITHM_NAME, SCHEMA_VERSION
from gp3_r.app.runlog import annotate_runtime_summary, create_runtime_session, load_latest_checkpoint
from gp3_r.eval.io import load_network
from gp3_r.eval.metrics import calculate_metrics, summarize_records
from gp3_r.eval.network import format_edge_ids_1based, format_node_ids_1based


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
            result = _build_single_result(
                config=resolved_config,
                network=network,
                algorithm_result=algorithm_result,
                log_path=session.logger.log_path,
                solve_time_s=solve_time_s,
            )
            annotate_runtime_summary(result, session)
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
                record = _build_record(
                    pair_index=pair_index,
                    origin=origin,
                    destination=destination,
                    zeta=resolved_config.zeta,
                    network=network,
                    algorithm_result=algorithm_result,
                    solve_time_s=solve_time_s,
                    dataset_kind=resolved_config.dataset_kind,
                    dataset_options=resolved_config.dataset_options,
                    source=resolved_config.source,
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
            result = {
                "schema_version": SCHEMA_VERSION,
                "algorithm": ALGORITHM_NAME,
                "mode": "batch",
                "run_name": resolved_config.run_name,
                "scenario": resolved_config.scenario_name,
                "zeta": resolved_config.zeta,
                "gap_tolerance": resolved_config.gap_tolerance,
                "max_iterations": resolved_config.max_iterations,
                "solver_backend": resolved_config.solver_backend,
                "dataset_options": dict(resolved_config.dataset_options),
                **_source_payload(resolved_config.source),
                **_comparison_contract_payload(
                    dataset_kind=resolved_config.dataset_kind,
                    dataset_options=resolved_config.dataset_options,
                    source=resolved_config.source,
                ),
                "summary": summary,
                "records": records,
                "log_path": str(session.logger.log_path),
                "config_paths": dict(resolved_config.config_paths),
            }
            annotate_runtime_summary(result, session)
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
                        output_path=output_path,
                        output=resolved_config.output,
                        runtime=resolved_config.runtime,
                        source=scenario.source,
                        config_paths={
                            "run": resolved_config.config_paths["run"],
                            "scenario": str(scenario_path),
                            "preset": resolved_config.config_paths["preset"],
                        },
                    )
                    batch_result = run_batch(batch_config)
                    rows.append(
                        {
                            "scenario": scenario.name,
                            "zeta": zeta,
                            "batch_json": str(output_path),
                            "mean_objective_value": batch_result["summary"]["mean_objective_value"],
                            "mean_competitive_ratio": batch_result["summary"]["mean_competitive_ratio"],
                            "mean_iteration_count": batch_result["summary"]["mean_iteration_count"],
                            "record_count": batch_result["summary"]["record_count"],
                            "max_final_gap": batch_result["summary"]["max_final_gap"],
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
                final_gap=snapshot["final_gap"],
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
) -> Dict[str, object]:
    metrics = calculate_metrics(network=network, path_metrics=algorithm_result["path"], zeta=config.zeta)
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
        "gap_tolerance": config.gap_tolerance,
        "max_iterations": config.max_iterations,
        "solver_backend": config.solver_backend,
        "dataset_options": dict(config.dataset_options),
        **_source_payload(config.source),
        **_comparison_contract_payload(
            dataset_kind=config.dataset_kind,
            dataset_options=config.dataset_options,
            source=config.source,
        ),
        "path_edge_indices": format_edge_ids_1based(best_path),
        "path_node_sequence": format_node_ids_1based(best_path),
        "let_path_edge_indices": format_edge_ids_1based(let_path),
        "let_path_node_sequence": format_node_ids_1based(let_path),
        "variance_path_edge_indices": format_edge_ids_1based(variance_path),
        "mean_cost": metrics["mean_cost"],
        "std_cost": metrics["std_cost"],
        "objective_value": metrics["objective_value"],
        "let_cost": metrics["let_cost"],
        "competitive_ratio": metrics["competitive_ratio"],
        "iteration_count": algorithm_result["iteration_count"],
        "final_gap": algorithm_result["final_gap"],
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
            "online_time_s": None,
            "total_time_s": solve_time_s,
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
    dataset_kind: str,
    dataset_options: Mapping[str, object],
    source: SourceSpec,
) -> Dict[str, object]:
    metrics = calculate_metrics(network=network, path_metrics=algorithm_result["path"], zeta=zeta)
    path = algorithm_result["path"]
    return {
        "pair_index": pair_index,
        "origin": origin,
        "destination": destination,
        **_comparison_contract_payload(dataset_kind=dataset_kind, dataset_options=dataset_options, source=source),
        "path_edge_indices": format_edge_ids_1based(path),
        "path_node_sequence": format_node_ids_1based(path),
        "mean_cost": metrics["mean_cost"],
        "std_cost": metrics["std_cost"],
        "objective_value": metrics["objective_value"],
        "let_cost": metrics["let_cost"],
        "competitive_ratio": metrics["competitive_ratio"],
        "iteration_count": algorithm_result["iteration_count"],
        "final_gap": algorithm_result["final_gap"],
        "status": algorithm_result["status"],
        "timing": {
            "solve_time_s": solve_time_s,
            "offline_time_s": solve_time_s,
            "online_time_s": None,
            "total_time_s": solve_time_s,
        },
    }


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
) -> Dict[str, object]:
    return {
        "dataset_mode": _infer_dataset_mode(dataset_kind=dataset_kind, source=source),
        "covariance_mode": _infer_covariance_mode(dataset_kind=dataset_kind, dataset_options=dataset_options),
        "evaluation_contract": "single_stage_solve_only",
        "time_contract": "offline_equals_total",
    }


def _infer_dataset_mode(*, dataset_kind: str, source: SourceSpec) -> str:
    if dataset_kind != "gp3_source_dataset":
        return dataset_kind
    if source.alignment_mode == "dual_source_approx":
        return "chengdu_stub_from_ddp_xlsx"
    return "public_source_aligned"


def _infer_covariance_mode(*, dataset_kind: str, dataset_options: Mapping[str, object]) -> str:
    covariance_strategy = dataset_options.get("covariance_strategy")
    if covariance_strategy is not None:
        return str(covariance_strategy)
    if dataset_kind == "gp3_source_dataset":
        return "full_covariance_from_source"
    return "unspecified"
