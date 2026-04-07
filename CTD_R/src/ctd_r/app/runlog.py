from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class OutputConfig:
    log_dir: Path
    ckpt_dir: Path
    log_name_pattern: str
    ckpt_name_pattern: str


@dataclass(frozen=True)
class CheckpointConfig:
    enabled: bool
    every_episodes: int
    save_latest: bool
    save_best: bool


@dataclass(frozen=True)
class EarlyStopConfig:
    enabled: bool
    metric: str
    patience_intervals: int
    min_delta: float
    warmup_episodes: int


@dataclass(frozen=True)
class ResumeConfig:
    enabled: bool
    checkpoint_dir: Path | None


@dataclass
class RunLogger:
    log_path: Path

    def __post_init__(self) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = self.log_path.open("a", encoding="utf-8")

    def log(self, event: str, **fields: object) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        parts = [f"[{timestamp}]", event]
        for key, value in fields.items():
            parts.append(f"{key}={_format_value(value)}")
        line = " ".join(parts)
        print(line)
        self._handle.write(line + "\n")
        self._handle.flush()

    def close(self) -> None:
        self._handle.close()

    def __enter__(self) -> RunLogger:
        return self

    def __exit__(self, exc_type: object, exc: object, exc_tb: object) -> None:
        self.close()


@dataclass
class EarlyStopController:
    config: EarlyStopConfig
    best_metric: float | None = None
    best_episode: int | None = None
    stale_intervals: int = 0

    def update(self, *, episode: int, metric_value: float) -> tuple[bool, bool]:
        if not self.config.enabled:
            return False, False
        is_best = False
        if self.best_metric is None or metric_value < self.best_metric - self.config.min_delta:
            self.best_metric = metric_value
            self.best_episode = episode
            self.stale_intervals = 0
            is_best = True
        else:
            self.stale_intervals += 1
        should_stop = episode >= self.config.warmup_episodes and self.stale_intervals >= self.config.patience_intervals
        return is_best, should_stop


@dataclass
class CheckpointRecorder:
    mode: str
    name_token: str
    timestamp: str
    output: OutputConfig
    checkpoint: CheckpointConfig
    written_paths: list[Path] = field(default_factory=list)

    def save(self, snapshot: dict[str, Any], *, episode: int, algorithm: str, run_index: int, tag: str) -> Path | None:
        if not self.checkpoint.enabled:
            return None
        checkpoint_name = self.output.ckpt_name_pattern.format(
            csv=self.name_token,
            mode=self.mode,
            ts=self.timestamp,
            algorithm=algorithm,
            run=run_index + 1,
            episode=episode,
            tag=tag,
        )
        checkpoint_path = self.output.ckpt_dir / checkpoint_name
        checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        checkpoint_path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
        if checkpoint_path not in self.written_paths:
            self.written_paths.append(checkpoint_path)
        return checkpoint_path


