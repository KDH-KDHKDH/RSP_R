from __future__ import annotations

import json
import math
from pathlib import Path
from time import perf_counter
from typing import Mapping, Union

from ge_ddrl_r.algo.ge_ddrl import run_phase1_policy
from ge_ddrl_r.algo.training_core import run_training_core
from ge_ddrl_r.app.config import load_matrix_config, load_run_config
from ge_ddrl_r.app.runlog import create_run_logger
from ge_ddrl_r.eval.io import load_network_data


def _resolve_contracts(policy_backend: str) -> tuple[str, str]:
    if policy_backend == "training_core":
        return (
            "upstream_training_core_with_gaussian_monte_carlo_reliability",
            "train_plus_eval_cpu_only",
        )
    if policy_backend in {"shortest_path_surrogate", "env_loop_shell"}:
        return (
            "phase1_mean_shortest_path_with_gaussian_monte_carlo_reliability",
            "offline_equals_total_phase1_cpu_only",
        )
    if policy_backend == "upstream_fqf_shell":
        return (
            "phase3_upstream_fqf_shell_with_gaussian_monte_carlo_reliability",
            "offline_equals_total_phase3_shell_cpu_only",
        )
    if policy_backend == "upstream_fqf_train_shell":
        return (
            "phase4_upstream_fqf_train_shell_with_gaussian_monte_carlo_reliability",
            "offline_equals_total_phase4_train_shell_cpu_only",
        )
    raise ValueError(f"unsupported policy_backend for contract resolution: {policy_backend}")


