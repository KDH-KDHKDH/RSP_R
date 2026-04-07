from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from time import perf_counter

from ddp_r.algo.ddp import PolicyEvaluationResult, fit_policy
from ddp_r.algo.policy import DecisionListPolicy
from ddp_r.app.config import DdpConfig, OutputConfig, RunConfig, load_run_config
from ddp_r.app.result_schema import ALGORITHM_NAME, SCHEMA_VERSION
from ddp_r.app.runlog import create_run_logger, default_output_config, planned_checkpoint_path
from ddp_r.eval.io import RawOdTable, load_network_table, load_od_table
from ddp_r.eval.network import build_network
from ddp_r.eval.simulator import run_monte_carlo, simulation_summary_to_dict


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
        )
        setup_started = perf_counter()
        network = build_network(load_network_table(resolved_config.network_path))
        od_table = load_od_table(resolved_config.od_path)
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
            max_times=resolved_config.max_times,
            seed=resolved_config.seed,
        )
        simulation_time_s = perf_counter() - simulation_started
        output = {
            "schema_version": SCHEMA_VERSION,
            "algorithm": ALGORITHM_NAME,
            "mode": "single",
            "run_name": resolved_config.run_name,
            "scenario": resolved_config.scenario_name or resolved_config.run_name,
            "network": str(resolved_config.network_path),
            "od_path": str(resolved_config.od_path),
            **_comparison_contract_payload(resolved_config),
            "origin": origin_node,
            "destination": destination_node,
            "zeta": resolved_config.zeta,
            "seed": resolved_config.seed,
            "max_times": resolved_config.max_times,
            "ddp": _ddp_settings_to_dict(_resolve_ddp_settings(resolved_config)),
            "log_path": str(logger.log_path),
            "planned_checkpoint_path": str(planned_checkpoint_path(mode="single", output=output_settings, name_token=_name_token_from_config(resolved_config))),
            "policy_iterations": None if evaluation is None else evaluation.policy_iterations,
            "evaluation_iterations": None if evaluation is None else evaluation.evaluation_iterations,
            "ddp_converged": None if evaluation is None else evaluation.converged,
            "timing": {
                "setup_time_s": setup_time_s,
                "policy_fit_time_s": policy_fit_time_s,
                "simulation_time_s": simulation_time_s,
                "offline_time_s": policy_fit_time_s,
                "online_time_s": simulation_time_s,
                "total_time_s": setup_time_s + policy_fit_time_s + simulation_time_s,
            },
            **simulation_summary_to_dict(summary),
        }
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
            competitive_ratio=float(output["competitive_ratio"]),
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
        )
        setup_started = perf_counter()
        network = build_network(load_network_table(resolved_config.network_path))
        od_table = load_od_table(resolved_config.od_path)
        od_limit = resolved_config.od_limit or len(od_table.pairs)
        selected_pairs = od_table.pairs[:od_limit]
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
                max_times=resolved_config.max_times,
                seed=effective_seed,
            )
            simulation_time_s = perf_counter() - simulation_started
            total_simulation_time_s += simulation_time_s
            record = {
                "schema_version": SCHEMA_VERSION,
                "algorithm": ALGORITHM_NAME,
                "run_name": resolved_config.run_name,
                "zeta": resolved_config.zeta,
                "pair_index": pair_index,
                "origin": pair.origin_node,
                "destination": pair.destination_node,
                "effective_seed": effective_seed,
                **_comparison_contract_payload(resolved_config),
                "policy_iterations": None if evaluation is None else evaluation.policy_iterations,
                "evaluation_iterations": None if evaluation is None else evaluation.evaluation_iterations,
                "ddp_converged": None if evaluation is None else evaluation.converged,
                "timing": {
                    "setup_time_s": 0.0,
                    "policy_fit_time_s": policy_fit_time_s,
                    "simulation_time_s": simulation_time_s,
                    "offline_time_s": policy_fit_time_s,
                    "online_time_s": simulation_time_s,
                    "total_time_s": policy_fit_time_s + simulation_time_s,
                },
                **simulation_summary_to_dict(summary),
            }
            records.append(record)
            logger.log(
                "pair_done",
                pair_index=pair_index,
                origin=pair.origin_node,
                destination=pair.destination_node,
                competitive_ratio=float(record["competitive_ratio"]),
                reached_count=int(record["reached_count"]),
                effective_seed=effective_seed,
                total_time_s=float(record["timing"]["total_time_s"]),
            )

        summary_block = _build_batch_summary(records)
        csv_path = resolved_config.output_csv_path or resolved_config.output_path.with_suffix(".csv")
        output = {
            "schema_version": SCHEMA_VERSION,
            "algorithm": ALGORITHM_NAME,
            "mode": "batch",
            "run_name": resolved_config.run_name,
            "scenario": resolved_config.scenario_name or resolved_config.run_name,
            "network": str(resolved_config.network_path),
            "od_path": str(resolved_config.od_path),
            **_comparison_contract_payload(resolved_config),
            "zeta": resolved_config.zeta,
            "seed": resolved_config.seed,
            "seed_stride": resolved_config.seed_stride,
            "max_times": resolved_config.max_times,
            "od_limit": od_limit,
            "ddp": _ddp_settings_to_dict(_resolve_ddp_settings(resolved_config)),
            "log_path": str(logger.log_path),
            "planned_checkpoint_path": str(planned_checkpoint_path(mode="batch", output=output_settings, name_token=_name_token_from_config(resolved_config))),
            "timing": {
                "setup_time_s": setup_time_s,
                "policy_fit_time_s": total_policy_fit_time_s,
                "simulation_time_s": total_simulation_time_s,
                "offline_time_s": total_policy_fit_time_s,
                "online_time_s": total_simulation_time_s,
                "total_time_s": setup_time_s + total_policy_fit_time_s + total_simulation_time_s,
            },
            "summary": summary_block,
            "records": records,
        }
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
            mean_competitive_ratio=float(summary_block["mean_competitive_ratio"]),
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


