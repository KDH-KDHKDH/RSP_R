from __future__ import annotations

import csv
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import os
from pathlib import Path
from time import perf_counter

import numpy as np

from segac_r.algo.segac_trainer import EarlyStopController, GeneralizedAC
from segac_r.app.config import load_matrix_config, load_run_config
from segac_r.app.runlog import create_run_logger
from segac_r.app.runner import _attach_benchmark_report, _benchmark_report_path, _standardize_timing, run_single
from segac_r.eval.env import Env
from segac_r.eval.map_info import MapInfo
from utils.reporting import format_od, format_ods, mean_score
from utils.runtime import checkpoint_paths, parse_early_stop_config, parse_ods_config, resolve_device
from utils.torch_utils import set_seed

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent


def _ensure_env_for_od(env: Env, origin: int, destination: int, max_steps: int) -> Env:
    env.all_reset(origin=origin, destination=destination, max_steps=max_steps)
    return env


def _get_t_let(env: Env, origin: int) -> float:
    t_let = float(env.LET_cost[int(origin) - 1])
    if not (0.0 < t_let < 1e12):
        raise ValueError(f"Invalid t_LET={t_let:.6f} for origin={origin}.")
    return t_let


def _resolve_dataset_csv(config: dict) -> str:
    dataset_cfg = config["dataset"]
    explicit_path = dataset_cfg.get("csv_path")
    if not explicit_path:
        raise ValueError("SEGAC_R formal runs require dataset.csv_path from repository root data; project-local maps fallback has been removed")
    candidate = Path(str(explicit_path))
    if candidate.is_absolute():
        csv_path = candidate.resolve()
    else:
        csv_path = (REPO_ROOT / candidate).resolve()
    if not csv_path.exists():
        raise FileNotFoundError(f"csv not found: {csv_path}")
    datasets_root = (REPO_ROOT / "data" / "datasets").resolve()
    if datasets_root not in csv_path.parents:
        raise ValueError(f"SEGAC_R formal runs only accept repository root datasets under {datasets_root}: {csv_path}")
    return csv_path.as_posix()


def _resolve_dataset_mode(*, csv_path: str) -> str:
    resolved = Path(csv_path).resolve()
    if resolved == (REPO_ROOT / "data" / "datasets" / "siouxfalls" / "edges.csv").resolve():
        return "root_siouxfalls_canonical_edges"
    if (REPO_ROOT / "data" / "datasets" / "chengdu").resolve() in resolved.parents:
        return "root_chengdu_canonical_edges"
    if resolved == (REPO_ROOT / "data" / "datasets" / "anaheim" / "edges.csv").resolve():
        return "root_anaheim_canonical_edges"
    return "root_shared_dataset_edges"


def _eval_one_od(
    trainer: GeneralizedAC,
    env: Env,
    origin: int,
    destination: int,
    max_steps: int,
    alpha: float,
    num_eval: int,
    epi_size: int,
    logger=None,
) -> tuple[float, Env]:
    env = _ensure_env_for_od(env, origin=origin, destination=destination, max_steps=max_steps)
    trainer.env = env
    time_budget = float(alpha) * _get_t_let(env, origin=origin)
    trainer.modify_time_budget(time_budget)
    scores = trainer.eval(num_eval=num_eval, epi_size=epi_size, tag=f"eval:{origin}->{destination}")
    return mean_score(scores), env


def _eval_od_records(
    *,
    trainer: GeneralizedAC,
    env: Env,
    od_pairs: list[list[int]],
    max_steps: int,
    alpha: float,
    num_eval: int,
    epi_size: int,
    logger=None,
) -> tuple[list[dict[str, object]], Env]:
    records: list[dict[str, object]] = []
    for eval_origin, eval_destination in od_pairs:
        score, env = _eval_one_od(
            trainer,
            env,
            int(eval_origin),
            int(eval_destination),
            max_steps,
            alpha,
            num_eval,
            epi_size,
            logger=logger,
        )
        records.append({"od": format_od((eval_origin, eval_destination)), "mean_score": score})
    return records, env


def _summarize_score_records(records: list[dict[str, object]]) -> tuple[float, float]:
    scores = [float(record["mean_score"]) for record in records]
    if not scores:
        return 0.0, 0.0
    return mean_score(scores), float(np.std(scores))


