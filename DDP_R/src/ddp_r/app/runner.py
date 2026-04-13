from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from time import perf_counter
from typing import Any, Mapping

from ddp_r.algo.ddp import PolicyEvaluationResult, fit_policy
from ddp_r.algo.policy import DecisionListPolicy
from ddp_r.app.config import BenchmarkConfig, DdpConfig, OutputConfig, RunConfig, load_run_config
from ddp_r.app.result_schema import ALGORITHM_NAME, SCHEMA_VERSION
from ddp_r.app.runlog import create_run_logger, default_output_config, planned_checkpoint_path
from ddp_r.eval.io import OdPair, RawOdTable, load_network_table, load_od_table
from ddp_r.eval.network import build_network
from ddp_r.eval.simulator import SimulationSummary, run_monte_carlo, simulation_summary_to_dict

PRIMARY_METRIC_NAME = "empirical_mean_std_objective"
PROJECT_SPECIFIC_METRIC_NAME = "competitive_ratio"
TASK_FAMILY = "CTP"
PRIOR_KNOWLEDGE = "traversability_prior"
OUTPUT_TYPE = "decision_list"
SUPPORTS_UNSEEN_DESTINATION = False
SUPPORTS_DYNAMIC_POLICY = True
UNCERTAINTY_CONTRACT = "edge_traversability_plus_gaussian_travel_time"
EVALUATION_CONTRACT = "mean_std_ctp_policy_fit_plus_monte_carlo_evaluation"
TIME_CONTRACT = "setup_plus_offline_policy_fit_plus_online_monte_carlo"
SINGLE_MEAN_STD_OBJECTIVE_SOURCE = "successful_rollout_mean_plus_zeta_std"
BATCH_MEAN_STD_OBJECTIVE_SOURCE = "equal_weight_mean_of_child_successful_rollout_mean_plus_zeta_std"
POOLED_MEAN_STD_OBJECTIVE_SOURCE = "pooled_successful_rollout_mean_plus_zeta_std"
AUDIT_PENALIZED_MEAN_STD_OBJECTIVE_SOURCE = "pooled_penalized_failure_cost_audit_only"


