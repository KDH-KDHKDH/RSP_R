from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, Mapping, Optional

from gp3_r.app.config import CheckpointConfig, OutputConfig, ResumeConfig


@dataclass
class RunLogger:
    mode: str
    run_name: str
    scenario_name: str
    log_path: Path
    event_log_path: Path

    def __post_init__(self) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.event_log_path.parent.mkdir(parents=True, exist_ok=True)
        self._text_handle = self.log_path.open("a", encoding="utf-8")
        self._event_handle = self.event_log_path.open("a", encoding="utf-8")

    def log(self, event: str, *, level: str = "info", **fields: object) -> Dict[str, object]:
        timestamp = _create_timestamp_text()
        record: Dict[str, object] = {
            "timestamp": timestamp,
            "level": level,
            "event": event,
            "mode": self.mode,
            "run_name": self.run_name,
            "scenario": self.scenario_name,
        }
        record.update({key: _normalize_value(value) for key, value in fields.items()})

        parts = ["[%s]" % timestamp, level.upper(), event]
        for key, value in fields.items():
            parts.append("%s=%s" % (key, _format_value(value)))
        line = " ".join(parts)
        print(line)
        self._text_handle.write(line + "\n")
        self._text_handle.flush()
        self._event_handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        self._event_handle.flush()
        return record

    def close(self) -> None:
        self._text_handle.close()
        self._event_handle.close()


@dataclass
class CheckpointRecorder:
    mode: str
    run_name: str
    output: OutputConfig
    checkpoint: CheckpointConfig
    timestamp: str
    written_paths: list[Path] = field(default_factory=list)

    def save(self, *, iteration: int, name_token: str, payload: Mapping[str, object], tag: Optional[str] = None) -> Path:
        checkpoint_name = self.output.ckpt_name_pattern.format(
            name_token=name_token,
            mode=self.mode,
            ts=self.timestamp,
            iteration=iteration,
            tag=tag or "latest",
        )
        checkpoint_path = self.output.ckpt_dir / checkpoint_name
        checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        checkpoint_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        if checkpoint_path not in self.written_paths:
            self.written_paths.append(checkpoint_path)
        return checkpoint_path


@dataclass
class RuntimeSession:
    mode: str
    run_name: str
    scenario_name: str
    timestamp: str
    logger: RunLogger
    checkpoint: CheckpointConfig
    resume: ResumeConfig
    checkpoint_recorder: CheckpointRecorder
    best_objective: Optional[float] = None
    resume_loaded_from: list[str] = field(default_factory=list)

    def checkpoint_payload(
        self,
        *,
        name_token: str,
        snapshot: Mapping[str, object],
        run_identity: Mapping[str, object],
    ) -> Optional[Path]:
        if not self.checkpoint.enabled:
            return None
        iteration = int(snapshot["iteration_count"])
        payload = dict(run_identity)
        payload.update({"mode": self.mode, "timestamp": self.timestamp, "algorithm_state": dict(snapshot)})
        checkpoint_path = self.checkpoint_recorder.save(
            iteration=iteration,
            name_token=name_token,
            payload=payload,
            tag="latest",
        )
        self.logger.log("checkpoint_saved", iteration=iteration, tag="latest", checkpoint_path=checkpoint_path)
        if self.checkpoint.save_best:
            objective_value = float(snapshot["best_objective"])
            is_best = self.best_objective is None or objective_value < self.best_objective - 1e-12
            if is_best:
                self.best_objective = objective_value
                best_path = self.checkpoint_recorder.save(
                    iteration=iteration,
                    name_token=name_token,
                    payload=payload,
                    tag="best",
                )
                self.logger.log("checkpoint_saved", iteration=iteration, tag="best", checkpoint_path=best_path)
        else:
            self.best_objective = float(snapshot["best_objective"])
        return checkpoint_path

    def record_resume_loaded(self, checkpoint_path: Path) -> None:
        self.resume_loaded_from.append(str(checkpoint_path))
        self.logger.log("resume_loaded", checkpoint_path=checkpoint_path)

    def close(self) -> None:
        self.logger.close()

    def __enter__(self) -> RuntimeSession:
        return self

    def __exit__(self, exc_type: object, exc: object, exc_tb: object) -> None:
        self.close()


