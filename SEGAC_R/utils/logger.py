"""Minimal stdout tee logger used by the training scripts.

The class keeps the original repository contract:
- `print(...)` still works
- output goes to terminal and to a log file
- every non-empty new line gets a timestamp
- `reset()` restores stdout
"""

from __future__ import annotations

from dataclasses import dataclass, field
import datetime as dt
import sys
from typing import TextIO


@dataclass
class Logger:
    """Tee stdout to a UTF-8 log file with timestamps."""

    file_name: str = "Default.log"
    flush_interval: int = 10
    terminal: TextIO = field(init=False)
    log: TextIO = field(init=False)
    _line_start: bool = field(default=True, init=False)
    _line_count: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        self.terminal = sys.stdout
        self.log = open(self.file_name, "a", encoding="utf-8")
        sys.stdout = self

    def __enter__(self) -> "Logger":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.reset()

    def _timestamp(self) -> str:
        return dt.datetime.now().strftime("[%Y-%m-%d %H:%M:%S] ")

    def _prefix_lines(self, message: str) -> str:
        if not message:
            return message

        chunks = []
        for line in message.splitlines(True):
            if self._line_start and line.strip():
                chunks.append(self._timestamp() + line)
            else:
                chunks.append(line)
            self._line_start = line.endswith("\n")
        return "".join(chunks)

    def write(self, message: str) -> None:
        text = self._prefix_lines(message)
        self.terminal.write(text)
        self.log.write(text)

        self._line_count += message.count("\n")
        if self._line_count >= int(self.flush_interval):
            self.flush()

    def flush(self) -> None:
        self._line_count = 0
        self.terminal.flush()
        self.log.flush()

    def reset(self) -> None:
        sys.stdout = self.terminal
        self.flush()
        self.log.close()
