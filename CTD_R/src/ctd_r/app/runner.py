from __future__ import annotations

import math
from pathlib import Path
from time import perf_counter

import torch

from ctd_r.algo.td_learning import SUPPORTED_ALGORITHMS, run_algorithm_suite, write_json_summary
from ctd_r.app.config import BatchRunConfig, ComparisonEvalConfig, SingleRunConfig, load_single_run_config
from ctd_r.app.runlog import annotate_runtime_summary, close_runtime_session, create_runtime_session, load_latest_resume_snapshots
from ctd_r.eval.graph import build_graph, enumerate_path_metrics, estimate_path_success_rate, shortest_path_by_edge_cost
from ctd_r.eval.io import generate_sigma_values, load_canonical_sigma_values, load_tntp_network, load_tntp_trips

SINGLE_PRIMARY_EVALUATION_CONTRACT = "single_od_empirical_mean_plus_zeta_std_from_post_train_policy_rollouts"
SINGLE_SUPPLEMENTARY_SUCCESS_EVAL_CONTRACT = "single_od_post_train_success_rate_at_let_path_mean_cost_times_budget_alpha"


def _resolve_device(device_cfg: object) -> str:
    device = str(device_cfg or "auto").strip().lower()
    if device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if device.startswith("cuda") and not torch.cuda.is_available():
        return "cpu"
    return device


def _lognormal_params(mean_value: float, std_value: float) -> dict[str, float]:
    variance = std_value * std_value
    sigma_squared = math.log(1.0 + variance / (mean_value * mean_value))
    return {"log_mu": math.log(mean_value) - 0.5 * sigma_squared, "log_sigma": math.sqrt(sigma_squared)}


def _load_resume_snapshots(config: SingleRunConfig, *, phase_name: str, allow_missing: bool = False) -> dict[tuple[str, int], dict[str, object]] | None:
    if not config.resume.enabled:
        return None
    if config.resume.checkpoint_dir is None:
        raise ValueError("resume.checkpoint_dir must be set when resume.enabled is true")
    try:
        return load_latest_resume_snapshots(
            checkpoint_dir=config.resume.checkpoint_dir,
            run_name=config.run_name,
            phase_name=phase_name,
            zeta=float(config.zeta) if config.zeta is not None else None,
        )
    except ValueError:
        if allow_missing:
            return None
        raise


def _edge_ids_from_path_mapping(path_mapping: object) -> tuple[int, ...] | None:
    if not isinstance(path_mapping, dict):
        return None
    raw_edge_ids = path_mapping.get("edge_ids")
    if not isinstance(raw_edge_ids, list) or not raw_edge_ids:
        return None
    return tuple(int(edge_id) for edge_id in raw_edge_ids)


def _list_from_path_mapping(path_mapping: object, field_name: str) -> list[int] | None:
    if not isinstance(path_mapping, dict):
        return None
    raw_values = path_mapping.get(field_name)
    if not isinstance(raw_values, list) or not raw_values:
        return None
    return [int(value) for value in raw_values]


def _path_float(path_mapping: object, field_name: str) -> float | None:
    if not isinstance(path_mapping, dict):
        return None
    raw_value = path_mapping.get(field_name)
    if raw_value is None:
        return None
    return float(raw_value)


def _candidate_policy_eval(
    *,
    source: str,
    path_mapping: dict[str, object],
    graph,
    time_budget: float,
    evaluation_episodes: int,
    evaluation_seed: int,
    zeta: float,
) -> dict[str, object]:
    edge_ids = _edge_ids_from_path_mapping(path_mapping)
    if edge_ids is None:
        raise ValueError(f"candidate path {source} is missing edge_ids")
    learned_eval = estimate_path_success_rate(
        graph=graph,
        edge_ids=edge_ids,
        time_budget=time_budget,
        episodes=evaluation_episodes,
        seed=evaluation_seed,
    )
    sample_mean_cost = float(learned_eval["sample_mean_cost"])
    sample_std_cost = float(learned_eval["sample_std_cost"])
    return {
        "source": source,
        "edge_ids": list(edge_ids),
        "node_path": _list_from_path_mapping(path_mapping, "node_path"),
        "mean_cost": _path_float(path_mapping, "mean_cost"),
        "std_cost": _path_float(path_mapping, "std_cost"),
        "objective_value": _path_float(path_mapping, "objective_value"),
        "success_rate": float(learned_eval["success_rate"]),
        "sample_mean_cost": sample_mean_cost,
        "sample_std_cost": sample_std_cost,
        "sample_mean_std_objective": _empirical_mean_std_objective(
            empirical_mean=sample_mean_cost,
            empirical_std=sample_std_cost,
            zeta=zeta,
        ),
        "time_budget": float(time_budget),
        "evaluation_episodes": int(evaluation_episodes),
        "evaluation_seed": int(evaluation_seed),
    }