def run_single(
    config: str | Path | RunConfig,
    policy: DecisionListPolicy | None = None,
) -> dict[str, object]:
    resolved_config = _ensure_config(config)
    output_settings = _resolve_output_settings(resolved_config)
    with create_run_logger(
        mode="single",
        run_name=resolved_config.run_name,
        output=output_settings,
        name_token=_name_token_from_config(resolved_config),
    ) as logger:
        logger.log(
            "run_start",
            algorithm=ALGORITHM_NAME,
            mode="single",
            run_name=resolved_config.run_name,
            scenario=resolved_config.scenario_name or resolved_config.run_name,
            config_path=resolved_config.config_path,
            output_path=resolved_config.output_path,
            network=resolved_config.network_path,
            od_path=resolved_config.od_path,
            zeta=resolved_config.zeta,
            seed=resolved_config.seed,
            max_times=resolved_config.max_times,
            od_mode=resolved_config.od_mode,
            train_ods_ref=resolved_config.train_ods_ref,
            eval_ods_ref=resolved_config.eval_ods_ref,
        )
        setup_started = perf_counter()
        network = build_network(load_network_table(resolved_config.network_path))
        od_table = None if resolved_config.od_pairs is not None else load_od_table(resolved_config.od_path)
        origin_node, destination_node = _resolve_single_od(resolved_config, od_table)
        setup_time_s = perf_counter() - setup_started
        evaluation = None
        policy_fit_time_s = 0.0
        if policy is None:
            ddp_settings = _resolve_ddp_settings(resolved_config)
            policy_fit_started = perf_counter()
            evaluation = fit_policy(
                network=network,
                destination=destination_node - 1,
                zeta=resolved_config.zeta,
                logger=logger,
                delta_z=ddp_settings.delta_z,
                delta_pi=ddp_settings.delta_pi,
                max_policy_iterations=ddp_settings.max_policy_iterations,
                max_value_iterations=ddp_settings.max_value_iterations,
                no_action_penalty_q=ddp_settings.no_action_penalty_q,
                no_action_penalty_j=ddp_settings.no_action_penalty_j,
            )
            policy_fit_time_s = perf_counter() - policy_fit_started
            policy = evaluation.policy

        simulation_started = perf_counter()
        summary = run_monte_carlo(
            network=network,
            origin=origin_node - 1,
            destination=destination_node - 1,
            policy=policy,
            zeta=resolved_config.zeta,
            budget_alpha=resolved_config.budget_alpha,
            max_times=resolved_config.max_times,
            seed=resolved_config.seed,
        )
        simulation_time_s = perf_counter() - simulation_started
        timing = _build_standard_timing(
            setup_time_s=setup_time_s,
            policy_fit_time_s=policy_fit_time_s,
            simulation_time_s=simulation_time_s,
            total_time_s=setup_time_s + policy_fit_time_s + simulation_time_s,
        )
        status = "converged" if evaluation is not None and evaluation.converged else "completed"
        output = {
            "schema_version": SCHEMA_VERSION,
            "algorithm": ALGORITHM_NAME,
            "mode": "single",
            "run_name": resolved_config.run_name,
            "scenario": resolved_config.scenario_name or resolved_config.run_name,
            "network": str(resolved_config.network_path),
            "od_path": str(resolved_config.od_path),
            "config_path": None if resolved_config.config_path is None else str(resolved_config.config_path),
            "result_path": str(resolved_config.output_path),
            **_comparison_contract_payload(resolved_config),
            "origin": origin_node,
            "destination": destination_node,
            "zeta": resolved_config.zeta,
            "budget_alpha": resolved_config.budget_alpha,
            "seed": resolved_config.seed,
            "max_times": resolved_config.max_times,
            "metric_name": PRIMARY_METRIC_NAME,
            "metric_value": _empirical_mean_std_objective(summary=summary, zeta=resolved_config.zeta),
            "ddp": _ddp_settings_to_dict(_resolve_ddp_settings(resolved_config)),
            "log_path": str(logger.log_path),
            "planned_checkpoint_path": str(
                planned_checkpoint_path(mode="single", output=output_settings, name_token=_name_token_from_config(resolved_config))
            ),
            "policy_iterations": None if evaluation is None else evaluation.policy_iterations,
            "evaluation_iterations": None if evaluation is None else evaluation.evaluation_iterations,
            "ddp_converged": None if evaluation is None else evaluation.converged,
            "status": status,
            "timing": timing,
            **simulation_summary_to_dict(summary),
        }
        output["empirical_mean"] = None if summary.mean_cost is None else float(summary.mean_cost)
        output["empirical_std"] = None if summary.std_cost is None else float(summary.std_cost)
        output["empirical_mean_std_objective"] = (
            None if output["metric_value"] is None else float(output["metric_value"])
        )
        output["empirical_sota_at_T"] = float(summary.on_time_rate)
        output["mean_std_objective_source"] = SINGLE_MEAN_STD_OBJECTIVE_SOURCE
        output["uncertainty_contract"] = UNCERTAINTY_CONTRACT
        _attach_benchmark_report(output, config=resolved_config)
        _write_output_json(resolved_config.output_path, output)
        logger.log("result_written", output_path=resolved_config.output_path, log_path=logger.log_path)
        logger.log(
            "run_done",
            algorithm=ALGORITHM_NAME,
            mode="single",
            scenario=resolved_config.scenario_name or resolved_config.run_name,
            output_path=resolved_config.output_path,
            origin=origin_node,
            destination=destination_node,
            competitive_ratio=output["competitive_ratio"],
            failure_rate=float(output["failure_rate"]),
            reached_count=int(output["reached_count"]),
            total_time_s=float(output["timing"]["total_time_s"]),
            log_path=logger.log_path,
        )
        return output


