"""Small runtime helpers shared by entry scripts.

These helpers intentionally do very little:
- load YAML and validate that the top level is a dict
- resolve the runtime device
- resolve the dataset CSV path
- parse `ods.train` / `ods.eval` with one explicit config shape
"""

from __future__ import annotations

import os
from typing import Any

import torch
import yaml

from .reporting import kv_line


def ensure_yaml_dict(payload: Any, path: str) -> dict[str, Any]:
    """Return a validated YAML mapping.

    The project uses mapping-style configs everywhere. Failing loudly here keeps
    the rest of the code simple.
    """

    if not isinstance(payload, dict):
        raise ValueError(f"Invalid yaml config: {path}")
    return payload


def load_yaml_config(path: str) -> dict[str, Any]:
    """Load a YAML config file and require a dict at the top level."""

    with open(path, "r", encoding="utf-8") as file:
        return ensure_yaml_dict(yaml.safe_load(file), path)


def resolve_device(device_cfg: Any) -> str:
    """Resolve `auto/cpu/cuda` to the actual runtime device string."""

    device = str(device_cfg or "auto").strip().lower()
    if device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if device.startswith("cuda") and not torch.cuda.is_available():
        print(
            kv_line(
                "warn",
                requested_device=device,
                resolved_device="cpu",
                reason="cuda_unavailable",
            )
        )
        return "cpu"
    return device


def resolve_csv_path(root: str, csv_name: str) -> str:
    """Return the expected dataset CSV path and fail loudly if it is missing."""

    csv_path = os.path.join(root, "maps", f"{csv_name}.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"csv not found: {csv_path}")
    return csv_path


def checkpoint_paths(base_path: str) -> tuple[str, str]:
    """Return `(last_path, best_path)` for one checkpoint target."""

    stem, ext = os.path.splitext(base_path)
    if not ext:
        ext = ".pt"
        base_path = stem + ext
    return base_path, f"{stem}_best{ext}"


def parse_early_stop_config(cfg: dict[str, Any]) -> dict[str, Any]:
    """Parse one explicit early-stop config block."""

    raw_cfg = cfg.get("early_stop", {})
    if raw_cfg is None:
        raw_cfg = {}
    if not isinstance(raw_cfg, dict):
        raise ValueError("Expected `early_stop` to be a dict.")

    return {
        "enable": bool(raw_cfg.get("enable", False)),
        "patience": int(raw_cfg.get("patience", 0)),
        "min_delta": float(raw_cfg.get("min_delta", 0.0)),
        "warmup_steps": int(raw_cfg.get("warmup_steps", 0)),
    }


def _normalize_ods(name: str, payload: Any) -> list[list[int]]:
    """Normalize an OD list into `[[origin, destination], ...]`."""

    if payload is None:
        return []
    if not isinstance(payload, list):
        raise ValueError(f"Expected ods.{name} to be a list of [origin, destination].")

    out: list[list[int]] = []
    for od in payload:
        if not isinstance(od, (list, tuple)) or len(od) != 2:
            raise ValueError(f"Invalid ods.{name} item: {od!r}")
        out.append([int(od[0]), int(od[1])])
    return out


def parse_ods_config(cfg: dict[str, Any]) -> tuple[list[list[int]], list[list[int]]]:
    """Parse the project-wide OD config.

    This project now uses only one shape:

    ods:
      train: [[1, 24], ...]
      eval: [[24, 1], ...]
    """

    ods_cfg = cfg.get("ods", {})
    if not isinstance(ods_cfg, dict):
        raise ValueError("Expected `ods` to be a dict with `train` and `eval` fields.")

    train_ods = _normalize_ods("train", ods_cfg.get("train", []))
    eval_ods = _normalize_ods("eval", ods_cfg.get("eval", []))
    return train_ods, eval_ods
