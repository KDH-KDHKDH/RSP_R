from __future__ import annotations

import csv
import inspect
import json
import math
from pathlib import Path
from time import perf_counter
from typing import Mapping, Union

import numpy as np

from fma_r.algo.fma import run_baseline_fma, run_rfma_reproduction
from fma_r.app.config import PROJECT_ROOT, load_matrix_config, load_run_config, merge_run_config_with_overrides
from fma_r.app.runlog import create_run_logger


def execute_single_config(
    config: Mapping[str, object],
    *,
    baseline_module=None,
    rng=None,
) -> dict[str, object]:
    resolved_config = merge_run_config_with_overrides(config, {})
    if str(resolved_config["mode"]) != "single":
        raise ValueError("execute_single_config requires mode=single")
    output = dict(resolved_config["output"])
    result_path = Path(str(output["result_path"]))
    log_dir = Path(str(output["log_dir"]))
    log_dir.mkdir(parents=True, exist_ok=True)
    result_path.parent.mkdir(parents=True, exist_ok=True)

    with create_run_logger(
        mode="single",
        run_name=str(resolved_config["run_name"]),
        output=output,
        name_token=str(resolved_config["run_name"]),
        map_name=str(resolved_config["map_name"]),
    ) as logger:
        logger.log(
            "run_start",
            algorithm="FMA_COMPARE",
            mode="single",
            run_name=resolved_config["run_name"],
            scenario=resolved_config.get("scenario_name", resolved_config.get("map_name")),
            map_name=resolved_config["map_name"],
            origin=int(resolved_config["origin"]),
            destination=int(resolved_config["destination"]),
            kappa=float(resolved_config["kappa"]),
            tf=float(resolved_config["tf"]),
            K=int(resolved_config["K"]),
            seed=int(resolved_config["seed"]),
            config_path=resolved_config["config_path"],
            output_path=result_path,
        )
        result = _run_single_case(
            resolved_config,
            baseline_module=baseline_module,
            rng=rng,
            logger=logger,
        )
        result["result_path"] = result_path.as_posix()
        result["log_path"] = logger.log_path.as_posix()
        with result_path.open("w", encoding="utf-8") as result_fp:
            json.dump(result, result_fp, ensure_ascii=False, indent=2)
        logger.log("result_written", result_path=result_path, log_path=logger.log_path)
        logger.log(
            "run_done",
            result_path=result_path,
            log_path=logger.log_path,
            metric_name=result["metric_name"],
            metric_value=float(result["metric_value"]),
            total_time_s=float(result["timing"]["total_time_s"]),
        )
        return result


def run_single(
    config: Union[str, Path, Mapping[str, object]],
    baseline_module=None,
    rng=None,
) -> dict[str, object]:
    resolved_config = config if isinstance(config, Mapping) else load_run_config(config)
    return execute_single_config(resolved_config, baseline_module=baseline_module, rng=rng)


