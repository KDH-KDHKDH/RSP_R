from __future__ import annotations

import json
import os
from pathlib import Path
from time import perf_counter

import numpy as np

from segac_r.algo.segac_trainer import EarlyStopController, GeneralizedAC
from segac_r.app.config import load_run_config
from segac_r.app.runlog import create_run_logger
from segac_r.eval.env import Env
from segac_r.eval.map_info import MapInfo
from utils.reporting import curve_tail, format_od, format_ods, mean_score, pair_summary
from utils.runtime import checkpoint_paths, parse_early_stop_config, parse_ods_config, resolve_device
from utils.torch_utils import set_seed

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent
PAPER_SUPPORTS_UNSEEN_DESTINATION = True
REPRODUCTION_SUPPORTS_UNSEEN_DESTINATION = False
CAPABILITY_MISMATCH_NOTE = (
    "paper_claims_destination_generalization_but_current_shared_reproduction_does_not_validate_unseen_destination_support"
)


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, (int, float, str)):
        return [value]
    if isinstance(value, (list, tuple)):
        return list(value)
    return []


def _optional_dict(config: dict, key: str) -> dict:
    value = config.get(key)
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError(f"Expected `{key}` to be a dict when provided.")
    return dict(value)


def _resolve_single_eval_config(config: dict) -> tuple[dict, bool, int]:
    """Resolve eval config for the single runner.

    Priority:
    1. `eval_after_train.*` overrides `eval.*` for after-train reporting
    2. `train.int_eval` overrides `eval.eval_test_per_epoch`
    3. `train.with_eval` overrides derived interval-based enable flag
    """

    eval_cfg = _optional_dict(config, "eval")
    eval_after_train_cfg = _optional_dict(config, "eval_after_train")

    merged_eval_cfg = dict(eval_cfg)
    for key, value in eval_after_train_cfg.items():
        if key == "enable":
            continue
        merged_eval_cfg[key] = value

    if "int_eval" in dict(config.get("train") or {}):
        int_eval = int(dict(config.get("train") or {}).get("int_eval", 10))
    else:
        int_eval = int(eval_cfg.get("eval_test_per_epoch", 10))

    with_eval_default = int_eval > 0
    with_eval = bool(dict(config.get("train") or {}).get("with_eval", with_eval_default))
    after_train_eval_enabled = bool(
        eval_after_train_cfg.get("enable", eval_cfg.get("enable_after_train", True))
    )
    merged_eval_cfg["enable_after_train"] = after_train_eval_enabled
    return merged_eval_cfg, with_eval, int_eval


def _get_t_let(env: Env, origin: int) -> float:
    t_let = float(env.LET_cost[int(origin) - 1])
    if not (0.0 < t_let < 1e12):
        raise ValueError(
            f"Invalid t_LET={t_let:.6f} for OD=({origin}->{env.destination}). "
            "Please check reachability / map file."
        )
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


def _benchmark_report_path(result_path: str) -> Path:
    return Path(result_path).parent / "benchmark_report.json"


def _optional_float(value: object) -> float | None:
    if value is None:
        return None
    return float(value)


def _standardize_timing(timing: dict) -> dict:
    warm_start_time_s = _optional_float(timing.get("warm_start_time_s"))
    train_time_s = _optional_float(timing.get("train_time_s"))
    training_time_s = train_time_s if warm_start_time_s is None else float(warm_start_time_s or 0.0) + float(train_time_s or 0.0)
    after_train_eval_time_s = _optional_float(timing.get("after_train_eval_time_s"))
    after_load_eval_time_s = _optional_float(timing.get("after_load_eval_time_s"))
    decision_time_s = _optional_float(timing.get("decision_time_s"))
    if after_train_eval_time_s is not None or after_load_eval_time_s is not None:
        decision_time_s = float(after_train_eval_time_s or 0.0) + float(after_load_eval_time_s or 0.0)
    standardized = dict(timing)
    standardized["setup_time_s"] = _optional_float(timing.get("setup_time_s"))
    standardized["train_time_s"] = training_time_s
    standardized["decision_time_s"] = decision_time_s
    standardized["offline_time_s"] = _optional_float(timing.get("offline_time_s"))
    if standardized["offline_time_s"] is None:
        standardized["offline_time_s"] = training_time_s
    standardized["online_time_s"] = _optional_float(timing.get("online_time_s"))
    if standardized["online_time_s"] is None:
        standardized["online_time_s"] = decision_time_s
    standardized["total_time_s"] = float(
        timing.get("total_time_s", float(training_time_s or 0.0) + float(decision_time_s or 0.0))
    )
    return standardized


