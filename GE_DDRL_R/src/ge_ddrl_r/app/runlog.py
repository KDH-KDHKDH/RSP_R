from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Mapping


@dataclass
class RunLogger:
    log_path: Path

    def log(self, event: str, **fields: object) -> None:
        payload = {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "event": event,
            **fields,
        }
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


def create_run_logger(run_name: str, mode: str, output: Mapping[str, object]) -> RunLogger:
    log_dir = Path(str(output.get("log_dir", "GE_DDRL_R/artifacts/logs")))
    log_path = log_dir / f"{run_name}_{mode}.log"
    return RunLogger(log_path=log_path)