def run_batch(
    config: Union[str, Path, Mapping[str, object]],
    *,
    baseline_module=None,
    rng_factory=None,
) -> dict[str, object]:
    resolved_config = config if isinstance(config, Mapping) else load_run_config(config)
    resolved_config = merge_run_config_with_overrides(resolved_config, {})
    if str(resolved_config["mode"]) != "batch":
        raise ValueError("run_batch requires mode=batch")

    output = dict(resolved_config["output"])
    result_path = Path(str(output["result_path"]))
    csv_path = Path(str(output["csv_path"] or result_path.with_suffix(".csv")))
    log_dir = Path(str(output["log_dir"]))
    result_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    od_pairs = list(resolved_config["od_pairs"])
    with create_run_logger(
        mode="batch",
        run_name=str(resolved_config["run_name"]),
        output=output,
        name_token=str(resolved_config["run_name"]),
        map_name=str(resolved_config["map_name"]),
    ) as logger:
        logger.log(
            "run_start",
            algorithm="FMA_COMPARE",
            mode="batch",
            run_name=resolved_config["run_name"],
            scenario=resolved_config.get("scenario_name", resolved_config.get("map_name")),
            map_name=resolved_config["map_name"],
            pair_count=len(od_pairs),
            kappa=float(resolved_config["kappa"]),
            tf=float(resolved_config["tf"]),
            K=int(resolved_config["K"]),
            seed=int(resolved_config["seed"]),
            seed_stride=int(resolved_config["seed_stride"]),
            config_path=resolved_config["config_path"],
            output_path=result_path,
        )
        records: list[dict[str, object]] = []
        for pair_index, pair in enumerate(od_pairs):
            origin = int(pair[0])
            destination = int(pair[1])
            effective_seed = int(resolved_config["seed"]) + pair_index * int(resolved_config["seed_stride"])
            logger.log(
                "pair_start",
                pair_index=pair_index,
                origin=origin,
                destination=destination,
                effective_seed=effective_seed,
            )
            pair_rng = rng_factory(pair_index, origin, destination, effective_seed) if rng_factory is not None else None
            pair_config = merge_run_config_with_overrides(
                resolved_config,
                {
                    "mode": "single",
                    "origin": origin,
                    "destination": destination,
                    "seed": effective_seed,
                },
            )
            single_result = _run_single_case(
                pair_config,
                baseline_module=baseline_module,
                rng=pair_rng,
                logger=None,
            )
            record = {
                "schema_version": single_result["schema_version"],
                "algorithm": single_result["algorithm"],
                "run_name": str(resolved_config["run_name"]),
                "scenario": single_result["scenario"],
                "pair_index": pair_index,
                "origin": origin,
                "destination": destination,
                "seed": effective_seed,
                "map_name": single_result["map_name"],
                "kappa": single_result["kappa"],
                "tf": single_result["tf"],
                "K": single_result["K"],
                "metric_name": single_result["metric_name"],
                "metric_value": single_result["metric_value"],
                "baseline_metric_value": single_result["baseline"]["prob_true"],
                "reference_time_s": single_result["timing"]["reference_time_s"],
                "reproduction_time_s": single_result["timing"]["reproduction_time_s"],
                "offline_time_s": single_result["timing"]["offline_time_s"],
                "total_time_s": single_result["timing"]["total_time_s"],
                "status": single_result["status"],
                "dataset_mode": single_result["dataset_mode"],
                "variance_mode": single_result["variance_mode"],
                "evaluation_contract": single_result["evaluation_contract"],
                "time_contract": single_result["time_contract"],
                "prob_true_diff": single_result["diff"]["prob_true_diff"],
                "g_delay_bound_diff": single_result["diff"]["g_delay_bound_diff"],
                "on_time_lower_diff": single_result["diff"]["on_time_lower_diff"],
                "baseline_node_path": single_result["baseline"]["node_path"],
                "reproduction_node_path": single_result["reproduction"]["node_path"],
            }
            records.append(record)
            logger.log(
                "pair_done",
                pair_index=pair_index,
                origin=origin,
                destination=destination,
                effective_seed=effective_seed,
                metric_name=record["metric_name"],
                metric_value=float(record["metric_value"]),
                total_time_s=float(record["total_time_s"]),
            )

        summary = _build_batch_summary(records)
        result = {
            "schema_version": "fma_r.v1",
            "algorithm": "FMA_COMPARE",
            "mode": "batch",
            "run_name": resolved_config["run_name"],
            "scenario": resolved_config.get("scenario_name", resolved_config.get("map_name")),
            "map_name": resolved_config["map_name"],
            "kappa": float(resolved_config["kappa"]),
            "tf": float(resolved_config["tf"]),
            "K": int(resolved_config["K"]),
            "seed": int(resolved_config["seed"]),
            "seed_stride": int(resolved_config["seed_stride"]),
            "config_path": resolved_config["config_path"],
            "scenario_path": resolved_config["scenario_path"],
            "preset_path": resolved_config["preset_path"],
            **_comparison_contract_payload(resolved_config),
            "record_count": len(records),
            "timing": {
                "setup_time_s": 0.0,
                "reference_time_s": summary["total_reference_time_s"],
                "reproduction_time_s": summary["total_reproduction_time_s"],
                "offline_time_s": summary["total_reproduction_time_s"],
                "online_time_s": None,
                "total_time_s": summary["total_time_s"],
            },
            "summary": summary,
            "records": records,
            "result_path": result_path.as_posix(),
            "csv_path": csv_path.as_posix(),
            "log_path": logger.log_path.as_posix(),
        }
        _write_json(result_path, result)
        _write_csv(csv_path, records)
        logger.log("result_written", result_path=result_path, csv_path=csv_path, log_path=logger.log_path)
        logger.log(
            "run_done",
            result_path=result_path,
            csv_path=csv_path,
            log_path=logger.log_path,
            record_count=len(records),
            metric_name=summary["metric_name"],
            mean_metric_value=float(summary["mean_metric_value"]),
            total_time_s=float(summary["total_time_s"]),
        )
        return result