def _resolve_ddp_settings(config: RunConfig):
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


def _ddp_settings_to_dict(ddp_settings: object) -> dict[str, object]:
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
        "evaluation_contract": "policy_fit_plus_monte_carlo_evaluation",
        "time_contract": "setup_plus_offline_plus_online",
        "simulation_episodes": config.max_times,
    }


def _resolve_single_od(config: RunConfig, od_table: RawOdTable) -> tuple[int, int]:
    if config.origin_node is not None and config.destination_node is not None:
        return config.origin_node, config.destination_node

    od_pair_index = config.od_pair_index or 0
    if od_pair_index >= len(od_table.pairs):
        raise IndexError(f"od_pair_index out of range: {od_pair_index}")
    pair = od_table.pairs[od_pair_index]
    return pair.origin_node, pair.destination_node


def _write_output_json(output_path: Path, payload: dict[str, object]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)


def _write_records_csv(output_path: Path, records: list[dict[str, object]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not records:
        raise ValueError("cannot write CSV for empty record list")
    fieldnames = [key for key in records[0].keys() if key != "costs"]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow({key: value for key, value in record.items() if key in fieldnames})


def _build_batch_summary(records: list[dict[str, object]]) -> dict[str, object]:
    if not records:
        raise ValueError("cannot summarize empty record list")
    competitive_ratios = [float(record["competitive_ratio"]) for record in records]
    let_costs = [float(record["let_cost"]) for record in records]
    mean_costs = [float(record["mean_cost"]) for record in records]
    std_costs = [float(record["std_cost"]) for record in records]
    policy_iterations = [int(record["policy_iterations"]) for record in records if record["policy_iterations"] is not None]
    evaluation_iterations = [int(record["evaluation_iterations"]) for record in records if record["evaluation_iterations"] is not None]
    converged_count = sum(bool(record["ddp_converged"]) for record in records if record["ddp_converged"] is not None)
    reached_counts = [int(record["reached_count"]) for record in records]
    rollout_counts = [len(record["costs"]) for record in records]
    policy_fit_times = [float(record["timing"]["policy_fit_time_s"]) for record in records]
    simulation_times = [float(record["timing"]["simulation_time_s"]) for record in records]
    setup_times = [float(record["timing"].get("setup_time_s", 0.0)) for record in records]

    return {
        "schema_version": SCHEMA_VERSION,
        "algorithm": ALGORITHM_NAME,
        "record_count": len(records),
        "mean_competitive_ratio": _mean(competitive_ratios),
        "std_competitive_ratio": _std(competitive_ratios),
        "mean_let_cost": _mean(let_costs),
        "mean_mean_cost": _mean(mean_costs),
        "mean_std_cost": _mean(std_costs),
        "mean_policy_iterations": None if not policy_iterations else _mean(policy_iterations),
        "mean_evaluation_iterations": None if not evaluation_iterations else _mean(evaluation_iterations),
        "converged_count": converged_count,
        "fully_reached_pairs": sum(int(reached == rollouts) for reached, rollouts in zip(reached_counts, rollout_counts)),
        "total_setup_time_s": sum(setup_times),
        "mean_setup_time_s": _mean(setup_times),
        "total_policy_fit_time_s": sum(policy_fit_times),
        "mean_policy_fit_time_s": _mean(policy_fit_times),
        "total_simulation_time_s": sum(simulation_times),
        "mean_simulation_time_s": _mean(simulation_times),
        "total_time_s": sum(setup_times) + sum(policy_fit_times) + sum(simulation_times),
    }


def _mean(values: list[float] | list[int]) -> float:
    return float(sum(values) / len(values))


def _std(values: list[float] | list[int]) -> float:
    mean_value = _mean(values)
    variance = sum((float(value) - mean_value) ** 2 for value in values) / len(values)
    return float(math.sqrt(max(variance, 0.0)))