def run_batch(
    config: str | Path | RunConfig,
    policy: DecisionListPolicy | None = None,
) -> dict[str, object]:
    resolved_config = _ensure_config(config)
    output_settings = _resolve_output_settings(resolved_config)
    with create_run_logger(
        mode="batch",
        run_name=resolved_config.run_name,
        output=output_settings,
        name_token=_name_token_from_config(resolved_config),
    ) as logger:
        logger.log(
            "run_start",
            algorithm=ALGORITHM_NAME,
            mode="batch",
            run_name=resolved_config.run_name,
            scenario=resolved_config.scenario_name or resolved_config.run_name,
            config_path=resolved_config.config_path,
            output_path=resolved_config.output_path,
            network=resolved_config.network_path,
            od_path=resolved_config.od_path,
            zeta=resolved_config.zeta,
            seed=resolved_config.seed,
            max_times=resolved_config.max_times,
            seed_stride=resolved_config.seed_stride,
            od_mode=resolved_config.od_mode,
            train_ods_ref=resolved_config.train_ods_ref,
            eval_ods_ref=resolved_config.eval_ods_ref,
        )
        setup_started = perf_counter()
        network = build_network(load_network_table(resolved_config.network_path))
        od_table = None if resolved_config.od_pairs is not None else load_od_table(resolved_config.od_path)
        selected_pairs = _resolve_batch_pairs(resolved_config, od_table)
        if not selected_pairs:
            raise ValueError("batch run has no OD pairs to execute")
        setup_time_s = perf_counter() - setup_started

        records = []
        evaluation_cache: dict[tuple[int, float], PolicyEvaluationResult] = {}
        total_policy_fit_time_s = 0.0
        total_simulation_time_s = 0.0
        for pair_index, pair in enumerate(selected_pairs):
            evaluation = None
            active_policy = policy
            policy_fit_time_s = 0.0
            if active_policy is None:
                ddp_settings = _resolve_ddp_settings(resolved_config)
                cache_key = (pair.destination_node, resolved_config.zeta)
                evaluation = evaluation_cache.get(cache_key)
                if evaluation is None:
                    logger.log(
                        "policy_fit_request",
                        destination=pair.destination_node,
                        cache_hit=False,
                        pair_index=pair_index,
                    )
                    policy_fit_started = perf_counter()
                    evaluation = fit_policy(
                        network=network,
                        destination=pair.destination_node - 1,
                        zeta=resolved_config.zeta,
                        logger=logger,
                        delta_z=ddp_settings.delta_z,
                        delta_pi=ddp_settings.delta_pi,
                        max_policy_iterations=ddp_settings.max_policy_iterations,
                        max_value_iterations=ddp_settings.max_value_iterations,
                        no_action_penalty_q=ddp_settings.no_action_penalty_q,
                        no_action_penalty_j=ddp_settings.no_action_penalty_j,
                    )
                    policy_fit_time_s = perf_counter() - policy_fit_started
                    total_policy_fit_time_s += policy_fit_time_s
                    evaluation_cache[cache_key] = evaluation
                else:
                    logger.log(
                        "policy_fit_request",
                        destination=pair.destination_node,
                        cache_hit=True,
                        pair_index=pair_index,
                    )
                active_policy = evaluation.policy
            effective_seed = resolved_config.seed + pair_index * resolved_config.seed_stride
            simulation_started = perf_counter()
            summary = run_monte_carlo(
                network=network,
                origin=pair.origin_node - 1,
                destination=pair.destination_node - 1,
                policy=active_policy,
                zeta=resolved_config.zeta,
                budget_alpha=resolved_config.budget_alpha,
                max_times=resolved_config.max_times,
                seed=effective_seed,
            )
            simulation_time_s = perf_counter() - simulation_started
            total_simulation_time_s += simulation_time_s
            empirical_mean_std_objective = _empirical_mean_std_objective(summary=summary, zeta=resolved_config.zeta)
            record = {
                "schema_version": SCHEMA_VERSION,
                "algorithm": ALGORITHM_NAME,
                "run_name": resolved_config.run_name,
                "zeta": resolved_config.zeta,
                "budget_alpha": resolved_config.budget_alpha,
                "pair_index": pair_index,
                "origin": pair.origin_node,
                "destination": pair.destination_node,
                "effective_seed": effective_seed,
                "metric_name": PRIMARY_METRIC_NAME,
                "metric_value": float(empirical_mean_std_objective),
                **_comparison_contract_payload(resolved_config),
                "policy_iterations": None if evaluation is None else evaluation.policy_iterations,
                "evaluation_iterations": None if evaluation is None else evaluation.evaluation_iterations,
                "ddp_converged": None if evaluation is None else evaluation.converged,
                "status": "converged" if evaluation is not None and evaluation.converged else "completed",
                "empirical_mean": None if summary.mean_cost is None else float(summary.mean_cost),
                "empirical_std": None if summary.std_cost is None else float(summary.std_cost),
                "empirical_mean_std_objective": (
                    None if empirical_mean_std_objective is None else float(empirical_mean_std_objective)
                ),
                "empirical_sota_at_T": float(summary.on_time_rate),
                "mean_std_objective_source": SINGLE_MEAN_STD_OBJECTIVE_SOURCE,
                "uncertainty_contract": UNCERTAINTY_CONTRACT,
                "timing": _build_standard_timing(
                    setup_time_s=0.0,
                    policy_fit_time_s=policy_fit_time_s,
                    simulation_time_s=simulation_time_s,
                    total_time_s=policy_fit_time_s + simulation_time_s,
                ),
                **simulation_summary_to_dict(summary),
            }
            records.append(record)
            logger.log(
                "pair_done",
                pair_index=pair_index,
                origin=pair.origin_node,
                destination=pair.destination_node,
                competitive_ratio=record["competitive_ratio"],
                failure_rate=float(record["failure_rate"]),
                reached_count=int(record["reached_count"]),
                effective_seed=effective_seed,
                total_time_s=float(record["timing"]["total_time_s"]),
            )

        summary_block = _build_batch_summary(records)
        csv_path = resolved_config.output_csv_path or resolved_config.output_path.with_suffix(".csv")
        batch_total_time_s = setup_time_s + total_policy_fit_time_s + total_simulation_time_s
        all_converged = bool(records) and all(bool(record.get("ddp_converged")) for record in records if record.get("ddp_converged") is not None)
        output = {
            "schema_version": SCHEMA_VERSION,
            "algorithm": ALGORITHM_NAME,
            "mode": "batch",
            "run_name": resolved_config.run_name,
            "scenario": resolved_config.scenario_name or resolved_config.run_name,
            "network": str(resolved_config.network_path),
            "od_path": str(resolved_config.od_path),
            "config_path": None if resolved_config.config_path is None else str(resolved_config.config_path),
            "result_path": str(resolved_config.output_path),
            **_comparison_contract_payload(resolved_config),
            "zeta": resolved_config.zeta,
            "seed": resolved_config.seed,
            "seed_stride": resolved_config.seed_stride,
            "max_times": resolved_config.max_times,
            "budget_alpha": resolved_config.budget_alpha,
            "od_limit": len(selected_pairs),
            "record_count": len(records),
            "od_pair_count": len(records),
            "metric_name": PRIMARY_METRIC_NAME,
            "metric_value": None if summary_block["mean_empirical_mean_std_objective"] is None else float(summary_block["mean_empirical_mean_std_objective"]),
            "ddp": _ddp_settings_to_dict(_resolve_ddp_settings(resolved_config)),
            "log_path": str(logger.log_path),
            "planned_checkpoint_path": str(
                planned_checkpoint_path(mode="batch", output=output_settings, name_token=_name_token_from_config(resolved_config))
            ),
            "status": "converged" if all_converged else "completed",
            "timing": _build_standard_timing(
                setup_time_s=setup_time_s,
                policy_fit_time_s=total_policy_fit_time_s,
                simulation_time_s=total_simulation_time_s,
                total_time_s=batch_total_time_s,
            ),
            "empirical_mean": None if summary_block["mean_empirical_mean"] is None else float(summary_block["mean_empirical_mean"]),
            "empirical_std": None if summary_block["mean_empirical_std"] is None else float(summary_block["mean_empirical_std"]),
            "empirical_mean_std_objective": (
                None if summary_block["mean_empirical_mean_std_objective"] is None else float(summary_block["mean_empirical_mean_std_objective"])
            ),
            "empirical_sota_at_T": float(summary_block["mean_empirical_sota_at_T"]),
            "mean_std_objective_source": BATCH_MEAN_STD_OBJECTIVE_SOURCE,
            "uncertainty_contract": UNCERTAINTY_CONTRACT,
            "summary": summary_block,
            "records": records,
        }
        _attach_benchmark_report(output, config=resolved_config)
        _write_output_json(resolved_config.output_path, output)
        _write_records_csv(csv_path, records)
        logger.log("result_written", output_path=resolved_config.output_path, csv_path=csv_path, log_path=logger.log_path)
        logger.log(
            "run_done",
            algorithm=ALGORITHM_NAME,
            mode="batch",
            scenario=resolved_config.scenario_name or resolved_config.run_name,
            output_path=resolved_config.output_path,
            record_count=int(summary_block["record_count"]),
            mean_competitive_ratio=summary_block["mean_competitive_ratio"],
            mean_failure_rate=summary_block["mean_failure_rate"],
            converged_count=int(summary_block["converged_count"]),
            total_time_s=float(output["timing"]["total_time_s"]),
            log_path=logger.log_path,
        )
        return output


