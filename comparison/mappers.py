from __future__ import annotations

from pathlib import Path
from typing import Mapping


SCHEMA_VERSION = "comparison.v2"
UNIFIED_COMPARISON_METRIC_NAME = "project_primary_metric"
CORE_ROW_FIELDS = (
    "schema_version",
    "track",
    "benchmark_name",
    "environment_name",
    "track_group",
    "paper_role",
    "maturity_level",
    "algorithm",
    "project",
    "variant",
    "run_name",
    "scenario",
    "origin",
    "destination",
    "seed",
    "metric_name",
    "metric_value",
    "status",
    "evaluation_contract",
    "time_contract",
    "offline_time_s",
    "online_time_s",
    "total_time_s",
    "config_path",
)
NORMALIZED_STATUSES = frozenset({"completed", "converged", "failed", "partial", "skipped_cached"})


def _metric_direction(metric_name: str) -> str:
    lower_is_better = {
        "competitive_ratio",
        "empirical_mean",
        "empirical_std",
        "empirical_t_alpha",
        "empirical_mean_std_objective",
        "sota_bound_gap",
        "distribution_train_loss",
    }
    higher_is_better = {
        "on_time_rate",
        "on_time_arrival_probability",
        "success_rate",
        "prob_true",
        "mean_score",
        "final_policy_objective",
        "empirical_sota_at_T",
        "sota_lower_bound",
    }
    if metric_name in lower_is_better:
        return "lower_is_better"
    if metric_name in higher_is_better:
        return "higher_is_better"
    return "unknown"


def _metric_semantics(metric_name: str) -> str:
    semantics_by_metric = {
        "competitive_ratio": "mean_plus_risk_over_let_ratio",
        "on_time_rate": "on_time_arrival_probability",
        "on_time_arrival_probability": "on_time_arrival_probability",
        "success_rate": "on_time_arrival_probability",
        "prob_true": "feasibility_probability",
        "mean_score": "policy_score_expectation",
        "final_policy_objective": "policy_objective_value",
        "empirical_sota_at_T": "on_time_arrival_probability",
        "empirical_mean": "empirical_mean_travel_time",
        "empirical_std": "empirical_travel_time_std",
        "empirical_t_alpha": "empirical_alpha_quantile_time_budget",
        "empirical_mean_std_objective": "empirical_mean_plus_risk_std_objective",
        "sota_lower_bound": "lower_bound_on_time_arrival_probability",
        "sota_bound_gap": "empirical_minus_bound_probability_gap",
        "distribution_train_loss": "distribution_training_loss",
    }
    return semantics_by_metric.get(metric_name, "project_defined_primary_metric")


def map_project_result(
    *,
    track: str,
    project: str,
    config_path: Path,
    result: Mapping[str, object],
) -> list[dict[str, object]]:
    if project == "FMA_R":
        return [_map_fma_result(track=track, project=project, config_path=config_path, result=result)]
    if project == "DDP_R":
        return [_map_ddp_result(track=track, project=project, config_path=config_path, result=result)]
    if project == "GP3_R":
        return [_map_gp3_result(track=track, project=project, config_path=config_path, result=result)]
    if project == "CTD_R":
        return _map_ctd_result(track=track, project=project, config_path=config_path, result=result)
    if project == "SEGAC_R":
        return [_map_segac_result(track=track, project=project, config_path=config_path, result=result)]
    if project == "GP4_R":
        return [_map_gp4_result(track=track, project=project, config_path=config_path, result=result)]
    if project == "GE_DDRL_R":
        return [_map_ge_ddrl_result(track=track, project=project, config_path=config_path, result=result)]
    raise ValueError("unsupported comparison project: %s" % project)


def normalize_status(value: object, *, fallback: str = "completed") -> str:
    normalized_fallback = str(fallback).strip().lower() or "completed"
    raw_value = str(value).strip().lower() if value is not None else normalized_fallback
    if raw_value in {"", "none", "null"}:
        raw_value = normalized_fallback
    alias_mapping = {
        "success": "completed",
        "succeeded": "completed",
        "done": "completed",
        "ok": "completed",
        "cached": "skipped_cached",
        "cache_hit": "skipped_cached",
        "cache-hit": "skipped_cached",
        "error": "failed",
    }
    return alias_mapping.get(raw_value, raw_value)


