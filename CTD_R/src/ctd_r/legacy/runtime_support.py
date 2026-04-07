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


def default_early_stop_config() -> EarlyStopConfig:
    return EarlyStopConfig(
        enabled=False,
        metric="policy_gap",
        patience_intervals=10,
        min_delta=0.0,
        warmup_episodes=0,
    )


def load_output_config(*, config_dir: Path, output_root: Path, raw_output: dict[str, Any] | None) -> OutputConfig:
    output_dict = raw_output or {}
    return OutputConfig(
        log_dir=_resolve_output_path(config_dir, output_root, output_dict.get("log_dir", "logs")),
        ckpt_dir=_resolve_output_path(config_dir, output_root, output_dict.get("ckpt_dir", "checkpoints")),
        log_name_pattern=str(output_dict.get("log_name_pattern", "{csv}_{mode}_{ts}.log")),
        ckpt_name_pattern=str(
            output_dict.get("ckpt_name_pattern", "{csv}_{mode}_{ts}_{algorithm}_run{run}_{tag}.ckpt.json")
        ),
    )


def load_checkpoint_config(raw_checkpoint: dict[str, Any] | None) -> CheckpointConfig:
    checkpoint_dict = raw_checkpoint or {}
    return CheckpointConfig(
        enabled=bool(checkpoint_dict.get("enabled", False)),
        every_episodes=int(checkpoint_dict.get("every_episodes", 1000)),
        save_latest=bool(checkpoint_dict.get("save_latest", True)),
        save_best=bool(checkpoint_dict.get("save_best", False)),
    )


def load_early_stop_config(raw_early_stop: dict[str, Any] | None) -> EarlyStopConfig:
    early_stop_dict = raw_early_stop or {}
    return EarlyStopConfig(
        enabled=bool(early_stop_dict.get("enabled", False)),
        metric=str(early_stop_dict.get("metric", "policy_gap")),
        patience_intervals=int(early_stop_dict.get("patience_intervals", 10)),
        min_delta=float(early_stop_dict.get("min_delta", 0.0)),
        warmup_episodes=int(early_stop_dict.get("warmup_episodes", 0)),
    )


def load_resume_config(
    *,
    config_dir: Path,
    output_root: Path,
    raw_resume: dict[str, Any] | None,
) -> ResumeConfig:
    resume_dict = raw_resume or {}
    raw_checkpoint_dir = resume_dict.get("checkpoint_dir")
    checkpoint_dir = None
    if raw_checkpoint_dir not in (None, ""):
        checkpoint_dir = _resolve_output_path(config_dir, output_root, raw_checkpoint_dir)
    return ResumeConfig(
        enabled=bool(resume_dict.get("enabled", False)),
        checkpoint_dir=checkpoint_dir,
    )


def validate_output_dict(raw_output: dict[str, Any]) -> None:
    for key in ("log_name_pattern", "ckpt_name_pattern"):
        if key in raw_output and not str(raw_output[key]).strip():
            raise ValueError(f"{key} must be a non-empty string")


def validate_checkpoint_dict(raw_checkpoint: dict[str, Any]) -> None:
    if "every_episodes" in raw_checkpoint and int(raw_checkpoint["every_episodes"]) <= 0:
        raise ValueError("checkpoint.every_episodes must be positive")


def validate_early_stop_dict(raw_early_stop: dict[str, Any]) -> None:
    if "metric" in raw_early_stop and str(raw_early_stop["metric"]) != "policy_gap":
        raise ValueError("early_stop.metric must be 'policy_gap'")
    if "patience_intervals" in raw_early_stop and int(raw_early_stop["patience_intervals"]) <= 0:
        raise ValueError("early_stop.patience_intervals must be positive")
    if "min_delta" in raw_early_stop and float(raw_early_stop["min_delta"]) < 0:
        raise ValueError("early_stop.min_delta must be non-negative")
    if "warmup_episodes" in raw_early_stop and int(raw_early_stop["warmup_episodes"]) < 0:
        raise ValueError("early_stop.warmup_episodes must be non-negative")


def validate_resume_dict(raw_resume: dict[str, Any]) -> None:
    enabled = bool(raw_resume.get("enabled", False))
    checkpoint_dir = raw_resume.get("checkpoint_dir")
    if enabled and checkpoint_dir in (None, ""):
        raise ValueError("resume.checkpoint_dir must be provided when resume.enabled is true")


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
            if snapshot_zeta is not None and not math.isclose(
                float(snapshot_zeta),
                zeta,
                rel_tol=0.0,
                abs_tol=1e-12,
            ):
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


def _resolve_output_path(config_dir: Path, output_root: Path, raw_path: str | Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    if len(path.parts) == 1:
        return (output_root / path).resolve()
    return (config_dir / path).resolve()


def _format_value(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.6f}"
    if isinstance(value, Path):
        return str(value)
    return str(value)