def _policy_consistency_rank(source: str) -> int:
    return 0 if source == "greedy_policy_on_mean_q" else 1


def _selection_float(value: object) -> float:
    if value is None:
        return float("inf")
    return float(value)


def _choose_policy_consistent_candidate(candidates: list[dict[str, object]]) -> dict[str, object]:
    if not candidates:
        raise ValueError("policy-consistent candidate selection requires at least one candidate")
    return min(
        candidates,
        key=lambda candidate: (
            _selection_float(candidate.get("sample_mean_std_objective")),
            -float(candidate.get("success_rate", 0.0)),
            _selection_float(candidate.get("objective_value")),
            _selection_float(candidate.get("mean_cost")),
            _selection_float(candidate.get("std_cost")),
            _policy_consistency_rank(str(candidate.get("source", ""))),
        ),
    )


def _resolve_sioux_dataset_mode(config: SingleRunConfig) -> str:
    if config.network_path is None or config.trips_path is None:
        raise ValueError("sioux run requires network_path and trips_path")
    network_suffix = config.network_path.suffix.lower()
    trips_suffix = config.trips_path.suffix.lower()
    if network_suffix == ".csv" and trips_suffix == ".csv":
        if config.network_path.parent.name == "chengdu":
            return "root_chengdu_canonical_tables"
        if config.network_path.parent.name == "anaheim":
            return "root_anaheim_canonical_tables"
        return "root_siouxfalls_canonical_tables"
    return "ctd_tntp_public"


def _resolve_sioux_source_repo(dataset_mode: str) -> str:
    if dataset_mode.startswith("root_"):
        return "repository_root_data"
    return "TransportationNetworks"


def _resolve_sigma_values(config: SingleRunConfig, *, dataset_mode: str, network) -> tuple[float, ...]:
    if dataset_mode.startswith("root_"):
        return load_canonical_sigma_values(network)
    if config.nu is None:
        raise ValueError("legacy TNTP sioux run requires nu")
    return generate_sigma_values(network=network, nu=float(config.nu), seed=config.seed)


def _benchmark_report_path(output_path: Path) -> Path:
    return output_path.parent / "benchmark_report.json"


def _empirical_mean_std_objective(*, empirical_mean: object, empirical_std: object, zeta: object) -> float | None:
    if empirical_mean is None or empirical_std is None or zeta is None:
        return None
    return float(empirical_mean) + float(zeta) * float(empirical_std)


def _resolve_formal_mean_std_objective(
    *,
    empirical_mean: object,
    empirical_std: object,
    zeta: object,
    fallback_objective: object,
) -> tuple[float | None, str | None]:
    empirical_objective = _empirical_mean_std_objective(
        empirical_mean=empirical_mean,
        empirical_std=empirical_std,
        zeta=zeta,
    )
    if empirical_objective is not None:
        return empirical_objective, "empirical_policy_rollout_mean_plus_zeta_std"
    if fallback_objective is None:
        return None, None
    return float(fallback_objective), "exact_policy_path_objective_fallback"