@dataclass
class RuntimeSession:
    mode: str
    run_name: str
    timestamp: str
    logger: RunLogger
    checkpoint_recorder: CheckpointRecorder
    checkpoint: CheckpointConfig
    early_stop: EarlyStopConfig
    resume: ResumeConfig
    resume_events: list[dict[str, object]] = field(default_factory=list)

    def _checkpoint_tag(self, snapshot: dict[str, object], base_tag: str) -> str:
        tag_parts: list[str] = []
        zeta_value = snapshot.get("zeta")
        if zeta_value is not None:
            tag_parts.append(f"zeta_{float(zeta_value):g}".replace(".", "p"))
        lambda_variance = snapshot.get("lambda_variance")
        if lambda_variance is not None:
            tag_parts.append(f"lambda_var_{float(lambda_variance):g}".replace(".", "p"))
        tag_parts.append(base_tag)
        return "_".join(tag_parts)

    def progress_callback(self, snapshot: dict[str, object]) -> None:
        self.logger.log(
            "interval",
            zeta=snapshot.get("zeta"),
            lambda_mean=snapshot.get("lambda_mean"),
            lambda_variance=snapshot.get("lambda_variance"),
            algorithm=snapshot["algorithm"],
            run=snapshot["run_index"] + 1,
            episode=snapshot["episode"],
            current_objective=snapshot["current_objective"],
            mean_policy_gap=snapshot["mean_policy_gap"],
            path_mode=snapshot["current_path_mode"],
            reached_destination=snapshot["episode_outcome"]["reached_destination"],
        )
        if self.checkpoint.enabled and snapshot["episode"] % self.checkpoint.every_episodes == 0:
            if self.checkpoint.save_latest:
                latest_tag = self._checkpoint_tag(snapshot, "latest")
                checkpoint_path = self.checkpoint_recorder.save(
                    snapshot,
                    episode=snapshot["episode"],
                    algorithm=str(snapshot["algorithm"]),
                    run_index=int(snapshot["run_index"]),
                    tag=latest_tag,
                )
                if checkpoint_path is not None:
                    self.logger.log("checkpoint_saved", tag=latest_tag, path=checkpoint_path)
            if self.checkpoint.save_best and snapshot["is_best"]:
                best_tag = self._checkpoint_tag(snapshot, "best")
                checkpoint_path = self.checkpoint_recorder.save(
                    snapshot,
                    episode=snapshot["episode"],
                    algorithm=str(snapshot["algorithm"]),
                    run_index=int(snapshot["run_index"]),
                    tag=best_tag,
                )
                if checkpoint_path is not None:
                    self.logger.log("checkpoint_saved", tag=best_tag, path=checkpoint_path)
        if snapshot["should_stop"]:
            self.logger.log(
                "early_stop",
                zeta=snapshot.get("zeta"),
                algorithm=snapshot["algorithm"],
                run=snapshot["run_index"] + 1,
                episode=snapshot["episode"],
                mean_policy_gap=snapshot["mean_policy_gap"],
            )

    def record_resume_loaded(self, metadata: dict[str, object]) -> None:
        resume_event = {
            "zeta": metadata.get("zeta"),
            "lambda_mean": metadata.get("lambda_mean"),
            "lambda_variance": metadata.get("lambda_variance"),
            "algorithm": str(metadata["algorithm"]),
            "run_index": int(metadata["run_index"]),
            "episode": int(metadata["episode"]),
            "checkpoint_path": str(metadata["checkpoint_path"]),
        }
        self.resume_events.append(resume_event)
        self.logger.log(
            "resume_loaded",
            zeta=resume_event.get("zeta"),
            lambda_mean=resume_event.get("lambda_mean"),
            lambda_variance=resume_event.get("lambda_variance"),
            algorithm=resume_event["algorithm"],
            run=resume_event["run_index"] + 1,
            resume_episode=resume_event["episode"],
            checkpoint_path=resume_event["checkpoint_path"],
        )


def create_timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def create_run_logger(*, mode: str, output: OutputConfig, name_token: str, timestamp: str | None = None) -> RunLogger:
    timestamp_value = timestamp or create_timestamp()
    log_name = output.log_name_pattern.format(csv=name_token, mode=mode, ts=timestamp_value)
    return RunLogger(log_path=output.log_dir / log_name)


def create_checkpoint_recorder(
    *,
    mode: str,
    output: OutputConfig,
    checkpoint: CheckpointConfig,
    name_token: str,
    timestamp: str,
) -> CheckpointRecorder:
    return CheckpointRecorder(
        mode=mode,
        name_token=name_token,
        timestamp=timestamp,
        output=output,
        checkpoint=checkpoint,
    )


