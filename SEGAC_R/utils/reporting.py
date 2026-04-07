"""Structured log formatting helpers for SEGAC_R."""

from __future__ import annotations

from typing import Any, Iterable, Sequence

import numpy as np


def _format_float(value: float) -> str:
    return f"{float(value):.4f}"


def _format_value(value: Any) -> str:
    if isinstance(value, float):
        return _format_float(value)
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_format_value(v) for v in value) + "]"
    return str(value)


def format_od(od: Sequence[int] | tuple[int, int]) -> str:
    o, d = int(od[0]), int(od[1])
    return f"{o}->{d}"


def format_ods(ods: Iterable[Sequence[int]], limit: int = 6) -> str:
    od_list = [format_od(od) for od in ods]
    if len(od_list) <= limit:
        return "[" + ", ".join(od_list) + "]"
    head = ", ".join(od_list[:limit])
    return f"[{head}, ...(+{len(od_list) - limit})]"


def compact_path(path: Sequence[int], keep: int = 6) -> str:
    if len(path) <= keep:
        return "[" + ", ".join(str(int(x)) for x in path) + "]"
    tail = ", ".join(str(int(x)) for x in path[-keep:])
    return f"[..., {tail}]"


def curve_tail(values: Sequence[float], tail: int = 5) -> str:
    if len(values) == 0:
        return "[]"
    tail_vals = ", ".join(_format_float(float(v)) for v in values[-tail:])
    return f"[{tail_vals}]"


def mean_score(scores: Sequence[float]) -> float:
    if len(scores) == 0:
        return 0.0
    return float(np.asarray(list(scores), dtype=np.float32).mean())


def pair_summary(pairs: Sequence[tuple[float, float]], key_digits: int = 3, value_digits: int = 3) -> str:
    if len(pairs) == 0:
        return "[]"
    return "[" + ", ".join(
        f"{float(key):.{key_digits}f}:{float(value):.{value_digits}f}" for key, value in pairs
    ) + "]"


def kv_line(tag: str, **kwargs: Any) -> str:
    parts = [f"{key}={_format_value(value)}" for key, value in kwargs.items()]
    if len(parts) == 0:
        return f"[{tag}]"
    return f"[{tag}] " + " | ".join(parts)


def score_summary_line(tag: str, scores: Sequence[float], **kwargs: Any) -> str:
    arr = np.asarray(list(scores), dtype=np.float32)
    payload = dict(kwargs)
    if arr.size == 0:
        payload.update(n=0, mean=0.0, std=0.0)
    else:
        payload.update(
            n=int(arr.size),
            mean=float(arr.mean()),
            std=float(arr.std()),
        )
    return kv_line(tag, **payload)