def _apply_standard_timing(summary: dict[str, object]) -> None:
    timing = dict(summary.get("timing") or {})
    training_time_s = float(timing.get("training_time_s", 0.0) or 0.0)
    decision_time_s = float(timing.get("evaluation_time_s", 0.0) or 0.0)
    reference_time_s = float(timing.get("reference_prep_time_s", 0.0) or 0.0)
    timing["train_time_s"] = training_time_s
    timing["decision_time_s"] = decision_time_s
    timing["reference_time_s"] = reference_time_s
    timing["setup_time_s"] = reference_time_s
    timing["offline_time_s"] = training_time_s
    timing["online_time_s"] = decision_time_s
    timing["total_time_s"] = float(timing.get("total_time_s", reference_time_s + training_time_s + decision_time_s) or 0.0)
    summary["timing"] = timing


def _build_benchmark_rows(summary: dict[str, object], *, config: SingleRunConfig) -> list[dict[str, object]]:
    benchmark_name = config.benchmark.name
    if benchmark_name is None:
        return []
    timing = dict(summary.get("timing") or {})
    algorithms = summary.get("algorithms")
    if not isinstance(algorithms, dict):
        return []
    rows: list[dict[str, object]] = []
    for algorithm_name, algorithm_summary in algorithms.items():
        if not isinstance(algorithm_summary, dict):
            continue
        comparison_eval = dict(algorithm_summary.get("comparison_eval") or {})
        empirical_mean = comparison_eval.get("policy_path_sample_mean_cost")
        empirical_std = comparison_eval.get("policy_path_sample_std_cost")
        zeta = summary.get("zeta")
        metric_value, metric_source = _resolve_formal_mean_std_objective(
            empirical_mean=empirical_mean,
            empirical_std=empirical_std,
            zeta=zeta,
            fallback_objective=algorithm_summary.get("final_policy_objective"),
        )
        convergence = dict(algorithm_summary.get("convergence") or {})
        rows.append(
            {
                "schema_version": "benchmark_row.v1",
                "track": benchmark_name,
                "benchmark_name": benchmark_name,
                "benchmark_family": config.benchmark.family,
                "environment_name": "uv-py312",
                "track_group": "benchmark",
                "paper_role": "project_report",
                "maturity_level": "project_side",
                "algorithm": str(algorithm_name),
                "project": "CTD_R",
                "variant": str(algorithm_name),
                "run_name": summary.get("run_name"),
                "scenario": summary.get("scenario"),
                "origin": summary.get("origin"),
                "destination": summary.get("destination"),
                "zeta": None if zeta is None else float(zeta),
                "seed": summary.get("seed"),
                "requested_device": summary.get("requested_device"),
                "resolved_device": summary.get("resolved_device"),
                "training_device_requested": summary.get("training_device_requested", summary.get("requested_device")),
                "training_device_resolved": summary.get("training_device_resolved", summary.get("resolved_device")),
                "online_eval_device_requested": summary.get("online_eval_device_requested"),
                "online_eval_device_resolved": summary.get("online_eval_device_resolved"),
                "setup_time_s": timing.get("setup_time_s"),
                "offline_time_s": timing.get("offline_time_s"),
                "online_time_s": timing.get("online_time_s"),
                "train_time_s": timing.get("train_time_s"),
                "decision_time_s": timing.get("decision_time_s"),
                "cpu_after_load_eval_time_s": timing.get("cpu_after_load_eval_time_s"),
                "total_time_s": timing.get("total_time_s"),
                "status": "completed",
                "metric_name": config.benchmark.metric_name,
                "metric_value": None if metric_value is None else float(metric_value),
                "task_family": "Mean-Std",
                "primary_metric_name": config.benchmark.metric_name,
                "primary_metric_value": None if metric_value is None else float(metric_value),
                "empirical_mean": None if empirical_mean is None else float(empirical_mean),
                "empirical_std": None if empirical_std is None else float(empirical_std),
                "empirical_t_alpha": None,
                "empirical_sota_at_T": None if comparison_eval.get("metric_value") is None else float(comparison_eval.get("metric_value")),
                "empirical_mean_std_objective": None if metric_value is None else float(metric_value),
                "prior_knowledge": "samples",
                "output_type": "policy_network",
                "supports_unseen_destination": False,
                "paper_supports_unseen_destination": False,
                "reproduction_supports_unseen_destination": False,
                "supports_dynamic_policy": True,
                "project_specific_metric_name": "episodes_ran",
                "project_specific_metric_value": summary.get("config", {}).get("episodes") if isinstance(summary.get("config"), dict) else None,
                "episodes_to_within_1pct": convergence.get("episodes_to_within_1pct_sustained")
                if convergence.get("episodes_to_within_1pct_sustained") is not None
                else convergence.get("episodes_to_within_1pct"),
                "best_metric": None,
                "episodes_ran": summary.get("config", {}).get("episodes") if isinstance(summary.get("config"), dict) else None,
                "budget_alpha": comparison_eval.get("budget_alpha"),
                "config_path": str(config.output_path),
                "dataset_mode": summary.get("dataset_mode"),
                "mean_std_objective_source": metric_source,
                "evaluation_contract": summary.get("evaluation_contract"),
                "primary_evaluation_contract": summary.get("primary_evaluation_contract"),
                "supplementary_success_eval_contract": summary.get("supplementary_success_eval_contract"),
                "time_contract": summary.get("time_contract"),
                "device_note": summary.get("device_note"),
            }
        )
    return rows