def _build_benchmark_rows(result: dict, *, benchmark: dict | None) -> list[dict[str, object]]:
    if not isinstance(benchmark, dict) or not benchmark.get("name"):
        return []
    timing = dict(result.get("timing") or {})
    is_batch = str(result.get("mode")) == "batch"
    return [
        {
            "schema_version": "benchmark_row.v1",
            "track": str(benchmark["name"]),
            "benchmark_name": str(benchmark["name"]),
            "benchmark_family": benchmark.get("family"),
            "environment_name": "uv-py312",
            "track_group": "benchmark",
            "paper_role": "project_report",
            "maturity_level": "project_side",
            "algorithm": str(result.get("policy_mode", "SE-GAC")),
            "project": "SEGAC_R",
            "variant": str(result.get("policy_mode", "SE-GAC")),
            "run_name": result.get("run_name"),
            "scenario": result.get("scenario"),
            "origin": None if is_batch else result.get("origin"),
            "destination": None if is_batch else result.get("destination"),
            "seed": result.get("seed"),
            "requested_device": result.get("requested_device"),
            "resolved_device": result.get("resolved_device"),
            "training_device_requested": result.get("training_device_requested", result.get("requested_device")),
            "training_device_resolved": result.get("training_device_resolved", result.get("resolved_device")),
            "online_eval_device_requested": result.get("online_eval_device_requested"),
            "online_eval_device_resolved": result.get("online_eval_device_resolved"),
            "setup_time_s": timing.get("setup_time_s"),
            "offline_time_s": timing.get("offline_time_s"),
            "online_time_s": timing.get("online_time_s"),
            "train_time_s": timing.get("train_time_s"),
            "decision_time_s": timing.get("decision_time_s"),
            "cpu_after_load_eval_time_s": timing.get("cpu_after_load_eval_time_s"),
            "total_time_s": timing.get("total_time_s"),
            "status": "completed",
            "metric_name": str(benchmark.get("metric_name", "metric")),
            "metric_value": result.get("mean_score"),
            "task_family": "SOTA",
            "primary_metric_name": str(benchmark.get("metric_name", "metric")),
            "primary_metric_value": result.get("mean_score"),
            "empirical_mean": None,
            "empirical_std": None,
            "empirical_t_alpha": None,
            "empirical_sota_at_T": result.get("mean_score"),
            "empirical_mean_std_objective": None,
            "prior_knowledge": "samples",
            "output_type": "policy_network",
            "supports_unseen_destination": REPRODUCTION_SUPPORTS_UNSEEN_DESTINATION,
            "paper_supports_unseen_destination": PAPER_SUPPORTS_UNSEEN_DESTINATION,
            "reproduction_supports_unseen_destination": REPRODUCTION_SUPPORTS_UNSEEN_DESTINATION,
            "capability_mismatch_note": CAPABILITY_MISMATCH_NOTE,
            "supports_dynamic_policy": True,
            "project_specific_metric_name": "best_metric",
            "project_specific_metric_value": result.get("best_metric"),
            "metric_std": result.get("std_score"),
            "record_count": len(result.get("records") or []),
            "od_pair_count": result.get("eval_od_count"),
            "train_eval_record_count": len(result.get("train_eval_records") or []),
            "train_eval_od_count": result.get("train_eval_od_count"),
            "train_eval_metric_name": result.get("train_eval_metric_name"),
            "train_eval_metric_value": result.get("train_eval_metric_value"),
            "train_eval_metric_std": result.get("train_eval_metric_std"),
            "train_eval_evaluation_contract": result.get("train_eval_evaluation_contract"),
            "eval_metric_name": result.get("eval_metric_name"),
            "eval_metric_value": result.get("eval_metric_value"),
            "eval_metric_std": result.get("eval_metric_std"),
            "eval_evaluation_contract": result.get("eval_evaluation_contract"),
            "episodes_to_within_1pct": None,
            "best_metric": result.get("best_metric"),
            "episodes_ran": result.get("episodes_ran"),
            "budget_alpha": result.get("budget_alpha"),
            "config_path": result.get("config_path"),
            "dataset_mode": result.get("dataset_mode"),
            "evaluation_contract": result.get("evaluation_contract"),
            "time_contract": result.get("time_contract"),
            "device_note": result.get("device_note"),
            "train_eval_time_s": timing.get("train_eval_time_s"),
            "eval_time_s": timing.get("eval_time_s"),
            "supplementary_unseen_eval_ods_ref": result.get("supplementary_unseen_eval_ods_ref"),
            "supplementary_unseen_od_count": result.get("supplementary_unseen_od_count"),
            "supplementary_unseen_metric_name": result.get("supplementary_unseen_metric_name"),
            "supplementary_unseen_metric_value": result.get("supplementary_unseen_metric_value"),
            "supplementary_unseen_metric_std": result.get("supplementary_unseen_metric_std"),
            "supplementary_unseen_evaluation_contract": result.get("supplementary_unseen_evaluation_contract"),
            "supplementary_unseen_eval_time_s": timing.get("supplementary_unseen_eval_time_s"),
        }
    ]