def _group_ods_by_destination(od_pairs: list[list[int]]) -> dict[int, list[list[int]]]:
    grouped: dict[int, list[list[int]]] = {}
    for origin, destination in od_pairs:
        grouped.setdefault(int(destination), []).append([int(origin), int(destination)])
    return grouped


def _interleave_ods_by_destination(od_pairs: list[list[int]]) -> list[list[int]]:
    grouped = _group_ods_by_destination(od_pairs)
    ordered_destinations = sorted(grouped)
    positions = {destination: 0 for destination in ordered_destinations}
    interleaved: list[list[int]] = []
    while True:
        progressed = False
        for destination in ordered_destinations:
            index = positions[destination]
            bucket = grouped[destination]
            if index >= len(bucket):
                continue
            interleaved.append(bucket[index])
            positions[destination] = index + 1
            progressed = True
        if not progressed:
            break
    return interleaved


def _need_warm_start(epoch: int, enabled: bool, warm_epochs: int) -> bool:
    return bool(enabled) and int(epoch) < max(0, int(warm_epochs))


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError("cannot write SEGAC_R matrix CSV without rows")
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _optional_batch_dict(config: dict, key: str) -> dict:
    value = config.get(key)
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError(f"Expected `{key}` to be a dict when provided.")
    return dict(value)


def _resolve_batch_runtime_config(config: dict) -> dict[str, int]:
    runtime_cfg = _optional_batch_dict(config, "batch_runtime")
    max_workers = int(runtime_cfg.get("max_workers", 1))
    shard_count = int(runtime_cfg.get("shard_count", 1))
    shard_index = int(runtime_cfg.get("shard_index", 0))
    if max_workers <= 0:
        raise ValueError("batch_runtime.max_workers must be >= 1.")
    if shard_count <= 0:
        raise ValueError("batch_runtime.shard_count must be >= 1.")
    if shard_index < 0 or shard_index >= shard_count:
        raise ValueError("batch_runtime.shard_index must satisfy 0 <= shard_index < shard_count.")
    return {
        "max_workers": max_workers,
        "shard_count": shard_count,
        "shard_index": shard_index,
    }


def _ordered_unique_ods(*groups: list[list[int]]) -> list[list[int]]:
    seen: set[tuple[int, int]] = set()
    ordered: list[list[int]] = []
    for group in groups:
        for origin, destination in group:
            key = (int(origin), int(destination))
            if key in seen:
                continue
            seen.add(key)
            ordered.append([int(origin), int(destination)])
    return ordered


def _child_output_paths(batch_result_path: Path, origin: int, destination: int) -> dict[str, str]:
    row_dir = batch_result_path.parent / "rows" / f"{int(origin)}_{int(destination)}"
    return {
        "result_path": (row_dir / "result.json").as_posix(),
        "log_dir": (row_dir / "logs").as_posix(),
        "ckpt_dir": (row_dir / "checkpoints").as_posix(),
    }


def _materialize_single_child_config(
    *,
    batch_config: dict,
    batch_result_path: Path,
    origin: int,
    destination: int,
) -> dict:
    single_config = json.loads(json.dumps(batch_config))
    single_config["execution_mode"] = "single"
    single_config["run_name"] = f"{batch_config['run_name']}_od_{int(origin)}_{int(destination)}"
    single_config["od_mode"] = "single"
    single_config["train_ods_ref"] = f"materialized_batch_train_od_{int(origin)}_{int(destination)}"
    single_config["eval_ods_ref"] = f"materialized_batch_eval_od_{int(origin)}_{int(destination)}"
    single_config["supplementary_unseen_eval_ods_ref"] = None
    single_config["dataset"]["origin"] = int(origin)
    single_config["dataset"]["destination"] = int(destination)
    single_config["ods"] = {
        "train": [[int(origin), int(destination)]],
        "eval": [[int(origin), int(destination)]],
        "supplementary_unseen_eval": [],
    }
    single_config["eval_after_train"] = {
        **dict(single_config.get("eval_after_train") or {}),
        "enable": False,
    }
    single_config["output"] = {
        **dict(single_config.get("output") or {}),
        **_child_output_paths(batch_result_path, int(origin), int(destination)),
    }
    return single_config