def _write_json(path: Path, payload: Mapping[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _resolve_result_path(output: Mapping[str, object], fallback: str) -> Path:
    return Path(str(output.get("result_path", fallback)))


def _quantile(values: list[float], q: float) -> float:
    if not values:
        raise ValueError("cannot compute quantile for empty values")
    if q < 0 or q > 1:
        raise ValueError(f"quantile must be in [0, 1], got {q}")
    ordered = sorted(values)
    if len(ordered) == 1:
        return float(ordered[0])
    pos = (len(ordered) - 1) * q
    left = int(math.floor(pos))
    right = int(math.ceil(pos))
    if left == right:
        return float(ordered[left])
    weight = pos - left
    return float(ordered[left] * (1.0 - weight) + ordered[right] * weight)


def _compute_metric_stats(values: list[float]) -> dict[str, float]:
    if not values:
        raise ValueError("cannot summarize empty metric values")
    mean = float(sum(values) / len(values))
    variance = float(sum((value - mean) ** 2 for value in values) / len(values))
    return {
        "count": float(len(values)),
        "mean": mean,
        "std": float(math.sqrt(variance)),
        "min": float(min(values)),
        "max": float(max(values)),
        "p10": _quantile(values, 0.10),
        "p50": _quantile(values, 0.50),
        "p90": _quantile(values, 0.90),
    }


def _validate_single_result_contract(record: Mapping[str, object]) -> None:
    policy_backend = str(record.get("policy_backend", ""))
    if not policy_backend:
        raise ValueError("single record missing policy_backend")
    expected_eval, expected_time = _resolve_contracts(policy_backend)
    if str(record.get("evaluation_contract")) != expected_eval:
        raise ValueError(f"unexpected evaluation_contract in single record: {record.get('evaluation_contract')}")
    if str(record.get("time_contract")) != expected_time:
        raise ValueError(f"unexpected time_contract in single record: {record.get('time_contract')}")
    if str(record.get("metric_name")) != "success_rate":
        raise ValueError(f"unexpected metric_name in single record: {record.get('metric_name')}")

    planned = float(record.get("planned_mean_time", 0.0))
    rsp = float(record.get("rsp_parameter", 0.0))
    budget = float(record.get("time_budget", 0.0))
    expected_budget = planned * rsp
    if abs(budget - expected_budget) > 1e-9:
        raise ValueError(
            "time_budget contract violated in single record: "
            f"budget={budget}, planned_mean_time={planned}, rsp_parameter={rsp}"
        )
    if planned <= 0 or budget <= 0:
        raise ValueError(f"planned_mean_time/time_budget must be > 0, got {planned}/{budget}")


def run_single(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "single":
        raise ValueError("run_single requires mode=single")

    output = dict(payload.get("output", {}))
    result_path = _resolve_result_path(output, "GE_DDRL_R/artifacts/official/single.json")
    logger = create_run_logger(str(payload["run_name"]), "single", output)
    policy_backend = str(payload.get("policy_backend", "shortest_path_surrogate"))
    evaluation_contract, time_contract = _resolve_contracts(policy_backend)

    logger.log(
        "run_start",
        run_name=payload["run_name"],
        mode="single",
        config_path=payload.get("config_path"),
        origin=payload.get("origin"),
        destination=payload.get("destination"),
        rsp_parameter=payload.get("rsp_parameter"),
    )

    t0 = perf_counter()
    network = load_network_data(
        network_path=str(payload.get("network_path", "")),
        dataset_mode=str(payload.get("dataset_mode", "")),
        rsp_parameter=float(payload.get("rsp_parameter", 1.0)),
    )
    if policy_backend == "training_core":
        phase1_result = run_training_core(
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
    else:
        phase1_result = run_phase1_policy(
            network=network,
            origin=(None if payload.get("origin") is None else int(payload.get("origin"))),
            destination=int(payload.get("destination", 0)),
            rsp_type=str(payload.get("rsp_type", "LET")),
            policy_backend=policy_backend,
            embedding_backend=str(payload.get("embedding_backend", "deterministic_surrogate")),
            embedding_dim=int(payload.get("embedding_dim", 16)),
            train_episodes=int(payload.get("train_episodes", 10)),
            fqf_scorer_backend=str(payload.get("fqf_scorer_backend", "numpy_shell")),
            fqf_scorer_checkpoint_mode=str(payload.get("fqf_scorer_checkpoint_mode", "off")),
            fqf_scorer_checkpoint_path=(
                None
                if payload.get("fqf_scorer_checkpoint_path") in {None, ""}
                else str(payload.get("fqf_scorer_checkpoint_path"))
            ),
            fqf_num_quantiles=int(payload.get("fqf_num_quantiles", 32)),
            rsp_parameter=float(payload.get("rsp_parameter", 1.0)),
            seed=int(payload.get("seed", 0)),
            episodes=int(payload.get("episodes", 0)),
        )
    t1 = perf_counter()

    result = {
        "schema_version": "ge_ddrl_r.v1",
        "algorithm": str(payload.get("algorithm", "GE-DDRL")),
        "mode": "single",
        "run_name": str(payload["run_name"]),
        "scenario": str(payload.get("scenario_name", "unknown")),
        "origin": int(phase1_result.selected_origin),
        "destination": int(phase1_result.destination),
        "seed": int(payload.get("seed", 0)),
        "rsp_type": str(payload.get("rsp_type", "LET")),
        "rsp_parameter": float(payload.get("rsp_parameter", 1.0)),
        "episodes": int(payload.get("episodes", 0)),
        "dataset_mode": str(payload.get("dataset_mode", "unknown")),
        "evaluation_contract": evaluation_contract,
        "time_contract": time_contract,
        "metric_name": "success_rate",
        "metric_value": float(phase1_result.success_rate),
        "sample_count": int(phase1_result.sample_count),
        "origin_selection_mode": str(phase1_result.origin_selection_mode),
        "candidate_origin_count": int(phase1_result.candidate_origin_count),
        "policy_backend": str(phase1_result.policy_backend),
        "decision_step_count": int(phase1_result.decision_step_count),
        "embedding_backend": phase1_result.embedding_backend,
        "train_episodes": int(payload.get("train_episodes", 10)),
        "fqf_scorer_backend": str(payload.get("fqf_scorer_backend", "numpy_shell")),
        "fqf_scorer_checkpoint_mode": str(payload.get("fqf_scorer_checkpoint_mode", "off")),
        "fqf_scorer_checkpoint_path": (
            None
            if payload.get("fqf_scorer_checkpoint_path") in {None, ""}
            else str(payload.get("fqf_scorer_checkpoint_path"))
        ),
        "policy_trace_scores": list(phase1_result.policy_trace_scores),
        "policy_trace_quantiles": list(phase1_result.policy_trace_quantiles),
        "training_meta": dict(phase1_result.training_meta),
        "planned_mean_time": float(phase1_result.planned_mean_time),
        "time_budget": float(phase1_result.time_budget),
        "selected_path_nodes": list(phase1_result.selected_path_nodes),
        "selected_edge_ids": list(phase1_result.selected_edge_ids),
        "network_node_count": int(network.node_count),
        "network_edge_count": int(network.edge_count),
        "network_path": str(network.network_path),
        "offline_time_s": float(t1 - t0),
        "online_time_s": 0.0,
        "total_time_s": float(t1 - t0),
        "status": "completed",
        "config_path": str(payload.get("config_path", "")),
        "result_path": result_path.as_posix(),
        "log_path": logger.log_path.as_posix(),
    }

    _write_json(result_path, result)
    logger.log(
        "run_done",
        result_path=result_path.as_posix(),
        metric_name=result["metric_name"],
        metric_value=result["metric_value"],
        sample_count=result["sample_count"],
        total_time_s=result["total_time_s"],
    )
    return result


def run_batch(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "batch":
        raise ValueError("run_batch requires mode=batch")

    records = []
    pairs = payload.get("od_pairs", [])
    if not pairs:
        raise ValueError("od_pairs must be non-empty for batch mode")
    for idx, pair in enumerate(pairs):
        single_payload = dict(payload)
        single_payload["mode"] = "single"
        single_payload["origin"] = int(pair[0])
        single_payload["destination"] = int(pair[1])
        single_payload["run_name"] = f"{payload['run_name']}_{idx}"
        single_payload["output"] = dict(payload.get("output", {}))
        single_payload["output"]["result_path"] = f"GE_DDRL_R/artifacts/tuning/{single_payload['run_name']}.json"
        single_result = run_single(single_payload)
        _validate_single_result_contract(single_result)
        records.append(single_result)

    metric_values = [float(item["metric_value"]) for item in records]
    offline_values = [float(item["offline_time_s"]) for item in records]
    planned_values = [float(item["planned_mean_time"]) for item in records]
    budget_values = [float(item["time_budget"]) for item in records]
    sample_counts = [int(item["sample_count"]) for item in records]

    result = {
        "schema_version": "ge_ddrl_r.v1",
        "algorithm": str(payload.get("algorithm", "GE-DDRL")),
        "mode": "batch",
        "run_name": str(payload["run_name"]),
        "scenario": str(payload.get("scenario_name", "unknown")),
        "dataset_mode": str(payload.get("dataset_mode", "unknown")),
        "record_count": len(records),
        "summary": {
            "metric_name": "success_rate",
            "metric_stats": _compute_metric_stats(metric_values),
            "mean_metric_value": float(sum(metric_values) / len(metric_values)),
            "mean_offline_time_s": float(sum(offline_values) / len(offline_values)),
            "mean_planned_mean_time": float(sum(planned_values) / len(planned_values)),
            "mean_time_budget": float(sum(budget_values) / len(budget_values)),
            "total_sample_count": int(sum(sample_counts)),
            "contract": {
                "evaluation_contract": str(records[0]["evaluation_contract"]),
                "time_contract": str(records[0]["time_contract"]),
                "budget_contract": "time_budget_equals_rsp_parameter_times_planned_mean_time",
            },
        },
        "records": records,
    }

    output = dict(payload.get("output", {}))
    batch_result_path = output.get("batch_result_path")
    if batch_result_path:
        _write_json(Path(str(batch_result_path)), result)
    return result


def run_matrix(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_matrix_config(config) if not isinstance(config, Mapping) else dict(config)
    rows = []
    row_metric_values: list[float] = []
    eval_contracts: set[str] = set()
    time_contracts: set[str] = set()
    for run_path in payload["run_paths"]:
        run_payload = load_run_config(run_path)
        mode = str(run_payload.get("mode"))
        if mode == "single":
            row_result = run_single(run_payload)
            _validate_single_result_contract(row_result)
            mean_metric_value = float(row_result["metric_value"])
            record_count = 1
            eval_contracts.add(str(row_result["evaluation_contract"]))
            time_contracts.add(str(row_result["time_contract"]))
        elif mode == "batch":
            row_result = run_batch(run_payload)
            summary = dict(row_result["summary"])
            contract = dict(summary.get("contract", {}))
            eval_contract = str(contract.get("evaluation_contract", ""))
            time_contract = str(contract.get("time_contract", ""))
            if not eval_contract or not time_contract:
                raise ValueError(f"batch row missing contract fields: {run_payload['run_name']}")
            mean_metric_value = float(row_result["summary"]["mean_metric_value"])
            record_count = int(row_result["record_count"])
            eval_contracts.add(eval_contract)
            time_contracts.add(time_contract)
        else:
            raise ValueError(f"unsupported mode in matrix run list: {mode}")
        row_metric_values.append(mean_metric_value)
        rows.append(
            {
                "run_name": run_payload["run_name"],
                "mode": mode,
                "mean_metric_value": mean_metric_value,
                "record_count": record_count,
                "result": row_result,
            }
        )

    if len(eval_contracts) != 1:
        raise ValueError(f"matrix rows have inconsistent evaluation contracts: {sorted(eval_contracts)}")
    if len(time_contracts) != 1:
        raise ValueError(f"matrix rows have inconsistent time contracts: {sorted(time_contracts)}")

    matrix_result = {
        "schema_version": "ge_ddrl_r.v1",
        "algorithm": "GE-DDRL",
        "mode": "matrix",
        "matrix_name": payload["matrix_name"],
        "row_count": len(rows),
        "summary": {
            "metric_name": "success_rate",
            "row_metric_stats": _compute_metric_stats(row_metric_values),
            "evaluation_contract": next(iter(eval_contracts)),
            "time_contract": next(iter(time_contracts)),
        },
        "rows": rows,
    }

    output = dict(payload.get("output", {}))
    matrix_result_path = output.get("result_path")
    if matrix_result_path:
        _write_json(Path(str(matrix_result_path)), matrix_result)
    return matrix_result
