from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
from typing import Mapping, Union

from gp4_r.algo.gp4 import run_gp4_single
from gp4_r.app.config import load_matrix_config, load_run_config
from gp4_r.app.runlog import create_run_logger
from gp4_r.eval.io import load_graph



def _write_json(path: Path, payload: Mapping[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")



def _resolve_result_path(output: Mapping[str, object], fallback: str) -> Path:
    return Path(str(output.get("result_path", fallback)))


def _resolve_batch_single_result_path(
    *,
    output: Mapping[str, object],
    run_name: str,
    idx: int,
    origin: int,
    destination: int,
) -> str:
    result_path_pattern = output.get("result_path_pattern")
    if result_path_pattern is not None:
        pattern = str(result_path_pattern)
        return pattern.format(
            run_name=run_name,
            idx=idx,
            origin=origin,
            destination=destination,
        )
    return f"GP4_R/artifacts/tuning/{run_name}.json"



def run_single(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "single":
        raise ValueError("run_single requires mode=single")

    output = dict(payload.get("output", {}))
    result_path = _resolve_result_path(output, "GP4_R/artifacts/official/single.json")
    logger = create_run_logger(str(payload["run_name"]), "single", output)

    t0 = perf_counter()
    graph = load_graph(payload)
    t_build = perf_counter() - t0

    logger.log(
        "run_start",
        run_name=payload["run_name"],
        mode="single",
        config_path=payload.get("config_path"),
        origin=payload.get("origin"),
        destination=payload.get("destination"),
        zeta=payload.get("zeta"),
    )

    t1 = perf_counter()
    gp4_result = run_gp4_single(payload, graph)
    t_algo = perf_counter() - t1

    result = {
        "schema_version": "gp4_r.v1",
        "algorithm": str(payload.get("algorithm", "GP4")),
        "mode": "single",
        "run_name": str(payload["run_name"]),
        "scenario": str(payload.get("scenario_name", "unknown")),
        "origin": int(payload.get("origin", 0)),
        "destination": int(payload.get("destination", 0)),
        "zeta": float(payload.get("zeta", 1.0)),
        "on_time_arrival_probability": float(gp4_result["on_time_arrival_probability"]),
        "offline_time_s": float(t_build + t_algo),
        "online_time_s": 0.0,
        "total_time_s": float(t_build + t_algo),
        "dataset_mode": str(payload.get("dataset_mode", "unknown")),
        "distribution_mode": str(gp4_result.get("distribution_mode", payload.get("distribution_mode", "unknown"))),
        "variance_source": str(payload.get("variance_source", graph.variance_source)),
        "evaluation_contract": str(gp4_result["evaluation_contract"]),
        "time_contract": "offline_equals_total_phase1_single",
        "config_path": str(payload.get("config_path", "")),
        "selected_edge_id": int(gp4_result["selected_edge_id"]),
        "selected_path_edge_ids": list(gp4_result["selected_path_edge_ids"]),
        "baseline_shortest_path": list(gp4_result["baseline_shortest_path"]),
        "decision_value": float(gp4_result["decision_value"]),
        "candidate_scores": list(gp4_result["candidate_scores"]),
        "time_budget": float(gp4_result["time_budget"]),
        "sample_count": int(gp4_result["sample_count"]),
        "graph_name": graph.graph_name,
        "graph_variance_source": graph.variance_source,
        "result_path": result_path.as_posix(),
        "log_path": logger.log_path.as_posix(),
    }

    _write_json(result_path, result)
    logger.log(
        "run_done",
        result_path=result_path.as_posix(),
        on_time_arrival_probability=result["on_time_arrival_probability"],
        selected_edge_id=result["selected_edge_id"],
        total_time_s=result["total_time_s"],
    )
    return result



def run_batch(config: Union[str, Path, Mapping[str, object]]) -> dict[str, object]:
    payload = load_run_config(config) if not isinstance(config, Mapping) else dict(config)
    if str(payload.get("mode")) != "batch":
        raise ValueError("run_batch requires mode=batch")

    records = []
    seen_result_paths: set[str] = set()
    pairs = payload.get("od_pairs", [])
    for idx, pair in enumerate(pairs):
        single_payload = dict(payload)
        single_payload["mode"] = "single"
        single_payload["origin"] = int(pair[0])
        single_payload["destination"] = int(pair[1])
        single_payload["run_name"] = f"{payload['run_name']}_{idx}"
        single_payload["output"] = dict(payload.get("output", {}))
        single_result_path = _resolve_batch_single_result_path(
            output=single_payload["output"],
            run_name=str(single_payload["run_name"]),
            idx=idx,
            origin=int(single_payload["origin"]),
            destination=int(single_payload["destination"]),
        )
        if single_result_path in seen_result_paths:
            raise ValueError(
                "batch result path collision detected: "
                f"{single_result_path}. configure output.result_path_pattern to ensure uniqueness."
            )
        seen_result_paths.add(single_result_path)
        single_payload["output"]["result_path"] = single_result_path
        records.append(run_single(single_payload))

    mean_prob = 0.0
    mean_offline = 0.0
    if records:
        mean_prob = sum(float(item["on_time_arrival_probability"]) for item in records) / len(records)
        mean_offline = sum(float(item["offline_time_s"]) for item in records) / len(records)

    result = {
        "schema_version": "gp4_r.v1",
        "algorithm": str(payload.get("algorithm", "GP4")),
        "mode": "batch",
        "run_name": str(payload["run_name"]),
        "scenario": str(payload.get("scenario_name", "unknown")),
        "dataset_mode": str(payload.get("dataset_mode", "unknown")),
        "distribution_mode": str(payload.get("distribution_mode", "unknown")),
        "record_count": len(records),
        "summary": {
            "metric_name": "on_time_arrival_probability",
            "mean_metric_value": float(mean_prob),
            "mean_offline_time_s": float(mean_offline),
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
    for run_path in payload["run_paths"]:
        run_payload = load_run_config(run_path)
        mode = str(run_payload.get("mode"))
        if mode == "single":
            row_result = run_single(run_payload)
        elif mode == "batch":
            row_result = run_batch(run_payload)
        else:
            raise ValueError(f"unsupported mode in matrix run list: {mode}")
        row = {
            "run_name": run_payload["run_name"],
            "mode": mode,
            "result": row_result,
        }
        if mode == "batch":
            row["mean_metric_value"] = float(row_result["summary"]["mean_metric_value"])
            row["record_count"] = int(row_result["record_count"])
        elif mode == "single":
            row["mean_metric_value"] = float(row_result["on_time_arrival_probability"])
            row["record_count"] = 1
        rows.append(row)

    return {
        "schema_version": "gp4_r.v1",
        "algorithm": "GP4",
        "mode": "matrix",
        "matrix_name": payload["matrix_name"],
        "row_count": len(rows),
        "rows": rows,
    }