def create_runtime_session(
    *,
    mode: str,
    run_name: str,
    scenario_name: str,
    output: OutputConfig,
    checkpoint: CheckpointConfig,
    resume: ResumeConfig,
    name_token: str,
) -> RuntimeSession:
    timestamp = create_timestamp()
    log_name = output.log_name_pattern.format(name_token=name_token, mode=mode, ts=timestamp)
    event_name = output.event_name_pattern.format(name_token=name_token, mode=mode, ts=timestamp)
    logger = RunLogger(
        mode=mode,
        run_name=run_name,
        scenario_name=scenario_name,
        log_path=(output.log_dir / log_name).resolve(),
        event_log_path=(output.event_log_dir / event_name).resolve(),
    )
    return RuntimeSession(
        mode=mode,
        run_name=run_name,
        scenario_name=scenario_name,
        timestamp=timestamp,
        logger=logger,
        checkpoint=checkpoint,
        resume=resume,
        checkpoint_recorder=CheckpointRecorder(
            mode=mode,
            run_name=run_name,
            output=output,
            checkpoint=checkpoint,
            timestamp=timestamp,
        ),
    )


def annotate_runtime_summary(summary: Dict[str, object], session: RuntimeSession) -> None:
    summary["log_path"] = str(session.logger.log_path)
    summary["runtime"] = {
        "timestamp": session.timestamp,
        "log_path": str(session.logger.log_path),
        "event_log_path": str(session.logger.event_log_path),
        "checkpoint_enabled": session.checkpoint.enabled,
        "checkpoint_paths": [str(path) for path in session.checkpoint_recorder.written_paths],
        "resume_enabled": session.resume.enabled,
        "resume_loaded_count": len(session.resume_loaded_from),
        "resume_loaded_from": list(session.resume_loaded_from),
    }


def close_runtime_session(session: RuntimeSession) -> None:
    session.close()


def create_timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def load_latest_checkpoint(
    *,
    checkpoint_dir: Path,
    run_name: str,
    scenario_name: str,
    origin: int,
    destination: int,
    zeta: float,
    solver_backend: str,
) -> Dict[str, object]:
    if not checkpoint_dir.is_dir():
        raise FileNotFoundError("resume checkpoint directory does not exist: %s" % checkpoint_dir)

    latest_payload: Optional[Dict[str, object]] = None
    latest_iteration = -1
    for checkpoint_path in checkpoint_dir.glob("*.ckpt.json"):
        payload = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if payload.get("run_name") != run_name or payload.get("scenario_name") != scenario_name:
            continue
        if int(payload.get("origin", -1)) != origin or int(payload.get("destination", -1)) != destination:
            continue
        if float(payload.get("zeta", -1.0)) != float(zeta):
            continue
        if str(payload.get("solver_backend")) != solver_backend:
            continue
        algorithm_state = payload.get("algorithm_state")
        if not isinstance(algorithm_state, dict):
            raise ValueError("checkpoint is missing algorithm_state: %s" % checkpoint_path)
        iteration_count = int(algorithm_state.get("iteration_count", -1))
        if iteration_count > latest_iteration:
            latest_payload = payload
            latest_payload["checkpoint_path"] = str(checkpoint_path)
            latest_iteration = iteration_count

    if latest_payload is None:
        raise ValueError(
            "no matching checkpoints found for run_name=%s, scenario=%s, origin=%s, destination=%s, zeta=%s"
            % (run_name, scenario_name, origin, destination, zeta)
        )
    return latest_payload


def format_run_header(config: object) -> str:
    return str(config)


def _create_timestamp_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _normalize_value(value: object) -> object:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, tuple):
        return [_normalize_value(item) for item in value]
    if isinstance(value, list):
        return [_normalize_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _normalize_value(item) for key, item in value.items()}
    return value


def _format_value(value: object) -> str:
    normalized = _normalize_value(value)
    if isinstance(normalized, float):
        return "%.6f" % normalized
    if isinstance(normalized, (list, dict)):
        return json.dumps(normalized, ensure_ascii=False)
    return str(normalized)
