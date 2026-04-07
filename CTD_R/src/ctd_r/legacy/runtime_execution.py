from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .runtime_support import (
    CheckpointRecorder,
    CheckpointConfig,
    EarlyStopConfig,
    OutputConfig,
    ResumeConfig,
    RunLogger,
    create_checkpoint_recorder,
    create_run_logger,
    create_timestamp,
    name_token_from_run_name,
)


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
    logger = create_run_logger(
        mode=mode,
        output=output,
        name_token=name_token,
        timestamp=timestamp,
    )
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
        "resume_checkpoint_dir": (
            str(session.resume.checkpoint_dir) if session.resume.checkpoint_dir is not None else None
        ),
        "resume_loaded_count": len(session.resume_events),
        "resume_loaded_runs": list(session.resume_events),
    }


def close_runtime_session(session: RuntimeSession) -> None:
    session.logger.close()