def fit_policy_from_config(*args: object, **kwargs: object) -> object:
    return fit_policy(*args, **kwargs)


def _ensure_config(config: str | Path | RunConfig) -> RunConfig:
    if isinstance(config, RunConfig):
        return config
    return load_run_config(config)


def _resolve_output_settings(config: RunConfig) -> OutputConfig:
    if config.output is not None:
        return config.output
    return default_output_config(config.output_path.parent)


def _resolve_ddp_settings(config: RunConfig) -> DdpConfig:
    if config.ddp is not None:
        return config.ddp
    return DdpConfig(
        delta_z=0.01,
        delta_pi=1.0,
        max_policy_iterations=100,
        max_value_iterations=500,
        no_action_penalty_q=100.0,
        no_action_penalty_j=100.0,
    )


def _name_token_from_config(config: RunConfig) -> str:
    if config.output_csv_path is not None:
        return config.output_csv_path.stem
    return config.output_path.stem


def _ddp_settings_to_dict(ddp_settings: DdpConfig) -> dict[str, object]:
    return {
        "delta_z": ddp_settings.delta_z,
        "delta_pi": ddp_settings.delta_pi,
        "max_policy_iterations": ddp_settings.max_policy_iterations,
        "max_value_iterations": ddp_settings.max_value_iterations,
        "no_action_penalty_q": ddp_settings.no_action_penalty_q,
        "no_action_penalty_j": ddp_settings.no_action_penalty_j,
    }


