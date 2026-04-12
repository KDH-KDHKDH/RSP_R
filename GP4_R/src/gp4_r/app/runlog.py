from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Mapping


@dataclass
class RunLogger:
    log_path: Path

    def log(self, event: str, **payload: object) -> None:
        line = {
            "time": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            "event": event,
            **payload,
        }
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(line, ensure_ascii=False) + "\n")


def create_run_logger(run_name: str, mode: str, output: Mapping[str, object]) -> RunLogger:
    log_dir = Path(str(output.get("log_dir", "GP4_R/artifacts/logs")))
    log_dir.mkdir(parents=True, exist_ok=True)
    file_name = f"{run_name}_{mode}.jsonl"
    return RunLogger(log_path=log_dir / file_name)
