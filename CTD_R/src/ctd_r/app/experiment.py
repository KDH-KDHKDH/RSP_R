from __future__ import annotations

from pathlib import Path

from ctd_r.algo.td_learning import write_json_summary
from ctd_r.app.config import BatchRunConfig, MatrixRunConfig, load_batch_run_config, load_matrix_run_config
from ctd_r.app.runlog import CheckpointConfig, EarlyStopConfig, ResumeConfig, close_runtime_session, create_runtime_session
from ctd_r.app.runner import execute_single_config, single_config_from_batch


def run_batch(config: str | Path | BatchRunConfig) -> dict[str, object]:
    resolved_config = config if isinstance(config, BatchRunConfig) else load_batch_run_config(config)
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
        for run_ref in resolved_config.run_refs:
            batch_summary = run_batch(run_ref)
            rows.append(
                {
                    "run_ref": str(run_ref),
                    "run_name": batch_summary["run_name"],
                    "scenario": batch_summary["scenario"],
                    "sweep_axis": batch_summary["sweep_axis"],
                    "output_path": batch_summary["output_path"],
                    "log_path": batch_summary["log_path"],
                }
            )
        summary = {
            "schema_version": "ctd_r.v1",
            "algorithm": "CTD",
            "mode": "matrix",
            "matrix_name": resolved_config.matrix_name,
            "rows": rows,
            "log_path": str(runtime_session.logger.log_path),
        }
        write_json_summary(summary, resolved_config.output_path)
        runtime_session.logger.log("run_done", mode="matrix", matrix_name=resolved_config.matrix_name, row_count=len(rows))
        return summary
    finally:
        close_runtime_session(runtime_session)
