from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from ddp_r.app.config import OutputConfig


@dataclass
class RunLogger:
    mode: str
    run_name: str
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


def create_run_logger(
    *,
    mode: str,
    run_name: str,
    output: OutputConfig,
    name_token: str,
) -> RunLogger:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_name = output.log_name_pattern.format(csv=name_token, mode=mode, ts=timestamp)
    return RunLogger(mode=mode, run_name=run_name, log_path=output.log_dir / log_name)


def planned_checkpoint_path(
    *,
    mode: str,
    output: OutputConfig,
    name_token: str,
) -> Path:
    checkpoint_name = output.ckpt_name_pattern.format(csv=name_token, mode=mode)
    return output.ckpt_dir / checkpoint_name


def default_output_config(output_root: Path) -> OutputConfig:
    return OutputConfig(
        log_dir=(output_root / "logs").resolve(),
        ckpt_dir=(output_root / "checkpoints").resolve(),
        log_name_pattern="{csv}_{mode}_{ts}.log",
        ckpt_name_pattern="{csv}_{mode}.pt",
    )


def _format_value(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.6f}"
    if isinstance(value, Path):
        return str(value)
    return str(value)
