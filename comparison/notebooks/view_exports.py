from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Mapping

import pandas as pd


def reset_view_output_root(repo_root: Path) -> Path:
    output_root = repo_root / "comparison" / "outputs" / "view"
    if output_root.exists():
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    return output_root


def write_frame(frame: pd.DataFrame, target_stem: Path) -> None:
    target_stem.parent.mkdir(parents=True, exist_ok=True)
    csv_path = target_stem.with_suffix(".csv")
    json_path = target_stem.with_suffix(".json")
    frame.to_csv(csv_path, index=False)
    records = [] if frame.empty else frame.where(pd.notnull(frame), None).to_dict(orient="records")
    records = [_normalize_record(record) for record in records]
    json_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def write_payload(payload: Mapping[str, object], target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(json.dumps(dict(payload), ensure_ascii=False, indent=2), encoding="utf-8")


def sanitize_name(value: object) -> str:
    raw = str(value).strip()
    if not raw:
        return "empty"
    normalized = raw.replace("/", "_").replace("\\", "_").replace(" ", "_")
    normalized = re.sub(r"[^0-9A-Za-z_\-\u4e00-\u9fff\.]+", "_", normalized)
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    return normalized or "empty"


def _normalize_record(record: Mapping[str, object]) -> dict[str, object]:
    normalized: dict[str, object] = {}
    for key, value in record.items():
        if isinstance(value, pd.Timestamp):
            normalized[str(key)] = value.isoformat(timespec="seconds")
        else:
            normalized[str(key)] = value
    return normalized