def _comparison_contract_payload(config: RunConfig) -> dict[str, object]:
    return {
        "dataset_mode": config.dataset_mode or "ddp_source_xlsx",
        "evaluation_contract": EVALUATION_CONTRACT,
        "time_contract": TIME_CONTRACT,
        "simulation_episodes": config.max_times,
        "od_mode": config.od_mode,
        "train_ods_ref": config.train_ods_ref,
        "eval_ods_ref": config.eval_ods_ref,
    }


def _resolve_single_od(config: RunConfig, od_table: RawOdTable | None) -> tuple[int, int]:
    if config.origin_node is not None and config.destination_node is not None:
        return config.origin_node, config.destination_node
    if config.od_pairs is not None:
        od_pair_index = config.od_pair_index or 0
        if od_pair_index >= len(config.od_pairs):
            raise IndexError(f"od_pair_index out of range: {od_pair_index}")
        return config.od_pairs[od_pair_index]
    if od_table is None:
        raise ValueError("single run requires an od table when od_pairs are not pre-resolved")
    od_pair_index = config.od_pair_index or 0
    if od_pair_index >= len(od_table.pairs):
        raise IndexError(f"od_pair_index out of range: {od_pair_index}")
    pair = od_table.pairs[od_pair_index]
    return pair.origin_node, pair.destination_node


