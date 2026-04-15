from __future__ import annotations

import csv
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
    max_steps = int(dataset_cfg.get("max_steps", 0))
    csv_path = _resolve_dataset_csv(config)
    dataset_mode = _resolve_dataset_mode(csv_path=csv_path)

    output_cfg = config["output"]
    log_dir = output_cfg["log_dir"]
    ckpt_dir = output_cfg["ckpt_dir"]
    result_path = output_cfg["result_path"]
    os.makedirs(log_dir, exist_ok=True)
    os.makedirs(ckpt_dir, exist_ok=True)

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
            log_path=logger.log_path,
        )

        train_ods, eval_ods = parse_ods_config(config)
        supplementary_unseen_eval_ods = list((config.get("ods") or {}).get("supplementary_unseen_eval") or [])
        if not train_ods:
            raise ValueError("No training ODs found in config. Please set ods.train.")

        map_info = MapInfo(csv_path, is_multi=True)
        if max_steps <= 0:
            max_steps = int(2 * map_info.n_node)

        first_origin, first_destination = train_ods[0]
        env = Env(map_info=map_info, origin=first_origin, destination=first_destination, max_steps=max_steps)

        budget_cfg = config.get("budget", {})
        alpha_train = float(budget_cfg.get("alpha", 1.0))
        trainer_cfg = config.get("trainer", {})
        initial_t_let = _get_t_let(env, origin=first_origin)
        initial_time_budget = alpha_train * initial_t_let

        logger.log(
            "budget",
            train_od=format_od((first_origin, first_destination)),
            t_let=initial_t_let,
            alpha=alpha_train,
            time_budget=initial_time_budget,
        )

        trainer = GeneralizedAC(
            env=env,
            time_budget=initial_time_budget,
            buffer_size=int(trainer_cfg.get("buffer_size", 80)),
            lr=float(trainer_cfg.get("lr", 1e-2)),
            mode=policy_mode,
            with_critic=bool(trainer_cfg.get("with_critic", True)),
            device=device,
            loss_type=loss_type,
            clear_buffer_end=False,
            logger=logger,
        )

        logger.log(
            "run",
            dataset=csv_name,
            train_ods=len(train_ods),
            eval_ods=len(eval_ods),
            init_od=format_od((first_origin, first_destination)),
            eval_head=format_ods(eval_ods, limit=4),
            max_steps=max_steps,
            buffer_size=trainer.buffer_size,
            lr=float(trainer_cfg.get("lr", 1e-2)),
            time_budget=trainer.time_budget,
        )

        warm_cfg = config.get("warm_start", {})
        warm_enabled = bool(warm_cfg.get("enable", True))
        warm_epochs = int(warm_cfg.get("epochs", 1))
        warm_updates = int(warm_cfg.get("num_train", 1))
        warm_batch_size = int(warm_cfg.get("batch_size", 10))
        warm_epsilon = float(warm_cfg.get("epsilon", 0.0))

        train_cfg = config.get("train", {})
        epochs = int(train_cfg.get("epochs", 50))
        collect_batch_size = int(train_cfg.get("collect_batch_size", 64))
        update_batch_size = int(train_cfg.get("update_batch_size", 64))
        offpolicy_updates_per_od = int(train_cfg.get("offpolicy_updates_per_od", 1))
        onpolicy_updates_per_epoch = int(train_cfg.get("onpolicy_updates_per_epoch", 8))

        eval_cfg = config.get("eval", {})
        eval_test_per_epoch = int(eval_cfg.get("eval_test_per_epoch", 4))
        num_eval = int(eval_cfg.get("num_eval", 5))
        epi_size = int(eval_cfg.get("epi_size", 50))
        early_stop_cfg = parse_early_stop_config(config)
        if early_stop_cfg["enable"] and not eval_ods:
            raise ValueError("Early stop requires non-empty `ods.eval` in the batch runner.")
        if early_stop_cfg["enable"] and eval_test_per_epoch <= 0:
            raise ValueError("Early stop requires `eval.eval_test_per_epoch > 0` in the batch runner.")

        monitor = EarlyStopController(
            enabled=bool(early_stop_cfg["enable"]),
            patience=int(early_stop_cfg["patience"]),
            min_delta=float(early_stop_cfg["min_delta"]),
            warmup_steps=int(early_stop_cfg["warmup_steps"]),
        )

        ckpt_name_pattern = str(output_cfg.get("ckpt_name_pattern", "{run_name}_{mode}.pt"))
        ckpt_path = os.path.join(
            ckpt_dir,
            ckpt_name_pattern.format(run_name=config["run_name"], csv=csv_name, mode=policy_mode),
        )
        last_ckpt_path, best_ckpt_path = checkpoint_paths(ckpt_path)

        eval_pointer = 0
        epochs_ran = 0

        train_started = perf_counter()
        for epoch in range(epochs):
            did_warm_start = False
            collect_scores: list[float] = []
            p_losses: list[float] = []
            c_losses: list[float] = []
            epochs_ran = epoch + 1

            if trainer.mode in ["on-policy", "let-ac"]:
                trainer.buffer.clear()

            for origin, destination in train_ods:
                env = _ensure_env_for_od(env, int(origin), int(destination), max_steps)
                trainer.env = env

                t_let = _get_t_let(env, origin=origin)
                trainer.modify_time_budget(alpha_train * t_let)

                if (not did_warm_start) and _need_warm_start(epoch, warm_enabled, warm_epochs):
                    trainer.warm_start(
                        num_train=warm_updates,
                        batch_size=warm_batch_size,
                        epsilon=warm_epsilon,
                    )
                    did_warm_start = True

                collect_scores.extend(trainer.collect(batch_size=collect_batch_size, use_teacher=False))

                if trainer.mode == "off-policy":
                    for _ in range(max(1, offpolicy_updates_per_od)):
                        p_loss, c_loss = trainer.update(batch_size=update_batch_size)
                        p_losses.append(float(p_loss))
                        c_losses.append(float(c_loss))

            if trainer.mode in ["on-policy", "let-ac"]:
                for _ in range(max(1, onpolicy_updates_per_epoch)):
                    p_loss, c_loss = trainer.update(batch_size=update_batch_size)
                    p_losses.append(float(p_loss))
                    c_losses.append(float(c_loss))

            logger.log(
                "epoch",
                step=f"{epoch + 1}/{epochs}",
                collect_success=(sum(collect_scores) / len(collect_scores)) if collect_scores else 0.0,
                p_loss=(sum(p_losses) / len(p_losses)) if p_losses else 0.0,
                c_loss=(sum(c_losses) / len(c_losses)) if c_losses else 0.0,
                collected=len(collect_scores),
                updates=len(p_losses),
            )

            if eval_ods and eval_test_per_epoch > 0:
                sample_count = min(eval_test_per_epoch, len(eval_ods))
                sampled_scores = []
                for _ in range(sample_count):
                    origin, destination = eval_ods[eval_pointer]
                    eval_pointer = (eval_pointer + 1) % len(eval_ods)
                    score, env = _eval_one_od(
                        trainer,
                        env,
                        int(origin),
                        int(destination),
                        max_steps,
                        alpha_train,
                        num_eval,
                        epi_size,
                        logger=logger,
                    )
                    sampled_scores.append(score)

                epoch_eval_mean = mean_score(sampled_scores)
                improved, should_stop = monitor.update(epoch + 1, epoch_eval_mean)
                if improved:
                    trainer.save(best_ckpt_path)
                    logger.log("checkpoint", kind="best", step=epoch + 1, metric=epoch_eval_mean, path=best_ckpt_path)
                logger.log(
                    "epoch_eval",
                    step=f"{epoch + 1}/{epochs}",
                    sampled=f"{sample_count}/{len(eval_ods)}",
                    mean=epoch_eval_mean,
                    best_metric=monitor.status()["best_metric"],
                    best_step=monitor.status()["best_step"],
                    patience_used=monitor.status()["patience_used"],
                    patience=monitor.status()["patience"],
                )
                if should_stop:
                    logger.log(
                        "early_stop",
                        step=f"{epoch + 1}/{epochs}",
                        metric=epoch_eval_mean,
                        best_metric=monitor.best_metric,
                        best_step=monitor.best_step,
                        patience_used=monitor.stale_steps,
                        patience=monitor.patience,
                    )
                    break
            else:
                logger.log("epoch_eval", step=f"{epoch + 1}/{epochs}", sampled=f"0/{len(eval_ods)}")

        train_time_s = perf_counter() - train_started
        trainer.save(last_ckpt_path)
        logger.log("checkpoint", kind="last", path=last_ckpt_path)

        load_path = best_ckpt_path if monitor.best_step > 0 and os.path.exists(best_ckpt_path) else last_ckpt_path
        load_source = "best" if load_path == best_ckpt_path else "last"
        decision_started = perf_counter()
        train_eval_records: list[dict[str, object]] = []
        eval_records: list[dict[str, object]] = []
        supplementary_unseen_records: list[dict[str, object]] = []
        train_eval_time_s = 0.0
        eval_time_s = 0.0
        eval_trainer = GeneralizedAC(
            env=env,
            time_budget=trainer.time_budget,
            buffer_size=int(trainer_cfg.get("buffer_size", 80)),
            lr=float(trainer_cfg.get("lr", 1e-2)),
            mode=policy_mode,
            with_critic=bool(trainer_cfg.get("with_critic", True)),
            device=online_eval_device,
            loss_type=loss_type,
            clear_buffer_end=False,
            logger=logger,
        )
        eval_trainer.load(load_path, load_opt=False)
        if train_ods:
            train_eval_started = perf_counter()
            train_eval_records, env = _eval_od_records(
                trainer=eval_trainer,
                env=env,
                od_pairs=train_ods,
                max_steps=max_steps,
                alpha=alpha_train,
                num_eval=num_eval,
                epi_size=epi_size,
                logger=logger,
            )
            train_eval_time_s = perf_counter() - train_eval_started
            train_eval_mean, train_eval_std = _summarize_score_records(train_eval_records)
            logger.log(
                "train_eval",
                od_count=len(train_eval_records),
                ods="[" + ", ".join(f"{record['od']}:{record['mean_score']:.3f}" for record in train_eval_records) + "]",
                mean=train_eval_mean,
            )
        else:
            train_eval_mean, train_eval_std = 0.0, 0.0
        if eval_ods:
            eval_started = perf_counter()
            eval_records, env = _eval_od_records(
                trainer=eval_trainer,
                env=env,
                od_pairs=eval_ods,
                max_steps=max_steps,
                alpha=alpha_train,
                num_eval=num_eval,
                epi_size=epi_size,
                logger=logger,
            )
            eval_time_s = perf_counter() - eval_started

            final_mean, final_std = _summarize_score_records(eval_records)
            logger.log(
                "final",
                epochs=epochs,
                epochs_ran=epochs_ran,
                train_eval_ods=len(train_eval_records),
                eval_ods=len(eval_ods),
                alpha=alpha_train,
                source=load_source,
                best_metric=monitor.status()["best_metric"],
                best_step=monitor.status()["best_step"],
                train_mean=train_eval_mean,
                mean=final_mean,
            )
        else:
            final_mean, final_std = 0.0, 0.0
        supplementary_unseen_eval_time_s = 0.0
        if supplementary_unseen_eval_ods:
            supplementary_started = perf_counter()
            supplementary_unseen_records, env = _eval_od_records(
                trainer=eval_trainer,
                env=env,
                od_pairs=supplementary_unseen_eval_ods,
                max_steps=max_steps,
                alpha=alpha_train,
                num_eval=num_eval,
                epi_size=epi_size,
                logger=logger,
            )
            supplementary_unseen_eval_time_s = perf_counter() - supplementary_started
            logger.log(
                "supplementary_unseen_eval",
                od_count=len(supplementary_unseen_records),
                ods="[" + ", ".join(f"{record['od']}:{record['mean_score']:.3f}" for record in supplementary_unseen_records) + "]",
                mean=mean_score([record["mean_score"] for record in supplementary_unseen_records]),
            )
        decision_time_s = perf_counter() - decision_started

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
            "evaluation_contract": "loaded_policy_mean_score_eval",
            "time_contract": "offline_train_online_eval",
            "device_note": "after_load_eval_uses_online_eval_device",
            "train_od_count": len(train_ods),
            "eval_od_count": len(eval_ods),
            "train_eval_od_count": len(train_eval_records),
            "supplementary_unseen_eval_ods_ref": config.get("supplementary_unseen_eval_ods_ref"),
            "supplementary_unseen_od_count": len(supplementary_unseen_records),
            "train_eval_metric_name": "empirical_sota_at_T_train_ods" if train_eval_records else None,
            "train_eval_metric_value": train_eval_mean if train_eval_records else None,
            "train_eval_metric_std": train_eval_std if train_eval_records else None,
            "train_eval_evaluation_contract": (
                "loaded_policy_mean_score_eval_on_train_ods" if train_eval_records else None
            ),
            "eval_metric_name": "empirical_sota_at_T_eval_ods" if eval_records else None,
            "eval_metric_value": final_mean if eval_records else None,
            "eval_metric_std": final_std if eval_records else None,
            "eval_evaluation_contract": "loaded_policy_mean_score_eval_on_eval_ods" if eval_records else None,
            "supplementary_unseen_metric_name": (
                "empirical_sota_at_T_unseen_ods" if supplementary_unseen_records else None
            ),
            "supplementary_unseen_metric_value": (
                mean_score([record["mean_score"] for record in supplementary_unseen_records])
                if supplementary_unseen_records
                else None
            ),
            "supplementary_unseen_metric_std": (
                float(np.std([record["mean_score"] for record in supplementary_unseen_records]))
                if supplementary_unseen_records
                else None
            ),
            "supplementary_unseen_evaluation_contract": (
                "loaded_policy_mean_score_eval_on_unseen_ods" if supplementary_unseen_records else None
            ),
            "budget_alpha": alpha_train,
            "mean_score": final_mean,
            "std_score": final_std,
            "train_mean_score": train_eval_mean if train_eval_records else None,
            "episodes_ran": int(epochs_ran),
            "stopped_early": bool(monitor.best_step > 0 and monitor.stale_steps >= monitor.patience > 0),
            "best_metric": float(monitor.status()["best_metric"]),
            "best_step": int(monitor.status()["best_step"]),
            "checkpoint_source": load_source,
            "checkpoint_path": load_path,
            "last_checkpoint_path": last_ckpt_path,
            "best_checkpoint_path": best_ckpt_path,
            "log_path": str(logger.log_path),
            "timing": {
                "train_time_s": train_time_s,
                "decision_time_s": decision_time_s,
                "train_eval_time_s": train_eval_time_s if train_eval_records else None,
                "eval_time_s": eval_time_s if eval_records else None,
                "supplementary_unseen_eval_time_s": supplementary_unseen_eval_time_s if supplementary_unseen_records else None,
                "cpu_after_load_eval_time_s": decision_time_s if online_eval_device == "cpu" else None,
                "total_time_s": train_time_s + decision_time_s,
            },
            "records": eval_records,
            "eval_records": eval_records,
            "train_eval_records": train_eval_records,
            "supplementary_unseen_records": supplementary_unseen_records,
        }
        result["timing"] = _standardize_timing(dict(result.get("timing") or {}))
        result_file = Path(result_path)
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
            checkpoint_path=result["checkpoint_path"],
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