def _write_benchmark_report(summary: dict[str, object], *, config: SingleRunConfig) -> None:
    if config.benchmark.name is None:
        return
    report_path = _benchmark_report_path(config.output_path)
    benchmark_rows = _build_benchmark_rows(summary, config=config)
    report = {
        "schema_version": "project_benchmark.v1",
        "report_kind": "single",
        "is_aggregate": False,
        "project": "CTD_R",
        "benchmark_name": config.benchmark.name,
        "benchmark_family": config.benchmark.family,
        "metric_name": config.benchmark.metric_name,
        "run_name": summary.get("run_name"),
        "scenario": summary.get("scenario"),
        "result_path": str(config.output_path),
        "log_path": summary.get("log_path"),
        "task_family": "Mean-Std",
        "primary_metric_name": config.benchmark.metric_name,
        "evaluation_contract": summary.get("evaluation_contract"),
        "primary_evaluation_contract": summary.get("primary_evaluation_contract"),
        "supplementary_success_eval_contract": summary.get("supplementary_success_eval_contract"),
        "benchmark_rows": benchmark_rows,
        "native_metrics": {
            "algorithms": summary.get("algorithms"),
            "comparison_eval": summary.get("comparison_eval"),
        },
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(__import__("json").dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    summary["benchmark_name"] = config.benchmark.name
    summary["benchmark_family"] = config.benchmark.family
    summary["benchmark_metric_name"] = config.benchmark.metric_name
    summary["benchmark_rows"] = benchmark_rows
    summary["benchmark_report_path"] = str(report_path)


def _run_comparison_eval(
    *,
    config: SingleRunConfig,
    comparison_eval: ComparisonEvalConfig,
    graph,
    let_path,
    reference_path,
    summary: dict[str, object],
) -> None:
    if not comparison_eval.enabled:
        return
    if comparison_eval.budget_source != "let_path_mean_cost":
        raise ValueError("unsupported comparison_eval.budget_source")
    time_budget = let_path.mean_cost * comparison_eval.budget_alpha
    reference_eval = estimate_path_success_rate(
        graph=graph,
        edge_ids=reference_path.edge_ids,
        time_budget=time_budget,
        episodes=comparison_eval.evaluation_episodes,
        seed=config.seed + comparison_eval.seed_offset,
    )
    let_eval = estimate_path_success_rate(
        graph=graph,
        edge_ids=let_path.edge_ids,
        time_budget=time_budget,
        episodes=comparison_eval.evaluation_episodes,
        seed=config.seed + comparison_eval.seed_offset + 1,
    )
    summary["comparison_eval"] = {
        "enabled": True,
        "metric_name": "success_rate",
        "budget_source": comparison_eval.budget_source,
        "budget_alpha": comparison_eval.budget_alpha,
        "time_budget": time_budget,
        "evaluation_episodes": comparison_eval.evaluation_episodes,
        "reference_path_success_rate": reference_eval["success_rate"],
        "let_path_success_rate": let_eval["success_rate"],
    }
    algorithms = summary.get("algorithms")
    if not isinstance(algorithms, dict):
        raise TypeError("summary.algorithms must be a mapping for comparison evaluation")
    for algorithm_offset, (algorithm_name, algorithm_summary) in enumerate(algorithms.items(), start=10):
        if not isinstance(algorithm_summary, dict):
            raise TypeError("algorithm summary must be a mapping")
        candidate_path_mappings: list[tuple[str, dict[str, object]]] = []
        greedy_path_mapping = algorithm_summary.get("diagnostic_greedy_policy_on_mean_q")
        if isinstance(greedy_path_mapping, dict) and _edge_ids_from_path_mapping(greedy_path_mapping) is not None:
            candidate_path_mappings.append(("greedy_policy_on_mean_q", greedy_path_mapping))
        shortest_path_mapping = algorithm_summary.get("diagnostic_shortest_path_on_mean_q")
        shortest_edge_ids = _edge_ids_from_path_mapping(shortest_path_mapping)
        greedy_edge_ids = _edge_ids_from_path_mapping(greedy_path_mapping)
        if (
            isinstance(shortest_path_mapping, dict)
            and shortest_edge_ids is not None
            and shortest_edge_ids != greedy_edge_ids
        ):
            candidate_path_mappings.append(("shortest_path_on_mean_q", shortest_path_mapping))
        final_path_mapping = algorithm_summary.get("final_path_from_mean_q")
        final_path_edge_ids = _edge_ids_from_path_mapping(final_path_mapping)
        if not candidate_path_mappings and isinstance(final_path_mapping, dict) and final_path_edge_ids is not None:
            candidate_path_mappings.append((str(algorithm_summary.get("final_path_extraction_mode") or "final_path_from_mean_q"), final_path_mapping))

        candidate_evals: dict[str, dict[str, object]] = {}
        for candidate_index, (source, path_mapping) in enumerate(candidate_path_mappings):
            candidate_evals[source] = _candidate_policy_eval(
                source=source,
                path_mapping=path_mapping,
                graph=graph,
                time_budget=time_budget,
                evaluation_episodes=comparison_eval.evaluation_episodes,
                evaluation_seed=config.seed + comparison_eval.seed_offset + algorithm_offset * 10 + candidate_index,
                zeta=float(summary["zeta"]),
            )

        learned_eval = None
        learned_eval_seed = None
        if candidate_evals:
            chosen_candidate = _choose_policy_consistent_candidate(list(candidate_evals.values()))
            chosen_source = str(chosen_candidate["source"])
            if chosen_source == "greedy_policy_on_mean_q":
                final_path_mapping = greedy_path_mapping
            elif chosen_source == "shortest_path_on_mean_q":
                final_path_mapping = shortest_path_mapping
            algorithm_summary["final_path_from_mean_q"] = final_path_mapping
            algorithm_summary["final_path_extraction_mode"] = f"policy_consistent_selection_{chosen_source}"
            algorithm_summary["final_policy_objective"] = chosen_candidate.get("objective_value")
            algorithm_summary["final_path_selection_audit"] = {
                "selection_rule": "min_empirical_mean_std_objective_then_max_success_rate_then_min_deterministic_objective_then_min_mean_then_min_std_then_greedy_preference",
                "candidate_count": len(candidate_evals),
                "conflict_detected": len(candidate_evals) > 1,
                "chosen_source": chosen_source,
                "candidates": candidate_evals,
            }
            final_path_edge_ids = _edge_ids_from_path_mapping(final_path_mapping)
            learned_eval = {
                "success_rate": chosen_candidate["success_rate"],
                "sample_mean_cost": chosen_candidate["sample_mean_cost"],
                "sample_std_cost": chosen_candidate["sample_std_cost"],
            }
            learned_eval_seed = int(chosen_candidate["evaluation_seed"])
        algorithm_summary["comparison_eval"] = {
            "enabled": True,
            "metric_name": "success_rate",
            "metric_value": None if learned_eval is None else learned_eval["success_rate"],
            "budget_source": comparison_eval.budget_source,
            "budget_alpha": comparison_eval.budget_alpha,
            "time_budget": time_budget,
            "evaluation_episodes": comparison_eval.evaluation_episodes,
            "evaluation_seed": learned_eval_seed,
            "policy_path_source": algorithm_summary.get("final_path_extraction_mode"),
            "policy_path_edge_ids": None if final_path_edge_ids is None else list(final_path_edge_ids),
            "policy_path_node_path": (
                None
                if not isinstance(final_path_mapping, dict) or not isinstance(final_path_mapping.get("node_path"), list)
                else list(final_path_mapping.get("node_path"))
            ),
            "reference_path_success_rate": reference_eval["success_rate"],
            "let_path_success_rate": let_eval["success_rate"],
            "policy_path_success_rate": None if learned_eval is None else learned_eval["success_rate"],
            "policy_path_sample_mean_cost": None if learned_eval is None else learned_eval["sample_mean_cost"],
            "policy_path_sample_std_cost": None if learned_eval is None else learned_eval["sample_std_cost"],
            "path_matches_reference": final_path_edge_ids == reference_path.edge_ids,
            "path_objective_gap": None
            if algorithm_summary.get("final_policy_objective") is None
            else float(algorithm_summary["final_policy_objective"]) - reference_path.objective_value,
            "candidate_paths": candidate_evals,
        }


def _run_sioux(
    config: SingleRunConfig,
    *,
    progress_callback=None,
    resume_snapshots=None,
) -> dict[str, object]:
    requested_device = str(config.device or "auto")
    resolved_device = _resolve_device(requested_device)
    online_eval_device_requested = str(config.online_eval_device or "cpu")
    online_eval_device_resolved = _resolve_device(online_eval_device_requested)
    reference_prep_started = perf_counter()
    dataset_mode = _resolve_sioux_dataset_mode(config)
    network = load_tntp_network(Path(config.network_path))
    trips = load_tntp_trips(Path(config.trips_path))
    sigma_values = _resolve_sigma_values(config, dataset_mode=dataset_mode, network=network)
    edge_variance_source = "canonical_cost_std" if dataset_mode.startswith("root_") else "legacy_nu_seed_sigma"
    if dataset_mode == "root_chengdu_canonical_tables":
        edge_variance_source = "canonical_cost_std"
    edge_specs = []
    for edge_id, (edge, sigma_value) in enumerate(zip(network.edges, sigma_values), start=1):
        edge_specs.append(
            {
                "edge_id": edge_id,
                "start": edge.init_node,
                "end": edge.term_node,
                "mean": edge.free_flow_time,
                "std": sigma_value,
                "distribution": "lognormal",
                "distribution_params": _lognormal_params(edge.free_flow_time, sigma_value),
            }
        )
    graph = build_graph(tuple(edge_specs), origin=int(config.origin), destination=int(config.destination))
    let_edge_costs = {edge.edge_id: edge.mean_cost for edge in graph.edges}
    let_path = shortest_path_by_edge_cost(graph=graph, edge_costs=let_edge_costs, zeta=float(config.zeta))
    reference_mode = str(
        config.reference_mode
        or (
            "let_path_surrogate"
            if dataset_mode in {"root_chengdu_canonical_tables", "root_anaheim_canonical_tables"}
            else "exact_simple_path_enumeration"
        )
    )
    if reference_mode == "exact_simple_path_enumeration":
        exact_reference_path = min(
            enumerate_path_metrics(graph=graph, zeta=float(config.zeta), max_depth=network.node_count),
            key=lambda item: item.objective_value,
        )
    elif reference_mode == "let_path_surrogate":
        exact_reference_path = let_path
    else:
        raise ValueError(f"unsupported reference_mode: {reference_mode}")
    reference_prep_time_s = perf_counter() - reference_prep_started
    training_started = perf_counter()
    summary = run_algorithm_suite(
        graph=graph,
        algorithms=config.algorithms,
        episodes=config.episodes,
        average_runs=config.average_runs,
        interval=config.interval,
        epsilon=config.epsilon,
        zeta=float(config.zeta),
        alpha=config.alpha,
        beta=config.beta,
        lambda_mean=float(config.lambda_mean),
        lambda_variance=float(config.lambda_variance),
        seed=config.seed,
        max_steps=int(config.max_steps),
        reference_path=exact_reference_path,
        phase_name="template_single_sioux",
        run_name=config.run_name,
        extra_config={
            "schema_version": "ctd_r.v1",
            "algorithm": "CTD",
            "mode": "single",
            "scenario": config.scenario_name,
            "od_mode": config.od_mode,
            "train_ods_ref": config.train_ods_ref,
            "eval_ods_ref": config.eval_ods_ref,
            "dataset_mode": dataset_mode,
            "evaluation_contract": SINGLE_PRIMARY_EVALUATION_CONTRACT,
            "primary_evaluation_contract": SINGLE_PRIMARY_EVALUATION_CONTRACT,
            "supplementary_success_eval_contract": SINGLE_SUPPLEMENTARY_SUCCESS_EVAL_CONTRACT,
            "time_contract": "reference_prep_plus_offline_train_plus_online_eval",
            "edge_variance_source": edge_variance_source,
            "nu": config.nu,
            "network_path": str(config.network_path),
            "trips_path": str(config.trips_path),
            "origin": config.origin,
            "destination": config.destination,
            "reference_mode": reference_mode,
            "reference_mode_runtime": reference_mode,
            "od_demand": trips.demand[int(config.origin)][int(config.destination)],
            "requested_device": requested_device,
            "resolved_device": resolved_device,
            "online_eval_device_requested": online_eval_device_requested,
            "online_eval_device_resolved": online_eval_device_resolved,
        },
        reference_label="exact_reference_path",
        early_stop=config.early_stop,
        progress_callback=progress_callback,
        resume_snapshots=resume_snapshots,
        device=resolved_device,
    )
    training_time_s = perf_counter() - training_started
    evaluation_started = perf_counter()
    summary["schema_version"] = "ctd_r.v1"
    summary["algorithm"] = "CTD"
    summary["mode"] = "single"
    summary["scenario"] = config.scenario_name
    summary["origin"] = config.origin
    summary["destination"] = config.destination
    summary["seed"] = config.seed
    summary["zeta"] = config.zeta
    summary["od_mode"] = config.od_mode
    summary["train_ods_ref"] = config.train_ods_ref
    summary["eval_ods_ref"] = config.eval_ods_ref
    summary["dataset_mode"] = dataset_mode
    summary["evaluation_contract"] = SINGLE_PRIMARY_EVALUATION_CONTRACT
    summary["primary_evaluation_contract"] = SINGLE_PRIMARY_EVALUATION_CONTRACT
    summary["supplementary_success_eval_contract"] = SINGLE_SUPPLEMENTARY_SUCCESS_EVAL_CONTRACT
    summary["time_contract"] = "reference_prep_plus_offline_train_plus_online_eval"
    summary["requested_device"] = requested_device
    summary["resolved_device"] = resolved_device
    summary["training_device_requested"] = requested_device
    summary["training_device_resolved"] = resolved_device
    summary["online_eval_device_requested"] = online_eval_device_requested
    summary["online_eval_device_resolved"] = online_eval_device_resolved
    summary["device_note"] = "torch_q_table_training_plus_cpu_online_eval"
    summary["reference_mode"] = reference_mode
    summary["let_path"] = {
        "edge_ids": list(let_path.edge_ids),
        "node_path": list(let_path.node_path),
        "mean_cost": let_path.mean_cost,
        "std_cost": let_path.std_cost,
        "objective_value": let_path.objective_value,
    }
    summary["data_audit"] = {
        "network_nodes": network.node_count,
        "network_links": network.link_count,
        "zones": network.zone_count,
        "total_od_flow": trips.total_od_flow,
        "source_repo": _resolve_sioux_source_repo(dataset_mode),
        "edge_variance_source": edge_variance_source,
    }
    _run_comparison_eval(
        config=config,
        comparison_eval=config.comparison_eval,
        graph=graph,
        let_path=let_path,
        reference_path=exact_reference_path,
        summary=summary,
    )
    evaluation_time_s = perf_counter() - evaluation_started
    summary["timing"] = {
        "reference_prep_time_s": reference_prep_time_s,
        "training_time_s": training_time_s,
        "evaluation_time_s": evaluation_time_s,
        "offline_time_s": training_time_s,
        "online_time_s": evaluation_time_s,
        "cpu_after_load_eval_time_s": evaluation_time_s if online_eval_device_resolved == "cpu" else None,
        "total_time_s": reference_prep_time_s + training_time_s + evaluation_time_s,
    }
    _apply_standard_timing(summary)
    return summary


def execute_single_config(config: SingleRunConfig) -> dict[str, object]:
    runtime_session = create_runtime_session(
        mode="single",
        run_name=config.run_name,
        output=config.output,
        checkpoint=config.checkpoint,
        early_stop=config.early_stop,
        resume=config.resume,
    )
    try:
        runtime_session.logger.log(
            "run_start",
            mode="single",
            run_name=config.run_name,
            scenario=config.scenario_name,
            episodes=config.episodes,
            average_runs=config.average_runs,
            zeta=config.zeta,
            seed=config.seed,
            output_path=config.output_path,
            resume_enabled=config.resume.enabled,
        )
        if config.kind == "sioux_tntp":
            resume_snapshots = _load_resume_snapshots(config, phase_name="template_single_sioux")
            if resume_snapshots is not None:
                for snapshot in resume_snapshots.values():
                    runtime_session.record_resume_loaded(snapshot)
            summary = _run_sioux(config, progress_callback=runtime_session.progress_callback, resume_snapshots=resume_snapshots)
        else:
            raise ValueError(f"unsupported single-run kind: {config.kind}")
        annotate_runtime_summary(summary, runtime_session)
        _apply_standard_timing(summary)
        _write_benchmark_report(summary, config=config)
        write_json_summary(summary, config.output_path)
        runtime_session.logger.log(
            "run_done",
            mode="single",
            run_name=config.run_name,
            output_path=config.output_path,
            log_path=runtime_session.logger.log_path,
        )
        return summary
    finally:
        close_runtime_session(runtime_session)


def run_single(config: str | Path | SingleRunConfig) -> dict[str, object]:
    resolved_config = config if isinstance(config, SingleRunConfig) else load_single_run_config(config)
    return execute_single_config(resolved_config)


def single_config_from_batch(
    config: BatchRunConfig,
    *,
    run_name: str,
    output_path: Path,
    zeta: float | None,
    lambda_variance: float | None,
    seed_offset: int = 0,
    origin: int | None = None,
    destination: int | None = None,
    od_mode: str | None = None,
    train_ods_ref: str | None = None,
    eval_ods_ref: str | None = None,
    train_ods: tuple[tuple[int, int], ...] | None = None,
    eval_ods: tuple[tuple[int, int], ...] | None = None,
) -> SingleRunConfig:
    return SingleRunConfig(
        mode="single",
        kind=config.kind,
        run_name=run_name,
        scenario_name=config.scenario_name,
        output_path=output_path,
        episodes=config.episodes,
        average_runs=config.average_runs,
        interval=config.interval,
        epsilon=config.epsilon,
        alpha=config.alpha,
        beta=config.beta,
        seed=config.seed + seed_offset,
        output=config.output,
        checkpoint=config.checkpoint,
        early_stop=config.early_stop,
        resume=config.resume,
        zeta=zeta if zeta is not None else config.zeta,
        lambda_mean=config.lambda_mean,
        lambda_variance=lambda_variance if lambda_variance is not None else config.lambda_variance,
        algorithms=config.algorithms,
        max_steps=config.max_steps,
        origin=config.origin if origin is None else origin,
        destination=config.destination if destination is None else destination,
        od_mode=config.od_mode if od_mode is None else od_mode,
        train_ods_ref=config.train_ods_ref if train_ods_ref is None else train_ods_ref,
        eval_ods_ref=config.eval_ods_ref if eval_ods_ref is None else eval_ods_ref,
        train_ods=config.train_ods if train_ods is None else train_ods,
        eval_ods=config.eval_ods if eval_ods is None else eval_ods,
        network_path=config.network_path,
        trips_path=config.trips_path,
        nu=config.nu,
        comparison_eval=config.comparison_eval,
        benchmark=config.benchmark,
        device=config.device,
        online_eval_device=config.online_eval_device,
    )