def _resolve_batch_pairs(config: RunConfig, od_table: RawOdTable | None) -> list[OdPair]:
    if config.od_pairs is not None:
        selected_pairs = [OdPair(origin_node=origin, destination_node=destination) for origin, destination in config.od_pairs]
    else:
        if od_table is None:
            raise ValueError("batch run requires an od table when od_pairs are not pre-resolved")
        od_limit = config.od_limit or len(od_table.pairs)
        selected_pairs = list(od_table.pairs[:od_limit])
    if config.od_limit is not None:
        return selected_pairs[: config.od_limit]
    return selected_pairs


def _build_standard_timing(
    *,
    setup_time_s: float,
    policy_fit_time_s: float,
    simulation_time_s: float,
    total_time_s: float,
) -> dict[str, float | None]:
    return {
        "setup_time_s": float(setup_time_s),
        "policy_fit_time_s": float(policy_fit_time_s),
        "simulation_time_s": float(simulation_time_s),
        "offline_time_s": float(policy_fit_time_s),
        "online_time_s": float(simulation_time_s),
        "train_time_s": float(policy_fit_time_s),
        "decision_time_s": float(simulation_time_s),
        "total_time_s": float(total_time_s),
    }


def _benchmark_report_path(output_path: Path) -> Path:
    return output_path.parent / "benchmark_report.json"


def _attach_benchmark_report(result: dict[str, object], *, config: RunConfig) -> None:
    if config.benchmark is None:
        return
    report_path = _benchmark_report_path(config.output_path)
    benchmark_rows = _build_benchmark_rows(result, benchmark=config.benchmark)
    report = {
        "schema_version": "project_benchmark.v1",
        "report_kind": str(result.get("mode", "single")),
        "is_aggregate": bool(result.get("mode") in {"batch", "matrix"}),
        "project": "DDP_R",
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
    _write_output_json(report_path, report)
    result["benchmark_name"] = config.benchmark.name
    result["benchmark_family"] = config.benchmark.family
    result["benchmark_metric_name"] = config.benchmark.metric_name
    result["benchmark_rows"] = benchmark_rows
    result["benchmark_report_path"] = str(report_path)


def _build_benchmark_rows(result: Mapping[str, object], *, benchmark: BenchmarkConfig) -> list[dict[str, object]]:
    timing = dict(result.get("timing") or {})
    is_batch = str(result.get("mode")) == "batch"
    summary = dict(result.get("summary") or {})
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
            "project": "DDP_R",
            "variant": str(result.get("algorithm", ALGORITHM_NAME)),
            "run_name": result.get("run_name"),
            "scenario": result.get("scenario"),
            "origin": None if is_batch else result.get("origin"),
            "destination": None if is_batch else result.get("destination"),
            "zeta": result.get("zeta"),
            "seed": result.get("seed"),
            "requested_device": "cpu",
            "resolved_device": "cpu",
            "setup_time_s": timing.get("setup_time_s"),
            "offline_time_s": timing.get("offline_time_s"),
            "online_time_s": timing.get("online_time_s"),
            "train_time_s": timing.get("train_time_s"),
            "decision_time_s": timing.get("decision_time_s"),
            "total_time_s": timing.get("total_time_s"),
            "status": result.get("status"),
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
            "project_specific_metric_name": PROJECT_SPECIFIC_METRIC_NAME,
            "project_specific_metric_value": summary.get("mean_competitive_ratio") if is_batch else result.get("competitive_ratio"),
            "failure_rate": summary.get("mean_failure_rate") if is_batch else result.get("failure_rate"),
            "successful_rollout_count": summary.get("successful_rollout_count") if is_batch else result.get("successful_cost_count"),
            "failed_rollout_count": summary.get("failed_rollout_count") if is_batch else result.get("failed_cost_count"),
            "record_count": result.get("record_count"),
            "od_pair_count": result.get("od_pair_count"),
            "episodes_to_within_1pct": None,
            "best_metric": None,
            "episodes_ran": result.get("simulation_episodes"),
            "budget_alpha": result.get("budget_alpha"),
            "config_path": result.get("config_path"),
            "dataset_mode": result.get("dataset_mode"),
            "uncertainty_contract": result.get("uncertainty_contract"),
            "evaluation_contract": result.get("evaluation_contract"),
            "mean_std_objective_source": result.get("mean_std_objective_source"),
            "time_contract": result.get("time_contract"),
            "metric_std": summary.get("std_empirical_mean_std_objective") if is_batch else None,
        }
    ]