def _record_from_single_result(single_result: dict, *, split: str) -> dict[str, object]:
    train_mean_score = single_result.get("train_mean_score")
    return {
        "split": str(split),
        "od": format_od((int(single_result["origin"]), int(single_result["destination"]))),
        "mean_score": float(single_result["mean_score"]),
        "train_mean_score": None if train_mean_score is None else float(train_mean_score),
        "best_metric": float(single_result.get("best_metric", 0.0)),
        "episodes_ran": int(single_result.get("episodes_ran", 0)),
        "budget_alpha": float(single_result.get("budget_alpha", 0.0)),
        "budget": float(single_result.get("budget", 0.0)),
        "t_let": float(single_result.get("t_let", 0.0)),
        "stopped_early": bool(single_result.get("stopped_early", False)),
        "checkpoint_source": single_result.get("checkpoint_source"),
        "checkpoint_path": single_result.get("checkpoint_path"),
        "result_path": single_result.get("result_path"),
        "log_path": single_result.get("log_path"),
        "timing": dict(single_result.get("timing") or {}),
    }


def _sum_timing(records: list[dict[str, object]], key: str) -> float:
    total = 0.0
    for record in records:
        timing = dict(record.get("timing") or {})
        value = timing.get(key)
        if value is not None:
            total += float(value)
    return total


def _filter_ods_for_shard(od_pairs: list[list[int]], *, shard_count: int, shard_index: int) -> list[list[int]]:
    if shard_count <= 1:
        return list(od_pairs)
    return [pair for index, pair in enumerate(od_pairs) if index % int(shard_count) == int(shard_index)]


def _run_single_child_task(task: dict) -> dict:
    result = run_single(task["single_config"])
    return {
        "pair_index": int(task["pair_index"]),
        "origin": int(task["origin"]),
        "destination": int(task["destination"]),
        "split": str(task["split"]),
        "single_result": result,
    }


