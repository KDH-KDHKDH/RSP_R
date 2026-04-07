from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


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
    output: dict[str, Any],
    name_token: str,
    map_name: str,
) -> RunLogger:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = Path(output["log_dir"])
    log_name_pattern = str(output.get("log_name_pattern", "{run_name}_{mode}_{ts}.log"))
    log_name = log_name_pattern.format(
        csv=name_token,
        run_name=run_name,
        mode=mode,
        ts=timestamp,
        map_name=map_name,
    )
    return RunLogger(mode=mode, run_name=run_name, log_path=log_dir / log_name)


def timestamp_now() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _format_value(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.6f}"
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(_format_value(item) for item in value) + "]"
    return str(value)