def create_runtime_session(
    *,
    mode: str,
    run_name: str,
    output: OutputConfig,
    checkpoint: CheckpointConfig,
    early_stop: EarlyStopConfig,
    resume: ResumeConfig,
) -> RuntimeSession:
    timestamp = create_timestamp()
    name_token = name_token_from_run_name(run_name)
    logger = create_run_logger(mode=mode, output=output, name_token=name_token, timestamp=timestamp)
    checkpoint_recorder = create_checkpoint_recorder(
        mode=mode,
        output=output,
        checkpoint=checkpoint,
        name_token=name_token,
        timestamp=timestamp,
    )
    return RuntimeSession(
        mode=mode,
        run_name=run_name,
        timestamp=timestamp,
        logger=logger,
        checkpoint_recorder=checkpoint_recorder,
        checkpoint=checkpoint,
        early_stop=early_stop,
        resume=resume,
    )


def annotate_runtime_summary(summary: dict[str, object], session: RuntimeSession) -> None:
    summary["log_path"] = str(session.logger.log_path)
    summary["checkpoint_paths"] = [str(path) for path in session.checkpoint_recorder.written_paths]
    summary["checkpoint_enabled"] = session.checkpoint.enabled
    summary["early_stop_enabled"] = session.early_stop.enabled
    summary["resume_enabled"] = session.resume.enabled
    summary["resume_loaded_count"] = len(session.resume_events)
    summary["runtime"] = {
        "mode": session.mode,
        "timestamp": session.timestamp,
        "log_path": str(session.logger.log_path),
        "checkpoint_dir": str(session.checkpoint_recorder.output.ckpt_dir),
        "checkpoint_paths": [str(path) for path in session.checkpoint_recorder.written_paths],
        "checkpoint_enabled": session.checkpoint.enabled,
        "early_stop_enabled": session.early_stop.enabled,
        "resume_enabled": session.resume.enabled,
        "resume_checkpoint_dir": str(session.resume.checkpoint_dir) if session.resume.checkpoint_dir is not None else None,
        "resume_loaded_count": len(session.resume_events),
        "resume_loaded_runs": list(session.resume_events),
    }


def close_runtime_session(session: RuntimeSession) -> None:
    session.logger.close()


def default_early_stop_config() -> EarlyStopConfig:
    return EarlyStopConfig(
        enabled=False,
        metric="policy_gap",
        patience_intervals=10,
        min_delta=0.0,
        warmup_episodes=0,
    )


def load_latest_resume_snapshots(
    *,
    checkpoint_dir: Path,
    run_name: str,
    phase_name: str,
    zeta: float | None = None,
) -> dict[tuple[str, int], dict[str, Any]]:
    if not checkpoint_dir.is_dir():
        raise FileNotFoundError(f"resume checkpoint directory does not exist: {checkpoint_dir}")

    selected_snapshots: dict[tuple[str, int], dict[str, Any]] = {}
    for checkpoint_path in sorted(checkpoint_dir.glob("*.ckpt.json")):
        snapshot = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if snapshot.get("run_name") != run_name or snapshot.get("phase") != phase_name:
            continue
        snapshot_zeta = snapshot.get("zeta")
        if zeta is not None:
            if snapshot_zeta is not None and not math.isclose(float(snapshot_zeta), zeta, rel_tol=0.0, abs_tol=1e-12):
                continue
        algorithm_name = str(snapshot["algorithm"])
        run_index = int(snapshot["run_index"])
        resume_key = (algorithm_name, run_index)
        previous = selected_snapshots.get(resume_key)
        if previous is None or int(snapshot["episode"]) > int(previous["episode"]):
            normalized_snapshot = dict(snapshot)
            normalized_snapshot["checkpoint_path"] = str(checkpoint_path)
            selected_snapshots[resume_key] = normalized_snapshot

    if not selected_snapshots:
        raise ValueError(
            f"no matching checkpoints found in {checkpoint_dir} for run_name={run_name}, phase={phase_name}"
        )
    return selected_snapshots


def name_token_from_run_name(run_name: str) -> str:
    return run_name.replace(" ", "_")


def _format_value(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.6f}"
    if isinstance(value, Path):
        return str(value)
    return str(value)