def run_batch(config_path: str | dict) -> dict:
    config = dict(config_path) if isinstance(config_path, dict) else load_run_config(config_path)
    if config["execution_mode"] != "batch":
        raise ValueError(f"run_batch expects execution_mode=batch, got {config['execution_mode']}")

    seed = int(config.get("seed", 0))
    policy_mode = str(config.get("mode", "on-policy"))
    loss_type = str(config.get("loss_type", "mse"))
    requested_device = str(config.get("device", "auto"))
    device = resolve_device(requested_device)
    online_eval_device_requested = str(config.get("online_eval_device", "cpu"))
    online_eval_device = resolve_device(online_eval_device_requested)
    set_seed(seed, deterministic=False)
    dataset_cfg = config["dataset"]
    benchmark_cfg = dict(config.get("benchmark") or {})
    csv_name = str(dataset_cfg.get("csv_name", "sioux_network"))
    csv_path = _resolve_dataset_csv(config)
    dataset_mode = _resolve_dataset_mode(csv_path=csv_path)
    output_cfg = dict(config["output"])
    result_path = Path(str(output_cfg["result_path"]))
    os.makedirs(str(output_cfg["log_dir"]), exist_ok=True)
    os.makedirs(str(output_cfg["ckpt_dir"]), exist_ok=True)

    train_ods, eval_ods = parse_ods_config(config)
    if not train_ods and not eval_ods:
        raise ValueError("SEGAC_R batch runner requires at least one OD in train or eval split.")
    all_ods = _ordered_unique_ods(train_ods, eval_ods)
    runtime_cfg = _resolve_batch_runtime_config(config)
    selected_ods = _filter_ods_for_shard(
        all_ods,
        shard_count=int(runtime_cfg["shard_count"]),
        shard_index=int(runtime_cfg["shard_index"]),
    )
    selected_keys = {(int(origin), int(destination)) for origin, destination in selected_ods}
    train_ods_selected = [
        [int(origin), int(destination)]
        for origin, destination in train_ods
        if (int(origin), int(destination)) in selected_keys
    ]
    eval_ods_selected = [
        [int(origin), int(destination)]
        for origin, destination in eval_ods
        if (int(origin), int(destination)) in selected_keys
    ]
    if not selected_ods:
        raise ValueError("No OD pairs selected for this SEGAC_R batch shard.")
    split_by_od: dict[tuple[int, int], str] = {}
    for origin, destination in train_ods:
        split_by_od.setdefault((int(origin), int(destination)), "train")
    for origin, destination in eval_ods:
        key = (int(origin), int(destination))
        if key in split_by_od and split_by_od[key] != "eval":
            split_by_od[key] = "shared"
        else:
            split_by_od.setdefault(key, "eval")

    with create_run_logger(
        mode="batch",
        run_name=str(config["run_name"]),
        output=output_cfg,
        name_token=csv_name,
    ) as logger:
        logger.log(
            "run_start",
            algorithm="SE-GAC",
            mode="batch",
            policy_mode=policy_mode,
            run_name=config["run_name"],
            scenario=config.get("scenario_name"),
            seed=seed,
            config_path=config["config_path"],
            output_path=result_path,
        )
        logger.log(
            "setup",
            script="scripts/run_batch.py",
            seed=seed,
            mode=policy_mode,
            device=device,
            online_eval_device=online_eval_device,
            loss_type=loss_type,
            dataset=csv_name,
            train_ods=len(train_ods),
            eval_ods=len(eval_ods),
            unique_ods=len(all_ods),
            processed_unique_ods=len(selected_ods),
            shard_index=int(runtime_cfg["shard_index"]),
            shard_count=int(runtime_cfg["shard_count"]),
            max_workers=int(runtime_cfg["max_workers"]),
            train_head=format_ods(train_ods, limit=4),
            eval_head=format_ods(eval_ods, limit=4),
            log_path=logger.log_path,
        )

        batch_started = perf_counter()
        child_results: dict[tuple[int, int], dict] = {}
        child_records: list[dict[str, object]] = []
        tasks: list[dict[str, object]] = []

        for pair_index, (origin, destination) in enumerate(selected_ods, start=1):
            pair_key = (int(origin), int(destination))
            pair_run_name = f"{config['run_name']}_od_{int(origin)}_{int(destination)}"
            logger.log(
                "pair_start",
                pair_index=pair_index,
                total_pairs=len(selected_ods),
                split=split_by_od.get(pair_key, "unknown"),
                origin=int(origin),
                destination=int(destination),
                pair_run_name=pair_run_name,
            )
            tasks.append(
                {
                    "pair_index": int(pair_index),
                    "origin": int(origin),
                    "destination": int(destination),
                    "split": split_by_od.get(pair_key, "unknown"),
                    "single_config": _materialize_single_child_config(
                        batch_config=config,
                        batch_result_path=result_path,
                        origin=int(origin),
                        destination=int(destination),
                    ),
                }
            )

        max_workers = min(int(runtime_cfg["max_workers"]), len(tasks))
        if max_workers > 1:
            if str(device).startswith("cuda"):
                logger.log(
                    "warn",
                    reason="parallel_child_runs_on_cuda_may_compete_for_same_gpu",
                    max_workers=max_workers,
                )
            with ProcessPoolExecutor(max_workers=max_workers) as executor:
                future_to_task = {
                    executor.submit(_run_single_child_task, task): task
                    for task in tasks
                }
                for future in as_completed(future_to_task):
                    task = future_to_task[future]
                    payload = future.result()
                    pair_key = (int(payload["origin"]), int(payload["destination"]))
                    single_result = dict(payload["single_result"])
                    pair_time_s = float(dict(single_result.get("timing") or {}).get("total_time_s") or 0.0)
                    child_results[pair_key] = single_result
                    child_record = _record_from_single_result(single_result, split=str(payload["split"]))
                    child_records.append(child_record)
                    logger.log(
                        "pair_done",
                        pair_index=int(payload["pair_index"]),
                        origin=int(payload["origin"]),
                        destination=int(payload["destination"]),
                        split=child_record["split"],
                        metric_value=float(child_record["mean_score"]),
                        total_time_s=float(pair_time_s),
                        child_result_path=single_result["result_path"],
                    )
        else:
            for task in tasks:
                pair_started = perf_counter()
                payload = _run_single_child_task(task)
                pair_time_s = perf_counter() - pair_started
                pair_key = (int(payload["origin"]), int(payload["destination"]))
                single_result = dict(payload["single_result"])
                child_results[pair_key] = single_result
                child_record = _record_from_single_result(single_result, split=str(payload["split"]))
                child_records.append(child_record)
                logger.log(
                    "pair_done",
                    pair_index=int(payload["pair_index"]),
                    origin=int(payload["origin"]),
                    destination=int(payload["destination"]),
                    split=child_record["split"],
                    metric_value=float(child_record["mean_score"]),
                    total_time_s=float(pair_time_s),
                    child_result_path=single_result["result_path"],
                )

        total_time_s = perf_counter() - batch_started

        train_eval_records = [
            _record_from_single_result(child_results[(int(origin), int(destination))], split="train")
            for origin, destination in train_ods_selected
        ]
        eval_records = [
            _record_from_single_result(child_results[(int(origin), int(destination))], split="eval")
            for origin, destination in eval_ods_selected
        ]
        all_records = [
            _record_from_single_result(child_results[(int(origin), int(destination))], split=split_by_od.get((int(origin), int(destination)), "unknown"))
            for origin, destination in selected_ods
        ]

        train_eval_mean, train_eval_std = _summarize_score_records(train_eval_records)
        eval_mean, eval_std = _summarize_score_records(eval_records)
        overall_mean, overall_std = _summarize_score_records(all_records)
        child_best_metric_mean = mean_score([float(record.get("best_metric", 0.0)) for record in all_records]) if all_records else 0.0
        episodes_ran_total = sum(int(record.get("episodes_ran", 0)) for record in all_records)
        stopped_early_count = sum(1 for record in all_records if bool(record.get("stopped_early", False)))

        logger.log(
            "train_eval",
            od_count=len(train_eval_records),
            ods="[" + ", ".join(f"{record['od']}:{float(record['mean_score']):.3f}" for record in train_eval_records) + "]",
            mean=train_eval_mean,
            std=train_eval_std,
        )
        logger.log(
            "eval",
            od_count=len(eval_records),
            ods="[" + ", ".join(f"{record['od']}:{float(record['mean_score']):.3f}" for record in eval_records) + "]",
            mean=eval_mean,
            std=eval_std,
        )
        logger.log(
            "overall",
            od_count=len(all_records),
            mean=overall_mean,
            std=overall_std,
            stopped_early_runs=stopped_early_count,
            episodes_ran=episodes_ran_total,
        )

        result = {
            "schema_version": "segac_r.v1",
            "algorithm": "SE-GAC",
            "mode": "batch",
            "policy_mode": policy_mode,
            "run_name": config["run_name"],
            "scenario": config.get("scenario_name"),
            "seed": seed,
            "od_mode": config.get("od_mode"),
            "train_ods_ref": config.get("train_ods_ref"),
            "eval_ods_ref": config.get("eval_ods_ref"),
            "requested_device": requested_device,
            "resolved_device": device,
            "training_device_requested": requested_device,
            "training_device_resolved": device,
            "online_eval_device_requested": online_eval_device_requested,
            "online_eval_device_resolved": online_eval_device,
            "config_path": config["config_path"],
            "scenario_path": config["scenario_path"],
            "preset_path": config["preset_path"],
            "network": csv_path,
            "dataset_mode": dataset_mode,
            "evaluation_contract": "per_od_single_train_then_loaded_policy_eval_same_od",
            "time_contract": "sum_of_single_offline_train_online_eval",
            "device_note": "child_single_runs_use_online_eval_device_after_load",
            "training_semantics": "batch_is_outer_aggregation_of_upstream_style_single_od_runs",
            "batch_execution_contract": "materialized_single_runs_over_train_and_eval_splits",
            "train_od_count": len(train_ods),
            "eval_od_count": len(eval_ods),
            "unique_od_count": len(all_ods),
            "processed_train_od_count": len(train_ods_selected),
            "processed_eval_od_count": len(eval_ods_selected),
            "processed_unique_od_count": len(selected_ods),
            "batch_shard_count": int(runtime_cfg["shard_count"]),
            "batch_shard_index": int(runtime_cfg["shard_index"]),
            "batch_max_workers": int(max_workers),
            "train_eval_od_count": len(train_eval_records),
            "overall_od_count": len(all_records),
            "supplementary_unseen_eval_ods_ref": None,
            "supplementary_unseen_od_count": 0,
            "train_eval_metric_name": "empirical_sota_at_T_train_ods" if train_eval_records else None,
            "train_eval_metric_value": train_eval_mean if train_eval_records else None,
            "train_eval_metric_std": train_eval_std if train_eval_records else None,
            "train_eval_evaluation_contract": (
                "per_od_single_train_then_loaded_policy_eval_same_od_on_train_split" if train_eval_records else None
            ),
            "eval_metric_name": "empirical_sota_at_T_eval_ods" if eval_records else None,
            "eval_metric_value": eval_mean if eval_records else None,
            "eval_metric_std": eval_std if eval_records else None,
            "eval_evaluation_contract": (
                "per_od_single_train_then_loaded_policy_eval_same_od_on_eval_split" if eval_records else None
            ),
            "overall_metric_name": "empirical_sota_at_T_all_ods" if all_records else None,
            "overall_metric_value": overall_mean if all_records else None,
            "overall_metric_std": overall_std if all_records else None,
            "budget_alpha": float((config.get("budget") or {}).get("alpha", 1.0)),
            "mean_score": eval_mean if eval_records else overall_mean,
            "std_score": eval_std if eval_records else overall_std,
            "train_mean_score": train_eval_mean if train_eval_records else None,
            "overall_mean_score": overall_mean if all_records else None,
            "episodes_ran": int(episodes_ran_total),
            "stopped_early": bool(stopped_early_count > 0),
            "stopped_early_run_count": int(stopped_early_count),
            "best_metric": float(child_best_metric_mean),
            "best_step": None,
            "checkpoint_source": "per_od_single_runs",
            "checkpoint_path": None,
            "last_checkpoint_path": None,
            "best_checkpoint_path": None,
            "log_path": str(logger.log_path),
            "timing": {
                "setup_time_s": None,
                "train_time_s": _sum_timing(all_records, "offline_time_s"),
                "decision_time_s": _sum_timing(all_records, "online_time_s"),
                "train_eval_time_s": _sum_timing(train_eval_records, "after_train_eval_time_s"),
                "eval_time_s": _sum_timing(all_records, "after_load_eval_time_s"),
                "cpu_after_load_eval_time_s": (
                    _sum_timing(all_records, "after_load_eval_time_s") if online_eval_device == "cpu" else None
                ),
                "total_time_s": float(total_time_s),
            },
            "records": eval_records,
            "eval_records": eval_records,
            "train_eval_records": train_eval_records,
            "all_records": all_records,
            "child_runs": [
                {
                    "od": record["od"],
                    "split": record["split"],
                    "result_path": record["result_path"],
                    "log_path": record["log_path"],
                    "checkpoint_path": record["checkpoint_path"],
                }
                for record in child_records
            ],
            "supplementary_unseen_records": [],
        }
        result["timing"] = _standardize_timing(dict(result.get("timing") or {}))
        result_file = Path(str(output_cfg["result_path"]))
        result_file.parent.mkdir(parents=True, exist_ok=True)
        result["result_path"] = result_file.as_posix()
        result_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        _attach_benchmark_report(result, benchmark=benchmark_cfg, result_path=result_file.as_posix(), log_path=str(logger.log_path))
        result_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.log("result_written", result_path=result_file, log_path=logger.log_path)
        logger.log(
            "run_done",
            mean_score=float(result["mean_score"]),
            stopped_early=bool(result["stopped_early"]),
            child_run_count=len(all_records),
            log_path=logger.log_path,
        )
        return result