def run_matrix(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    resolved_config = config if isinstance(config, Mapping) else load_matrix_config(config)
    output = dict(resolved_config["output"])
    result_path = Path(str(output["result_path"]))
    log_dir = Path(str(output["log_dir"]))
    result_path.parent.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    with create_run_logger(
        mode="matrix",
        run_name=str(resolved_config["matrix_name"]),
        output=output,
        name_token=str(resolved_config["matrix_name"]),
        map_name=str(resolved_config["matrix_name"]),
    ) as logger:
        logger.log(
            "run_start",
            algorithm="FMA_COMPARE",
            mode="matrix",
            run_name=resolved_config["matrix_name"],
            matrix_name=resolved_config["matrix_name"],
            batch_run_count=len(resolved_config["run_paths"]),
            config_path=resolved_config["config_path"],
            output_path=result_path,
        )
        rows: list[dict[str, object]] = []
        for run_index, run_path in enumerate(resolved_config["run_paths"]):
            batch_result = run_batch(run_path)
            summary = dict(batch_result["summary"])
            row = {
                "batch_index": run_index,
                "run_name": batch_result["run_name"],
                "scenario": batch_result["scenario"],
                "map_name": batch_result["map_name"],
                "kappa": batch_result["kappa"],
                "tf": batch_result["tf"],
                "K": batch_result["K"],
                "record_count": batch_result["record_count"],
                "metric_name": summary["metric_name"],
                "mean_metric_value": summary["mean_metric_value"],
                "std_metric_value": summary["std_metric_value"],
                "mean_offline_time_s": summary["mean_reproduction_time_s"],
                "mean_total_time_s": summary["mean_total_time_s"],
                "batch_result_path": batch_result["result_path"],
                "dataset_mode": batch_result["dataset_mode"],
                "variance_mode": batch_result["variance_mode"],
                "evaluation_contract": batch_result["evaluation_contract"],
                "time_contract": batch_result["time_contract"],
            }
            rows.append(row)
            logger.log(
                "matrix_cell_done",
                batch_index=run_index,
                run_name=row["run_name"],
                metric_name=row["metric_name"],
                mean_metric_value=float(row["mean_metric_value"]),
                batch_result_path=row["batch_result_path"],
            )
        result = {
            "schema_version": "fma_r.v1",
            "algorithm": "FMA_COMPARE",
            "mode": "matrix",
            "matrix_name": resolved_config["matrix_name"],
            "config_path": resolved_config["config_path"],
            "rows": rows,
            "result_path": result_path.as_posix(),
            "log_path": logger.log_path.as_posix(),
        }
        _write_json(result_path, result)
        logger.log("result_written", result_path=result_path, log_path=logger.log_path)
        logger.log(
            "run_done",
            result_path=result_path,
            log_path=logger.log_path,
            row_count=len(rows),
        )
        return result


def _run_single_case(
    config: Mapping[str, object],
    *,
    baseline_module=None,
    rng=None,
    logger=None,
) -> dict[str, object]:
    np.random.seed(int(config["seed"]))
    scenario_name = config.get("scenario_name", config.get("map_name"))
    network_csv_path = _resolve_network_csv_path(config)
    variance_mode = _infer_variance_mode(str(config["map_name"]))
    if logger is not None:
        logger.log("baseline_start", map_name=config["map_name"])
    baseline_started = perf_counter()
    baseline = run_baseline_fma(
        project_root=PROJECT_ROOT,
        map_name=str(config["map_name"]),
        origin=int(config["origin"]),
        destination=int(config["destination"]),
        kappa=float(config["kappa"]),
        tf=float(config["tf"]),
        K=int(config["K"]),
        baseline_module=baseline_module,
        logger=logger,
    )
    baseline_time_s = perf_counter() - baseline_started
    if logger is not None:
        logger.log(
            "baseline_done",
            budget=float(baseline["T"]),
            prob_true=float(baseline["prob_true"]),
            g_delay_bound=float(baseline["g_delay_bound"]),
            node_path=baseline["node_path"],
        )
    variance = baseline.pop("variance")

    if logger is not None:
        logger.log("reproduction_start", budget=float(baseline["T"]))
    reproduction_started = perf_counter()
    reproduction_kwargs = {
        "project_root": PROJECT_ROOT,
        "map_name": str(config["map_name"]),
        "origin": int(config["origin"]),
        "destination": int(config["destination"]),
        "budget": float(baseline["T"]),
        "kappa": float(config["kappa"]),
        "K": int(config["K"]),
        "variance": variance,
        "rng": rng,
    }
    if network_csv_path is not None and _accepts_parameter(run_rfma_reproduction, "network_csv_path"):
        reproduction_kwargs["network_csv_path"] = network_csv_path
    if _accepts_parameter(run_rfma_reproduction, "logger"):
        reproduction_kwargs["logger"] = logger
    reproduction = run_rfma_reproduction(**reproduction_kwargs)
    reproduction_time_s = perf_counter() - reproduction_started
    if logger is not None:
        logger.log(
            "reproduction_done",
            prob_true=float(reproduction["metrics"]["on_time_true"]),
            g_delay_bound=float(reproduction["metrics"]["delay_bound"]),
            on_time_lower=float(reproduction["metrics"]["on_time_lower"]),
            node_path=reproduction["node_path"],
        )

    diff = {
        "prob_true_diff": reproduction["metrics"]["on_time_true"] - baseline["prob_true"],
        "g_delay_bound_diff": reproduction["metrics"]["delay_bound"] - baseline["g_delay_bound"],
        "on_time_lower_diff": reproduction["metrics"]["on_time_lower"] - baseline["on_time_lower"],
    }
    result = {
        "schema_version": "fma_r.v1",
        "algorithm": "FMA_COMPARE",
        "mode": "single",
        "run_name": config["run_name"],
        "scenario": scenario_name,
        "map_name": config["map_name"],
        "origin": int(config["origin"]),
        "destination": int(config["destination"]),
        "kappa": float(config["kappa"]),
        "tf": float(config["tf"]),
        "K": int(config["K"]),
        "seed": int(config["seed"]),
        "config_path": config["config_path"],
        "scenario_path": config["scenario_path"],
        "preset_path": config["preset_path"],
        **_comparison_contract_payload(config, network_csv_path=network_csv_path),
        "variance_mode": variance_mode,
        "metric_name": "prob_true",
        "metric_value": float(reproduction["metrics"]["on_time_true"]),
        "status": "completed",
        "timing": {
            "setup_time_s": 0.0,
            "reference_time_s": baseline_time_s,
            "reproduction_time_s": reproduction_time_s,
            "offline_time_s": reproduction_time_s,
            "online_time_s": None,
            "total_time_s": baseline_time_s + reproduction_time_s,
        },
        "baseline": {
            "budget": float(baseline["T"]),
            "time_s": float(baseline["time_s"]),
            "prob_true": float(baseline["prob_true"]),
            "g_delay_bound": float(baseline["g_delay_bound"]),
            "on_time_lower": float(baseline["on_time_lower"]),
            "node_path": [int(node) for node in baseline["node_path"]],
        },
        "reproduction": {
            "time_s": float(reproduction["time_s"]),
            "node_path": [int(node) for node in reproduction["node_path"]],
            "metrics": {
                "prob_true": float(reproduction["metrics"]["on_time_true"]),
                "g_delay_bound": float(reproduction["metrics"]["delay_bound"]),
                "on_time_lower": float(reproduction["metrics"]["on_time_lower"]),
            },
        },
        "diff": diff,
        "result_path": None,
        "log_path": None,
    }
    return result


def _comparison_contract_payload(
    config: Mapping[str, object],
    *,
    network_csv_path: Path | None = None,
) -> dict[str, object]:
    dataset_mode = "fma_network_csv"
    if network_csv_path is not None and network_csv_path == (PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "edges.csv").resolve():
        dataset_mode = "root_siouxfalls_canonical_edges"
    return {
        "dataset_mode": dataset_mode,
        "evaluation_contract": "baseline_reference_plus_reproduction_recompute",
        "time_contract": "offline_is_reproduction_total_includes_reference",
    }


def _resolve_network_csv_path(config: Mapping[str, object]) -> Path | None:
    raw_path = config.get("network_csv_path")
    if raw_path in (None, ""):
        return None
    candidate = Path(str(raw_path))
    if candidate.is_absolute():
        return candidate
    repo_relative = (PROJECT_ROOT.parent / candidate).resolve()
    if repo_relative.exists():
        return repo_relative
    return (PROJECT_ROOT / candidate).resolve()


def _infer_variance_mode(map_name: str) -> str:
    variance_path = PROJECT_ROOT / "Networks" / map_name / "variance.npy"
    if variance_path.exists():
        return "variance_npy"
    return "randomized_from_kappa"


def _write_json(output_path: Path, payload: Mapping[str, object]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_csv(output_path: Path, records: list[dict[str, object]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not records:
        raise ValueError("cannot write CSV for empty record list")
    fieldnames = [
        "schema_version",
        "algorithm",
        "run_name",
        "scenario",
        "pair_index",
        "origin",
        "destination",
        "seed",
        "map_name",
        "kappa",
        "tf",
        "K",
        "metric_name",
        "metric_value",
        "baseline_metric_value",
        "reference_time_s",
        "reproduction_time_s",
        "offline_time_s",
        "total_time_s",
        "status",
        "dataset_mode",
        "variance_mode",
        "evaluation_contract",
        "time_contract",
        "prob_true_diff",
        "g_delay_bound_diff",
        "on_time_lower_diff",
        "baseline_node_path",
        "reproduction_node_path",
    ]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(record)


def _build_batch_summary(records: list[dict[str, object]]) -> dict[str, object]:
    if not records:
        raise ValueError("cannot summarize empty FMA_R batch records")
    metric_values = [float(record["metric_value"]) for record in records]
    reference_times = [float(record["reference_time_s"]) for record in records]
    reproduction_times = [float(record["reproduction_time_s"]) for record in records]
    total_times = [float(record["total_time_s"]) for record in records]
    prob_true_diffs = [float(record["prob_true_diff"]) for record in records]
    return {
        "schema_version": "fma_r.v1",
        "metric_name": str(records[0]["metric_name"]),
        "record_count": len(records),
        "od_pair_count": len({(record["origin"], record["destination"]) for record in records}),
        "mean_metric_value": _mean(metric_values),
        "std_metric_value": _std(metric_values),
        "mean_prob_true_diff": _mean(prob_true_diffs),
        "std_prob_true_diff": _std(prob_true_diffs),
        "total_reference_time_s": sum(reference_times),
        "mean_reference_time_s": _mean(reference_times),
        "total_reproduction_time_s": sum(reproduction_times),
        "mean_reproduction_time_s": _mean(reproduction_times),
        "mean_total_time_s": _mean(total_times),
        "total_time_s": sum(total_times),
    }


def _mean(values: list[float]) -> float:
    return float(sum(values) / len(values))


def _std(values: list[float]) -> float:
    mean_value = _mean(values)
    variance = sum((float(value) - mean_value) ** 2 for value in values) / len(values)
    return float(math.sqrt(max(variance, 0.0)))


def _accepts_parameter(callable_obj, parameter_name: str) -> bool:
    try:
        signature = inspect.signature(callable_obj)
    except (TypeError, ValueError):
        return False
    return parameter_name in signature.parameters