def _attach_benchmark_report(result: dict, *, benchmark: dict | None, result_path: str, log_path: str) -> None:
    if not isinstance(benchmark, dict) or not benchmark.get("name"):
        return
    benchmark_rows = _build_benchmark_rows(result, benchmark=benchmark)
    report_path = _benchmark_report_path(result_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(
            {
                "schema_version": "project_benchmark.v1",
                "report_kind": str(result.get("mode", "single")),
                "is_aggregate": bool(result.get("mode") in {"batch", "matrix"}),
                "project": "SEGAC_R",
                "benchmark_name": benchmark.get("name"),
                "benchmark_family": benchmark.get("family"),
                "metric_name": benchmark.get("metric_name", "metric"),
                "run_name": result.get("run_name"),
                "scenario": result.get("scenario"),
                "result_path": result_path,
                "log_path": log_path,
                "task_family": "SOTA",
                "primary_metric_name": benchmark.get("metric_name", "metric"),
                "benchmark_rows": benchmark_rows,
                "native_metrics": {
                    "records": result.get("records"),
                    "eval_records": result.get("eval_records"),
                    "train_eval_records": result.get("train_eval_records"),
                    "best_metric": result.get("best_metric"),
                    "train_mean_score": result.get("train_mean_score"),
                    "train_eval_metric_name": result.get("train_eval_metric_name"),
                    "train_eval_metric_value": result.get("train_eval_metric_value"),
                    "train_eval_metric_std": result.get("train_eval_metric_std"),
                    "eval_metric_name": result.get("eval_metric_name"),
                    "eval_metric_value": result.get("eval_metric_value"),
                    "eval_metric_std": result.get("eval_metric_std"),
                    "supplementary_unseen_records": result.get("supplementary_unseen_records"),
                    "paper_supports_unseen_destination": PAPER_SUPPORTS_UNSEEN_DESTINATION,
                    "reproduction_supports_unseen_destination": REPRODUCTION_SUPPORTS_UNSEEN_DESTINATION,
                    "capability_mismatch_note": CAPABILITY_MISMATCH_NOTE,
                    "train_ods_ref": result.get("train_ods_ref"),
                    "eval_ods_ref": result.get("eval_ods_ref"),
                    "supplementary_unseen_eval_ods_ref": result.get("supplementary_unseen_eval_ods_ref"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    result["benchmark_name"] = benchmark.get("name")
    result["benchmark_family"] = benchmark.get("family")
    result["benchmark_metric_name"] = benchmark.get("metric_name", "metric")
    result["benchmark_rows"] = benchmark_rows
    result["benchmark_report_path"] = report_path.as_posix()


def _eval_over_alphas(
    trainer: GeneralizedAC,
    t_let: float,
    alphas,
    eval_cfg: dict,
    tag: str,
    logger=None,
) -> list[tuple[float, float]]:
    alpha_values = _as_list(alphas)
    if not alpha_values:
        return []

    num_eval = int(eval_cfg.get("num_eval", 5))
    epi_size = int(eval_cfg.get("epi_size", 50))
    results = []
    for alpha in alpha_values:
        alpha = float(alpha)
        trainer.modify_time_budget(alpha * float(t_let))
        scores = trainer.eval(num_eval=num_eval, epi_size=epi_size, tag=f"{tag}:alpha", emit=False)
        results.append((alpha, mean_score(scores)))
    if logger is not None:
        logger.log("eval_alpha", eval_tag=tag, summary=pair_summary(results))
    return results


def _evaluate_loaded_model(
    trainer_cfg: dict,
    map_info: MapInfo,
    load_path: str,
    eval_ods: list[list[int]],
    max_steps: int,
    alpha_train: float,
    time_budget: float,
    policy_mode: str,
    online_eval_device: str,
    loss_type: str,
    eval_cfg: dict,
    eval_alphas,
    logger=None,
) -> list[tuple[str, float]]:
    load_means: list[tuple[str, float]] = []
    for eval_origin, eval_destination in eval_ods:
        eval_env = Env(
            map_info=map_info,
            origin=int(eval_origin),
            destination=int(eval_destination),
            max_steps=max_steps,
        )
        eval_t_let = _get_t_let(eval_env, eval_origin)
        eval_trainer = GeneralizedAC(
            env=eval_env,
            time_budget=time_budget,
            buffer_size=int(trainer_cfg.get("buffer_size", 80)),
            lr=float(trainer_cfg.get("lr", 1e-2)),
            mode=policy_mode,
            with_critic=bool(trainer_cfg.get("with_critic", True)),
            device=online_eval_device,
            loss_type=loss_type,
            use_episode_budget=False,
            logger=logger,
        )
        eval_trainer.load(load_path, load_opt=False)
        eval_trainer.modify_time_budget(alpha_train * eval_t_let)

        eval_tag = f"after_load:{eval_origin}->{eval_destination}"
        eval_scores = eval_trainer.eval(
            num_eval=int(eval_cfg.get("num_eval", 5)),
            epi_size=int(eval_cfg.get("epi_size", 50)),
            tag=eval_tag,
        )
        load_means.append((format_od((eval_origin, eval_destination)), mean_score(eval_scores)))

        if eval_alphas is not None:
            _eval_over_alphas(
                eval_trainer,
                t_let=eval_t_let,
                alphas=eval_alphas,
                eval_cfg=eval_cfg,
                tag=f"after_load({eval_origin}->{eval_destination})",
                logger=logger,
            )
    return load_means


def execute_run_config(config: dict) -> dict:
    if config["execution_mode"] != "single":
        raise ValueError(f"run_single expects execution_mode=single, got {config['execution_mode']}")

    seed = int(config.get("seed", 0))
    deterministic = bool(config.get("deterministic", False))
    policy_mode = str(config.get("mode", "on-policy"))
    loss_type = str(config.get("loss_type", "mse"))
    requested_device = str(config.get("device", "auto"))
    device = resolve_device(requested_device)
    online_eval_device_requested = str(config.get("online_eval_device", "cpu"))
    online_eval_device = resolve_device(online_eval_device_requested)
    set_seed(seed, deterministic=deterministic)

    dataset_cfg = config["dataset"]
    benchmark_cfg = dict(config.get("benchmark") or {})
    train_ods, eval_ods = parse_ods_config(config)
    if not train_ods:
        raise ValueError("Single runner requires at least one training OD in ods.train.")

    origin = int(dataset_cfg.get("origin", train_ods[0][0]))
    destination = int(dataset_cfg.get("destination", train_ods[0][1]))
    max_steps = int(dataset_cfg.get("max_steps", 0))
    csv_path = _resolve_dataset_csv(config)
    csv_name = str(dataset_cfg.get("csv_name", "sioux_network"))
    dataset_mode = _resolve_dataset_mode(csv_path=csv_path)

    output_cfg = config["output"]
    log_dir = output_cfg["log_dir"]
    ckpt_dir = output_cfg["ckpt_dir"]
    result_path = output_cfg["result_path"]
    os.makedirs(log_dir, exist_ok=True)
    os.makedirs(ckpt_dir, exist_ok=True)

    with create_run_logger(
        mode="single",
        run_name=str(config["run_name"]),
        output=output_cfg,
        name_token=csv_name,
    ) as logger:
        logger.log(
            "run_start",
            algorithm="SE-GAC",
            mode="single",
            policy_mode=policy_mode,
            run_name=config["run_name"],
            scenario=config.get("scenario_name"),
            seed=seed,
            config_path=config["config_path"],
            output_path=result_path,
        )
        logger.log(
            "setup",
            script="scripts/run_single.py",
            seed=seed,
            deterministic=deterministic,
            mode=policy_mode,
            device=device,
            online_eval_device=online_eval_device,
            loss_type=loss_type,
            log_path=logger.log_path,
        )

        map_info = MapInfo(csv_path, is_multi=True)
        if max_steps <= 0:
            max_steps = int(2 * map_info.n_node)

        env = Env(map_info=map_info, origin=origin, destination=destination, max_steps=max_steps)
        budget_cfg = config.get("budget", {})
        alpha_train = float(budget_cfg.get("alpha", 1.0))
        eval_alphas = budget_cfg.get("eval_alphas", None)
        budget_source = "alpha_times_t_let"

        trainer_cfg = config.get("trainer", {})
        t_let = _get_t_let(env, origin)
        time_budget = float(trainer_cfg.get("time_budget", 0.0))
        if time_budget <= 0.0:
            time_budget = alpha_train * t_let

        if not eval_ods:
            eval_ods = [[origin, destination]]

        trainer = GeneralizedAC(
            env=env,
            time_budget=time_budget,
            buffer_size=int(trainer_cfg.get("buffer_size", 80)),
            lr=float(trainer_cfg.get("lr", 1e-2)),
            mode=policy_mode,
            with_critic=bool(trainer_cfg.get("with_critic", True)),
            device=device,
            loss_type=loss_type,
            use_episode_budget=False,
            with_wis=trainer_cfg.get("with_wis", True if policy_mode == "off-policy" else None),
            with_varcon=trainer_cfg.get("with_varcon", True if policy_mode == "off-policy" else None),
            logger=logger,
        )

        train_cfg = config.get("train", {})
        epochs = int(train_cfg.get("epochs", 30))
        collect_batch_size = int(train_cfg.get("collect_batch_size", 10))
        update_batch_size = int(train_cfg.get("update_batch_size", collect_batch_size))
        eval_cfg, with_eval, int_eval = _resolve_single_eval_config(config)
        after_train_eval_enabled = bool(eval_cfg.get("enable_after_train", True))
        early_stop_cfg = parse_early_stop_config(config)
        if early_stop_cfg["enable"] and not with_eval:
            raise ValueError("Early stop requires `train.with_eval=true` in the single runner.")
        if early_stop_cfg["enable"] and int_eval <= 0:
            raise ValueError("Early stop requires `train.int_eval > 0` in the single runner.")

        monitor = EarlyStopController(
            enabled=bool(early_stop_cfg["enable"]),
            patience=int(early_stop_cfg["patience"]),
            min_delta=float(early_stop_cfg["min_delta"]),
            warmup_steps=int(early_stop_cfg["warmup_steps"]),
        )

        logger.log(
            "run",
            dataset=csv_name,
            train_od=format_od((origin, destination)),
            eval_ods=format_ods(eval_ods, limit=4),
            mode=trainer.mode,
            with_critic=trainer.critic is not None,
            time_budget=trainer.time_budget,
            buffer_size=trainer.buffer_size,
            lr=float(trainer_cfg.get("lr", 1e-2)),
            max_steps=max_steps,
            epochs=epochs,
            collect_batch=collect_batch_size,
            update_batch=update_batch_size,
            int_eval=int_eval,
            train_eval_enabled=with_eval,
            after_train_eval_enabled=after_train_eval_enabled,
            early_stop=monitor.enabled,
        )
        logger.log(
            "budget",
            train_od=format_od((origin, destination)),
            t_let=t_let,
            alpha=alpha_train,
            time_budget=time_budget,
        )

        warm_cfg = config.get("warm_start", {})
        warm_start_time_s = 0.0
        if bool(warm_cfg.get("enable", True)):
            warm_start_started = perf_counter()
            trainer.warm_start(
                num_train=int(warm_cfg.get("num_train", 10)),
                batch_size=int(warm_cfg.get("batch_size", 20)),
                epsilon=float(warm_cfg.get("epsilon", 0.0)),
                collect_episodes=int(warm_cfg.get("collect_episodes", max(256, trainer.buffer_size))),
            )
            warm_start_time_s = perf_counter() - warm_start_started

        ckpt_name_pattern = str(output_cfg.get("ckpt_name_pattern", "{run_name}_{mode}.pt"))
        ckpt_path = os.path.join(
            ckpt_dir,
            ckpt_name_pattern.format(
                run_name=config["run_name"],
                csv=csv_name,
                mode=policy_mode,
                origin=origin,
                destination=destination,
            ),
        )
        last_ckpt_path, best_ckpt_path = checkpoint_paths(ckpt_path)

        def _train_eval(step: int) -> float:
            trainer.modify_time_budget(alpha_train * t_let)
            scores = trainer.eval(
                num_eval=int(eval_cfg.get("num_eval", 5)),
                epi_size=int(eval_cfg.get("epi_size", 50)),
                tag="train_eval",
            )
            return mean_score(scores)

        def _save_best(step: int, metric: float) -> None:
            trainer.save(best_ckpt_path)
            logger.log("checkpoint", kind="best", step=step, metric=metric, path=best_ckpt_path)

        train_started = perf_counter()
        train_out = trainer.train(
            num_train=epochs,
            collect_batch_size=collect_batch_size,
            update_batch_size=update_batch_size,
            with_eval=with_eval,
            int_eval=int_eval,
            eval_fn=_train_eval if with_eval else None,
            early_stop=monitor,
            on_best=_save_best,
        )
        train_time_s = perf_counter() - train_started
        logger.log(
            "train_summary",
            score_mean=float(train_out.get("score_mean", 0.0)),
            p_loss_mean=float(train_out.get("p_loss_mean", 0.0)),
            c_loss_mean=float(train_out.get("c_loss_mean", 0.0)),
            best_metric=float(train_out.get("best_metric", 0.0)),
            best_step=int(train_out.get("best_step", 0)),
            epochs_ran=int(train_out.get("epochs_ran", epochs)),
            stopped_early=bool(train_out.get("stopped_early", False)),
            last_scores=curve_tail(train_out.get("pi_score", []), tail=5),
        )

        trainer.modify_time_budget(alpha_train * t_let)
        after_train_eval_time_s = None
        after_train_scores: list[float] = []
        alpha_results = []
        if after_train_eval_enabled:
            after_train_eval_started = perf_counter()
            after_train_scores = trainer.eval(
                num_eval=int(eval_cfg.get("num_eval", 5)),
                epi_size=int(eval_cfg.get("epi_size", 50)),
                tag="after_train",
            )
            if eval_alphas is not None:
                alpha_results = _eval_over_alphas(
                    trainer,
                    t_let=t_let,
                    alphas=eval_alphas,
                    eval_cfg=eval_cfg,
                    tag="after_train",
                    logger=logger,
                )
            after_train_eval_time_s = perf_counter() - after_train_eval_started

        trainer.save(last_ckpt_path)
        logger.log("checkpoint", kind="last", path=last_ckpt_path)

        load_path = best_ckpt_path if monitor.best_step > 0 and os.path.exists(best_ckpt_path) else last_ckpt_path
        load_source = "best" if load_path == best_ckpt_path else "last"
        after_load_eval_started = perf_counter()
        load_means = _evaluate_loaded_model(
            trainer_cfg=trainer_cfg,
            map_info=map_info,
            load_path=load_path,
            eval_ods=eval_ods,
            max_steps=max_steps,
            alpha_train=alpha_train,
            time_budget=time_budget,
            policy_mode=policy_mode,
            online_eval_device=online_eval_device,
            loss_type=loss_type,
            eval_cfg=eval_cfg,
            eval_alphas=eval_alphas,
            logger=logger,
        )
        after_load_eval_time_s = perf_counter() - after_load_eval_started

        logger.log(
            "final",
            train_mean=mean_score(after_train_scores) if after_train_scores else None,
            load_mean=mean_score([score for _od, score in load_means]),
            load_source=load_source,
            best_metric=float(train_out.get("best_metric", 0.0)),
            best_step=int(train_out.get("best_step", 0)),
            load_ods="[" + ", ".join(f"{od}:{score:.3f}" for od, score in load_means) + "]",
            alpha_sweep=pair_summary(alpha_results),
        )

        result = {
            "schema_version": "segac_r.v1",
            "algorithm": "SE-GAC",
            "mode": "single",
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
            "time_contract": "offline_warm_start_plus_train_online_eval",
            "device_note": "after_load_eval_uses_online_eval_device",
            "training_semantics": "single_od_upstream_style_training",
            "origin": origin,
            "destination": destination,
            "train_od_count": len(train_ods),
            "eval_od_count": len(eval_ods),
            "budget": time_budget,
            "budget_alpha": alpha_train,
            "budget_source": budget_source,
            "t_let": t_let,
            "mean_score": mean_score([score for _od, score in load_means]),
            "std_score": float(np.std([score for _od, score in load_means])) if load_means else 0.0,
            "train_mean_score": mean_score(after_train_scores) if after_train_scores else None,
            "episodes_ran": int(train_out.get("epochs_ran", 0)),
            "stopped_early": bool(train_out.get("stopped_early", False)),
            "best_metric": float(train_out.get("best_metric", 0.0)),
            "best_step": int(train_out.get("best_step", 0)),
            "checkpoint_source": load_source,
            "checkpoint_path": load_path,
            "last_checkpoint_path": last_ckpt_path,
            "best_checkpoint_path": best_ckpt_path,
            "log_path": str(logger.log_path),
            "timing": {
                "warm_start_time_s": warm_start_time_s,
                "train_time_s": train_time_s,
                "after_train_eval_time_s": after_train_eval_time_s,
                "after_load_eval_time_s": after_load_eval_time_s,
                "cpu_after_load_eval_time_s": after_load_eval_time_s if online_eval_device == "cpu" else None,
                "offline_time_s": warm_start_time_s + train_time_s,
                "online_time_s": float(after_train_eval_time_s or 0.0) + after_load_eval_time_s,
                "total_time_s": warm_start_time_s + train_time_s + float(after_train_eval_time_s or 0.0) + after_load_eval_time_s,
            },
            "records": [{"od": od, "mean_score": score} for od, score in load_means],
        }
        result["timing"] = _standardize_timing(dict(result["timing"]))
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


def run_single(config_path: str | dict) -> dict:
    config = dict(config_path) if isinstance(config_path, dict) else load_run_config(config_path)
    return execute_run_config(config)