def _map_fma_result(*, track: str, project: str, config_path: Path, result: Mapping[str, object]) -> dict[str, object]:
    timing = dict(result.get("timing") or {})
    baseline = dict(result.get("baseline") or {})
    reproduction = dict(result.get("reproduction") or {})
    reproduction_metrics = dict(reproduction.get("metrics") or {})
    return _base_row(
        track=track,
        project=project,
        variant="RFMA",
        config_path=config_path,
        result=result,
        requested_device="cpu",
        resolved_device="cpu",
        setup_time_s=_float_or_none(timing.get("setup_time_s")),
        offline_time_s=_float_or_none(timing.get("offline_time_s")),
        online_time_s=_float_or_none(timing.get("online_time_s")),
        total_time_s=_float_or_none(timing.get("total_time_s")),
        status=normalize_status(result.get("status"), fallback="completed"),
        metric_name=str(result.get("metric_name", "prob_true")),
        metric_value=_float_or_none(result.get("metric_value")),
        episodes_to_within_1pct=None,
        best_metric=None,
        episodes_ran=None,
        budget_alpha=None,
        extra_fields={
            "map_name": result.get("map_name"),
            "od_mode": result.get("od_mode"),
            "train_ods_ref": result.get("train_ods_ref"),
            "eval_ods_ref": result.get("eval_ods_ref"),
            "kappa": _float_or_none(result.get("kappa")),
            "tf": _float_or_none(result.get("tf")),
            "K": _int_or_none(result.get("K")),
            "dataset_mode": result.get("dataset_mode"),
            "variance_mode": result.get("variance_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
            "reference_time_s": _float_or_none(timing.get("reference_time_s")),
            "reproduction_time_s": _float_or_none(timing.get("reproduction_time_s")),
            "baseline_prob_true": _float_or_none(baseline.get("prob_true")),
            "baseline_g_delay_bound": _float_or_none(baseline.get("g_delay_bound")),
            "baseline_on_time_lower": _float_or_none(baseline.get("on_time_lower")),
            "reproduction_prob_true": _float_or_none(reproduction_metrics.get("prob_true")),
            "reproduction_g_delay_bound": _float_or_none(reproduction_metrics.get("g_delay_bound")),
            "reproduction_on_time_lower": _float_or_none(reproduction_metrics.get("on_time_lower")),
            "prob_true_diff": _float_or_none((result.get("diff") or {}).get("prob_true_diff") if isinstance(result.get("diff"), Mapping) else None),
        },
    )


def _map_ddp_result(*, track: str, project: str, config_path: Path, result: Mapping[str, object]) -> dict[str, object]:
    timing = dict(result.get("timing") or {})
    status = normalize_status("converged" if bool(result.get("ddp_converged")) else result.get("status"), fallback="completed")
    return _base_row(
        track=track,
        project=project,
        variant=str(result.get("algorithm", "DDP")),
        config_path=config_path,
        result=result,
        requested_device="cpu",
        resolved_device="cpu",
        setup_time_s=_float_or_none(timing.get("setup_time_s")),
        offline_time_s=_float_or_none(timing.get("offline_time_s")),
        online_time_s=_float_or_none(timing.get("online_time_s")),
        total_time_s=_float_or_none(timing.get("total_time_s")),
        status=status,
        metric_name="competitive_ratio",
        metric_value=_float_or_none(result.get("competitive_ratio")),
        episodes_to_within_1pct=None,
        best_metric=None,
        episodes_ran=None,
        budget_alpha=None,
        extra_fields={
            "dataset_mode": result.get("dataset_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
            "simulation_episodes": _int_or_none(result.get("simulation_episodes")),
            "policy_fit_time_s": _float_or_none(timing.get("policy_fit_time_s")),
            "simulation_time_s": _float_or_none(timing.get("simulation_time_s")),
        },
    )


def _map_gp3_result(*, track: str, project: str, config_path: Path, result: Mapping[str, object]) -> dict[str, object]:
    timing = dict(result.get("timing") or {})
    requested_device = str(result.get("requested_device", "cpu"))
    resolved_device = str(result.get("resolved_device", requested_device))
    return _base_row(
        track=track,
        project=project,
        variant=str(result.get("algorithm", "GP3")),
        config_path=config_path,
        result=result,
        requested_device=requested_device,
        resolved_device=resolved_device,
        setup_time_s=None,
        offline_time_s=_float_or_none(timing.get("offline_time_s")),
        online_time_s=_float_or_none(timing.get("online_time_s")),
        total_time_s=_float_or_none(timing.get("total_time_s")),
        status=normalize_status(result.get("status"), fallback="completed"),
        metric_name="competitive_ratio",
        metric_value=_float_or_none(result.get("competitive_ratio")),
        episodes_to_within_1pct=None,
        best_metric=None,
        episodes_ran=None,
        budget_alpha=None,
        extra_fields={
            "solver_backend": result.get("solver_backend"),
            "solver_backend_resolved": result.get("solver_backend_resolved", result.get("solver_backend")),
            "source_alignment_mode": result.get("source_alignment_mode"),
            "dataset_mode": result.get("dataset_mode"),
            "covariance_mode": result.get("covariance_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
        },
    )


def _map_ctd_result(*, track: str, project: str, config_path: Path, result: Mapping[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    timing = dict(result.get("timing") or {})
    algorithms = result.get("algorithms")
    if not isinstance(algorithms, Mapping) or not algorithms:
        raise ValueError("CTD_R comparison requires a non-empty algorithms block")
    for algorithm_name, algorithm_summary in algorithms.items():
        if not isinstance(algorithm_summary, Mapping):
            raise TypeError("CTD_R algorithm summary must be a mapping: %s" % algorithm_name)
        convergence = algorithm_summary.get("convergence")
        convergence_mapping = dict(convergence or {}) if isinstance(convergence, Mapping) else {}
        comparison_eval = algorithm_summary.get("comparison_eval")
        comparison_eval_mapping = dict(comparison_eval or {}) if isinstance(comparison_eval, Mapping) else {}
        metric_name = str(comparison_eval_mapping.get("metric_name", "final_policy_objective"))
        metric_value = _float_or_none(
            comparison_eval_mapping.get("metric_value", algorithm_summary.get("final_policy_objective"))
        )
        rows.append(
            _base_row(
                track=track,
                project=project,
                variant=str(algorithm_name),
                config_path=config_path,
                result=result,
                requested_device="cpu",
                resolved_device="cpu",
                setup_time_s=_float_or_none(timing.get("reference_prep_time_s")),
                offline_time_s=_float_or_none(timing.get("offline_time_s")),
                online_time_s=_float_or_none(timing.get("online_time_s")),
                total_time_s=_sum_optional_floats(
                    timing.get("reference_prep_time_s"),
                    timing.get("offline_time_s"),
                    timing.get("online_time_s"),
                ),
                status=normalize_status(result.get("status"), fallback="completed"),
                metric_name=metric_name,
                metric_value=metric_value,
                episodes_to_within_1pct=_int_or_none(convergence_mapping.get("episodes_to_within_1pct")),
                best_metric=None,
                episodes_ran=_int_or_none(result.get("config", {}).get("episodes") if isinstance(result.get("config"), Mapping) else None),
                budget_alpha=_float_or_none(comparison_eval_mapping.get("budget_alpha")),
                extra_fields={
                    "dataset_mode": result.get("dataset_mode"),
                    "evaluation_contract": result.get("evaluation_contract"),
                    "time_contract": result.get("time_contract"),
                    "training_device_requested": result.get("training_device_requested", "cpu"),
                    "training_device_resolved": result.get("training_device_resolved", "cpu"),
                    "online_eval_device_requested": result.get("online_eval_device_requested", "cpu"),
                    "online_eval_device_resolved": result.get("online_eval_device_resolved", "cpu"),
                    "cpu_after_load_eval_time_s": _float_or_none(
                        (result.get("timing") or {}).get("cpu_after_load_eval_time_s")
                        if isinstance(result.get("timing"), Mapping)
                        else None
                    ),
                    "device_note": result.get("device_note", "table_based_rl_cpu_only"),
                },
            )
        )
    return rows


def _map_segac_result(*, track: str, project: str, config_path: Path, result: Mapping[str, object]) -> dict[str, object]:
    timing = dict(result.get("timing") or {})
    requested_device = str(result.get("requested_device", "auto"))
    resolved_device = str(result.get("resolved_device", requested_device))
    return _base_row(
        track=track,
        project=project,
        variant=str(result.get("policy_mode", "SE-GAC")),
        config_path=config_path,
        result=result,
        requested_device=requested_device,
        resolved_device=resolved_device,
        setup_time_s=None,
        offline_time_s=_float_or_none(timing.get("offline_time_s")),
        online_time_s=_float_or_none(timing.get("online_time_s")),
        total_time_s=_float_or_none(timing.get("total_time_s")),
        status=normalize_status(result.get("status"), fallback="completed"),
        metric_name="mean_score",
        metric_value=_float_or_none(result.get("mean_score")),
        episodes_to_within_1pct=None,
        best_metric=_float_or_none(result.get("best_metric")),
        episodes_ran=_int_or_none(result.get("episodes_ran")),
        budget_alpha=_float_or_none(result.get("budget_alpha")),
        extra_fields={
            "dataset_mode": result.get("dataset_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
            "training_device_requested": result.get("training_device_requested", requested_device),
            "training_device_resolved": result.get("training_device_resolved", resolved_device),
            "online_eval_device_requested": result.get("online_eval_device_requested"),
            "online_eval_device_resolved": result.get("online_eval_device_resolved"),
            "cpu_after_load_eval_time_s": _float_or_none(timing.get("cpu_after_load_eval_time_s")),
            "device_note": result.get("device_note"),
        },
    )


def _map_gp4_result(*, track: str, project: str, config_path: Path, result: Mapping[str, object]) -> dict[str, object]:
    return _base_row(
        track=track,
        project=project,
        variant=str(result.get("algorithm", "GP4")),
        config_path=config_path,
        result=result,
        requested_device="cpu",
        resolved_device="cpu",
        setup_time_s=_float_or_none(timing.get("setup_time_s")),
        offline_time_s=_float_or_none(timing.get("offline_time_s")),
        online_time_s=_float_or_none(timing.get("online_time_s")),
        total_time_s=_float_or_none(timing.get("total_time_s")),
        status=normalize_status(result.get("status"), fallback="completed"),
        metric_name="on_time_arrival_probability",
        metric_value=_float_or_none(result.get("on_time_arrival_probability")),
        episodes_to_within_1pct=None,
        best_metric=None,
        episodes_ran=None,
        budget_alpha=None,
        extra_fields={
            "dataset_mode": result.get("dataset_mode"),
            "distribution_mode": result.get("distribution_mode"),
            "variance_source": result.get("variance_source"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
            "graph_name": result.get("graph_name"),
            "decision_value": _float_or_none(result.get("decision_value")),
            "selected_edge_id": _int_or_none(result.get("selected_edge_id")),
            "time_budget": _float_or_none(result.get("time_budget")),
            "sample_count": _int_or_none(result.get("sample_count")),
        },
    )


def _map_ge_ddrl_result(*, track: str, project: str, config_path: Path, result: Mapping[str, object]) -> dict[str, object]:
    timing = dict(result.get("timing") or {})
    requested_device = str(result.get("requested_device", "auto"))
    resolved_device = str(result.get("resolved_device", requested_device))
    return _base_row(
        track=track,
        project=project,
        variant=str(result.get("policy_backend", result.get("algorithm", "GE-DDRL"))),
        config_path=config_path,
        result=result,
        requested_device=requested_device,
        resolved_device=resolved_device,
        setup_time_s=None,
        offline_time_s=_float_or_none(result.get("offline_time_s")),
        online_time_s=_float_or_none(result.get("online_time_s")),
        total_time_s=_float_or_none(result.get("total_time_s")),
        status=normalize_status(result.get("status"), fallback="completed"),
        metric_name=str(result.get("metric_name", "success_rate")),
        metric_value=_float_or_none(result.get("metric_value")),
        episodes_to_within_1pct=None,
        best_metric=None,
        episodes_ran=None,
        budget_alpha=None,
        extra_fields={
            "dataset_mode": result.get("dataset_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
            "rsp_type": result.get("rsp_type"),
            "rsp_parameter": _float_or_none(result.get("rsp_parameter")),
            "sample_count": _int_or_none(result.get("sample_count")),
            "origin_selection_mode": result.get("origin_selection_mode"),
            "candidate_origin_count": _int_or_none(result.get("candidate_origin_count")),
            "policy_backend": result.get("policy_backend"),
            "embedding_backend": result.get("embedding_backend"),
            "decision_step_count": _int_or_none(result.get("decision_step_count")),
            "train_episodes": _int_or_none(result.get("train_episodes")),
            "planned_mean_time": _float_or_none(result.get("planned_mean_time")),
            "time_budget": _float_or_none(result.get("time_budget")),
            "network_node_count": _int_or_none(result.get("network_node_count")),
            "network_edge_count": _int_or_none(result.get("network_edge_count")),
            "training_device_requested": result.get("training_device_requested", requested_device),
            "training_device_resolved": result.get("training_device_resolved", resolved_device),
            "online_eval_device_requested": result.get("online_eval_device_requested"),
            "online_eval_device_resolved": result.get("online_eval_device_resolved"),
            "cpu_after_load_eval_time_s": _float_or_none(timing.get("cpu_after_load_eval_time_s")),
            "device_note": result.get("device_note"),
        },
    )


def _base_row(
    *,
    track: str,
    project: str,
    variant: str,
    config_path: Path,
    result: Mapping[str, object],
    requested_device: str,
    resolved_device: str,
    setup_time_s: float | None,
    offline_time_s: float | None,
    online_time_s: float | None,
    total_time_s: float | None,
    status: str,
    metric_name: str,
    metric_value: float | None,
    episodes_to_within_1pct: int | None,
    best_metric: float | None,
    episodes_ran: int | None,
    budget_alpha: float | None,
    extra_fields: Mapping[str, object] | None = None,
) -> dict[str, object]:
    row = {
        "schema_version": SCHEMA_VERSION,
        "track": track,
        "benchmark_name": None,
        "environment_name": None,
        "track_group": None,
        "paper_role": None,
        "maturity_level": None,
        "project": project,
        "algorithm": variant,
        "variant": variant,
        "run_name": result.get("run_name"),
        "scenario": result.get("scenario"),
        "origin": _int_or_none(result.get("origin")),
        "destination": _int_or_none(result.get("destination")),
        "zeta": _float_or_none(result.get("zeta")),
        "seed": _int_or_none(result.get("seed")),
        "requested_device": requested_device,
        "resolved_device": resolved_device,
        "training_device_requested": requested_device,
        "training_device_resolved": resolved_device,
        "online_eval_device_requested": None,
        "online_eval_device_resolved": None,
        "setup_time_s": setup_time_s,
        "offline_time_s": offline_time_s,
        "online_time_s": online_time_s,
        "total_time_s": total_time_s,
        "cpu_after_load_eval_time_s": None,
        "status": normalize_status(status, fallback="completed"),
        "comparison_metric_name": UNIFIED_COMPARISON_METRIC_NAME,
        "metric_name": metric_name,
        "native_metric_name": metric_name,
        "metric_direction": _metric_direction(metric_name),
        "metric_semantics": _metric_semantics(metric_name),
        "metric_value": metric_value,
        "episodes_to_within_1pct": episodes_to_within_1pct,
        "best_metric": best_metric,
        "episodes_ran": episodes_ran,
        "budget_alpha": budget_alpha,
        "device_note": None,
        "config_path": str(config_path),
    }
    if extra_fields:
        row.update(extra_fields)
    return row


def _float_or_none(value: object) -> float | None:
    if value is None:
        return None
    return float(value)


def _int_or_none(value: object) -> int | None:
    if value is None:
        return None
    return int(value)


def _sum_optional_floats(*values: object) -> float | None:
    numeric_values = [_float_or_none(value) for value in values]
    present_values = [value for value in numeric_values if value is not None]
    if not present_values:
        return None
    return float(sum(present_values))
