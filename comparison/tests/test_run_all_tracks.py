from __future__ import annotations

import json
import sys
import shutil
import uuid
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from comparison.runner import write_index_and_review
from comparison.scripts import run_all_tracks


def _make_local_tmp_dir() -> Path:
    tmp_dir = REPO_ROOT / "comparison" / "tests" / ".tmp_compare" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_default_track_list_matches_index_tracks(monkeypatch) -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        default_paths = list(run_all_tracks.DEFAULT_TRACK_CONFIGS)
        expected_tracks = [Path(path).stem.replace("_track", "") for path in default_paths]

        def fake_run_track_config(track_config_path: str) -> dict[str, object]:
            track_name = Path(track_config_path).stem.replace("_track", "")
            output_root = tmp_path / track_name
            json_path = output_root / f"{track_name}.json"
            csv_path = output_root / f"{track_name}.csv"
            summary_json_path = output_root / f"{track_name}_summary.json"
            summary_csv_path = output_root / f"{track_name}_summary.csv"
            rows = [
                {
                    "schema_version": "comparison.v1",
                    "track": track_name,
                    "project": f"{track_name.upper()}_R",
                    "variant": "stub",
                    "run_name": f"{track_name}_stub",
                    "scenario": "stub",
                    "metric_name": "stub_metric",
                    "metric_value": 1.0,
                    "status": "completed",
                }
            ]
            return {
                "schema_version": "comparison.v1",
                "track": track_name,
                "benchmark_name": "siouxfalls_shared_v1",
                "benchmark": f"{track_name} benchmark",
                "environment": {
                    "python_version": "3.11.0",
                    "python_executable": "python",
                    "platform": "test",
                    "package_versions": {},
                },
                "rows": rows,
                "json_path": str(json_path),
                "csv_path": str(csv_path),
                "summary_json_path": str(summary_json_path),
                "summary_csv_path": str(summary_csv_path),
            }

        def fake_write_index_and_review(*, track_payloads, output_root="comparison/outputs"):
            return write_index_and_review(track_payloads=track_payloads, output_root=tmp_path)

        monkeypatch.setattr(run_all_tracks, "run_track_config", fake_run_track_config)
        monkeypatch.setattr(run_all_tracks, "write_index_and_review", fake_write_index_and_review)
        monkeypatch.setattr(sys, "argv", ["run_all_tracks.py"])

        assert run_all_tracks.main() == 0

        index_payload = json.loads((tmp_path / "comparison_index.json").read_text(encoding="utf-8"))
        actual_tracks = [str(row["track"]) for row in index_payload["tracks"]]
        assert actual_tracks == expected_tracks
        assert len(index_payload["tracks"]) == len(run_all_tracks.DEFAULT_TRACK_CONFIGS)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)