def run_matrix(config_path: str | dict) -> dict:
    config = dict(config_path) if isinstance(config_path, dict) else load_matrix_config(config_path)
    if config["execution_mode"] != "matrix":
        raise ValueError(f"run_matrix expects execution_mode=matrix, got {config['execution_mode']}")

    output_cfg = dict(config["output"])
    result_path = Path(str(output_cfg["result_path"]))
    csv_path = Path(str(output_cfg["csv_path"]))

    with create_run_logger(
        mode="matrix",
        run_name=str(config["matrix_name"]),
        output=output_cfg,
        name_token=str(config["matrix_name"]),
    ) as logger:
        logger.log(
            "run_start",
            algorithm="SE-GAC",
            mode="matrix",
            matrix_name=config["matrix_name"],
            config_path=config["config_path"],
            output_path=result_path,
            run_count=len(config["run_paths"]),
        )

        rows: list[dict[str, object]] = []
        for run_path in config["run_paths"]:
            run_config = load_run_config(run_path)
            execution_mode = str(run_config["execution_mode"])
            logger.log(
                "matrix_case_start",
                run_name=run_config["run_name"],
                execution_mode=execution_mode,
                config_path=run_config["config_path"],
            )
            if execution_mode == "single":
                row_result = run_single(run_config)
                metric_value = float(row_result["mean_score"])
                record_count = len(row_result.get("records", []))
            elif execution_mode == "batch":
                row_result = run_batch(run_config)
                metric_value = float(row_result["mean_score"])
                record_count = len(row_result.get("records", []))
            else:
                raise ValueError(f"unsupported run config in matrix: {execution_mode}")

            row = {
                "run_name": run_config["run_name"],
                "execution_mode": execution_mode,
                "scenario": run_config.get("scenario_name"),
                "policy_mode": run_config.get("mode"),
                "od_mode": row_result.get("od_mode"),
                "train_ods_ref": row_result.get("train_ods_ref"),
                "eval_ods_ref": row_result.get("eval_ods_ref"),
                "result_path": row_result.get("result_path"),
                "log_path": row_result.get("log_path"),
                "metric_name": "mean_score",
                "metric_value": metric_value,
                "record_count": record_count,
                "budget_alpha": row_result.get("budget_alpha"),
                "requested_device": row_result.get("requested_device"),
                "resolved_device": row_result.get("resolved_device"),
            }
            rows.append(row)
            logger.log(
                "matrix_case_done",
                run_name=row["run_name"],
                execution_mode=execution_mode,
                metric_name=row["metric_name"],
                metric_value=row["metric_value"],
                record_count=row["record_count"],
            )

        payload = {
            "schema_version": "segac_r.v1",
            "algorithm": "SE-GAC",
            "mode": "matrix",
            "matrix_name": config["matrix_name"],
            "config_path": config["config_path"],
            "log_path": str(logger.log_path),
            "row_count": len(rows),
            "rows": rows,
        }
        benchmark_name = None
        benchmark_family = None
        benchmark_metric_name = None
        benchmark_rows: list[dict[str, object]] = []
        for row in rows:
            row_result_path = row.get("result_path")
            if not isinstance(row_result_path, str):
                continue
            report_path = _benchmark_report_path(row_result_path)
            if not report_path.is_file():
                continue
            report_payload = json.loads(report_path.read_text(encoding="utf-8"))
            benchmark_name = report_payload.get("benchmark_name", benchmark_name)
            benchmark_family = report_payload.get("benchmark_family", benchmark_family)
            benchmark_metric_name = report_payload.get("metric_name", benchmark_metric_name)
            benchmark_rows.extend(list(report_payload.get("benchmark_rows") or []))
        if benchmark_name is not None:
            payload["benchmark_name"] = benchmark_name
            payload["benchmark_family"] = benchmark_family
            payload["benchmark_metric_name"] = benchmark_metric_name
            payload["benchmark_rows"] = benchmark_rows
            report_path = _benchmark_report_path(str(result_path))
            report_path.write_text(
                json.dumps(
                    {
                        "schema_version": "project_benchmark.v1",
                        "report_kind": "matrix",
                        "is_aggregate": True,
                        "project": "SEGAC_R",
                        "benchmark_name": benchmark_name,
                        "benchmark_family": benchmark_family,
                        "metric_name": benchmark_metric_name,
                        "run_name": config["matrix_name"],
                        "scenario": config["matrix_name"],
                        "result_path": str(result_path),
                        "log_path": str(logger.log_path),
                        "benchmark_rows": benchmark_rows,
                        "native_metrics": {"rows": rows},
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            payload["benchmark_report_path"] = report_path.as_posix()
        _write_json(result_path, payload)
        _write_csv(csv_path, rows)
        logger.log("result_written", result_path=result_path, csv_path=csv_path, log_path=logger.log_path)
        logger.log("run_done", algorithm="SE-GAC", mode="matrix", row_count=len(rows), log_path=logger.log_path)
        return payload