def _build_native_metrics(result: Mapping[str, object]) -> dict[str, object]:
    native_metrics = {
        "ddp": result.get("ddp"),
        "metric_name": result.get("metric_name"),
        "metric_value": result.get("metric_value"),
        "uncertainty_contract": result.get("uncertainty_contract"),
    }
    if result.get("mode") == "batch":
        native_metrics["summary"] = result.get("summary")
        native_metrics["records"] = result.get("records")
    else:
        native_metrics["single_run"] = {
            "policy_iterations": result.get("policy_iterations"),
            "evaluation_iterations": result.get("evaluation_iterations"),
            "ddp_converged": result.get("ddp_converged"),
        }
    return native_metrics


def _write_output_json(output_path: Path, payload: Mapping[str, object]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)


def _write_records_csv(output_path: Path, records: list[dict[str, object]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not records:
        raise ValueError("cannot write CSV for empty record list")
    excluded_fields = {"costs", "audit_penalized_costs", "failure_reason_counts"}
    fieldnames = [key for key in records[0].keys() if key not in excluded_fields]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow({key: value for key, value in record.items() if key in fieldnames})


def _build_batch_summary(records: list[dict[str, object]]) -> dict[str, object]:
    if not records:
        raise ValueError("cannot summarize empty record list")
    competitive_ratios = [float(record["competitive_ratio"]) for record in records if record.get("competitive_ratio") is not None]
    empirical_mean_values = [float(record["empirical_mean"]) for record in records if record.get("empirical_mean") is not None]
    empirical_std_values = [float(record["empirical_std"]) for record in records if record.get("empirical_std") is not None]
    empirical_mean_std_objectives = [
        float(record["empirical_mean_std_objective"])
        for record in records
        if record.get("empirical_mean_std_objective") is not None
    ]
    empirical_sota_values = [float(record["empirical_sota_at_T"]) for record in records]
    failure_rates = [float(record["failure_rate"]) for record in records]
    let_costs = [float(record["let_cost"]) for record in records]
    mean_costs = [float(record["mean_cost"]) for record in records if record.get("mean_cost") is not None]
    std_costs = [float(record["std_cost"]) for record in records if record.get("std_cost") is not None]
    policy_iterations = [int(record["policy_iterations"]) for record in records if record["policy_iterations"] is not None]
    evaluation_iterations = [int(record["evaluation_iterations"]) for record in records if record["evaluation_iterations"] is not None]
    converged_count = sum(bool(record["ddp_converged"]) for record in records if record["ddp_converged"] is not None)
    reached_counts = [int(record["reached_count"]) for record in records]
    successful_rollout_counts = [int(record["successful_cost_count"]) for record in records]
    failed_rollout_counts = [int(record["failed_cost_count"]) for record in records]
    rollout_counts = [int(record["rollout_count"]) for record in records]
    policy_fit_times = [float(record["timing"]["policy_fit_time_s"]) for record in records]
    simulation_times = [float(record["timing"]["simulation_time_s"]) for record in records]
    setup_times = [float(record["timing"].get("setup_time_s", 0.0)) for record in records]
    pooled_costs = [float(cost) for record in records for cost in record.get("costs", [])]
    pooled_empirical_mean = None
    pooled_empirical_std = None
    pooled_empirical_mean_std_objective = None
    if pooled_costs:
        pooled_empirical_mean, pooled_empirical_std = _compute_mean_std_from_costs(pooled_costs)
        pooled_empirical_mean_std_objective = _empirical_mean_std_from_values(
            empirical_mean=pooled_empirical_mean,
            empirical_std=pooled_empirical_std,
            zeta=float(records[0]["zeta"]),
        )
    audit_penalized_costs = [float(cost) for record in records for cost in record.get("audit_penalized_costs", [])]
    audit_penalized_mean, audit_penalized_std = _compute_mean_std_from_costs(audit_penalized_costs)
    audit_penalized_mean_std_objective = _empirical_mean_std_from_values(
        empirical_mean=audit_penalized_mean,
        empirical_std=audit_penalized_std,
        zeta=float(records[0]["zeta"]),
    )

    return {
        "schema_version": SCHEMA_VERSION,
        "algorithm": ALGORITHM_NAME,
        "record_count": len(records),
        "mean_empirical_mean": _mean_present(empirical_mean_values),
        "mean_empirical_std": _mean_present(empirical_std_values),
        "mean_empirical_mean_std_objective": _mean_present(empirical_mean_std_objectives),
        "std_empirical_mean_std_objective": _std_present(empirical_mean_std_objectives),
        "mean_empirical_sota_at_T": _mean(empirical_sota_values),
        "mean_failure_rate": _mean(failure_rates),
        "mean_competitive_ratio": _mean_present(competitive_ratios),
        "std_competitive_ratio": _std_present(competitive_ratios),
        "mean_let_cost": _mean(let_costs),
        "mean_mean_cost": _mean_present(mean_costs),
        "mean_std_cost": _mean_present(std_costs),
        "mean_policy_iterations": None if not policy_iterations else _mean(policy_iterations),
        "mean_evaluation_iterations": None if not evaluation_iterations else _mean(evaluation_iterations),
        "converged_count": converged_count,
        "successful_rollout_count": sum(successful_rollout_counts),
        "failed_rollout_count": sum(failed_rollout_counts),
        "fully_reached_pairs": sum(int(reached == rollouts) for reached, rollouts in zip(reached_counts, rollout_counts)),
        "total_setup_time_s": sum(setup_times),
        "mean_setup_time_s": _mean(setup_times),
        "total_policy_fit_time_s": sum(policy_fit_times),
        "mean_policy_fit_time_s": _mean(policy_fit_times),
        "total_simulation_time_s": sum(simulation_times),
        "mean_simulation_time_s": _mean(simulation_times),
        "total_time_s": sum(setup_times) + sum(policy_fit_times) + sum(simulation_times),
        "pooled_empirical_mean": pooled_empirical_mean,
        "pooled_empirical_std": pooled_empirical_std,
        "pooled_empirical_mean_std_objective": pooled_empirical_mean_std_objective,
        "pooled_mean_std_objective_source": POOLED_MEAN_STD_OBJECTIVE_SOURCE,
        "audit_penalized_mean": audit_penalized_mean,
        "audit_penalized_std": audit_penalized_std,
        "audit_penalized_mean_std_objective": audit_penalized_mean_std_objective,
        "audit_penalized_mean_std_objective_source": AUDIT_PENALIZED_MEAN_STD_OBJECTIVE_SOURCE,
    }


def _mean(values: list[float] | list[int]) -> float:
    return float(sum(values) / len(values))


def _std(values: list[float] | list[int]) -> float:
    mean_value = _mean(values)
    variance = sum((float(value) - mean_value) ** 2 for value in values) / len(values)
    return float(math.sqrt(max(variance, 0.0)))


def _empirical_mean_std_from_values(*, empirical_mean: float, empirical_std: float, zeta: float) -> float:
    return float(empirical_mean + zeta * empirical_std)


def _empirical_mean_std_objective(*, summary: SimulationSummary, zeta: float) -> float | None:
    if summary.mean_cost is None or summary.std_cost is None:
        return None
    return _empirical_mean_std_from_values(
        empirical_mean=float(summary.mean_cost),
        empirical_std=float(summary.std_cost),
        zeta=float(zeta),
    )


def _compute_mean_std_from_costs(costs: list[float]) -> tuple[float, float]:
    if not costs:
        raise ValueError("pooled diagnostic requires non-empty rollout costs")
    squared_mean = sum(cost * cost for cost in costs) / len(costs)
    mean_cost = sum(abs(cost) for cost in costs) / len(costs)
    variance = max(squared_mean - mean_cost * mean_cost, 0.0)
    return float(mean_cost), float(math.sqrt(variance))


def _mean_present(values: list[float]) -> float | None:
    if not values:
        return None
    return _mean(values)


def _std_present(values: list[float]) -> float | None:
    if len(values) < 2:
        return 0.0 if values else None
    return _std(values)
