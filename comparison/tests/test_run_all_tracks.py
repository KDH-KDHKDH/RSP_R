from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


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

        def fake_run_track_config(track_config_path: str, *, resume: bool = False) -> dict[str, object]:
            track_name = Path(track_config_path).stem.replace("_track", "")
            return {
                "schema_version": "comparison.v2",
                "track": track_name,
                "benchmark_name": track_name,
                "benchmark_family": "test_family",
                "track_group": "benchmark",
                "paper_role": "read_only_aggregate",
                "maturity_level": "project_side_reports",
                "benchmark": "stub benchmark",
                "environment": {
                    "python_version": "3.11.0",
                    "python_executable": "python",
                    "platform": "test",
                    "package_versions": {},
                },
                "rows": [],
                "json_path": str(tmp_path / f"{track_name}.json"),
                "csv_path": str(tmp_path / f"{track_name}.csv"),
                "manifest_json_path": str(tmp_path / f"{track_name}_manifest.json"),
            }

        def fake_write_index_and_review(*, track_payloads, output_root="comparison/outputs"):
            index_path = tmp_path / "comparison_index.json"
            index_path.write_text(
                json.dumps(
                    {
                        "tracks": [
                            {"track": payload["track"], "row_count": len(payload["rows"])}
                            for payload in track_payloads
                        ]
                    }
                ),
                encoding="utf-8",
            )
            return {
                "index_path": str(index_path),
                "review_path": str(tmp_path / "comparison_review.md"),
                "total_table_json_path": str(tmp_path / "comparison_total_table.json"),
                "total_table_csv_path": str(tmp_path / "comparison_total_table.csv"),
                "total_review_path": str(tmp_path / "comparison_total_review.md"),
            }

        monkeypatch.setattr(run_all_tracks, "run_track_config", fake_run_track_config)
        monkeypatch.setattr(run_all_tracks, "write_index_and_review", fake_write_index_and_review)
        monkeypatch.setattr(sys, "argv", ["run_all_tracks.py"])

        assert run_all_tracks.main() == 0
        index_payload = json.loads((tmp_path / "comparison_index.json").read_text(encoding="utf-8"))
        actual_tracks = [str(row["track"]) for row in index_payload["tracks"]]
        assert actual_tracks == expected_tracks
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_resume_flag_is_ignored_but_forward_compatible(monkeypatch) -> None:
    calls: list[tuple[str, bool]] = []

    def fake_run_track_config(track_config_path: str, *, resume: bool = False) -> dict[str, object]:
        calls.append((track_config_path, resume))
        return {
            "schema_version": "comparison.v2",
            "track": Path(track_config_path).stem,
            "benchmark_name": "stub",
            "benchmark_family": "stub",
            "track_group": "benchmark",
            "paper_role": "read_only_aggregate",
            "maturity_level": "project_side_reports",
            "benchmark": "stub",
            "environment": {
                "python_version": "3.11.0",
                "python_executable": "python",
                "platform": "test",
                "package_versions": {},
            },
            "rows": [],
            "json_path": "stub.json",
            "csv_path": "stub.csv",
            "manifest_json_path": "stub_manifest.json",
        }

    def fake_write_index_and_review(*, track_payloads, output_root="comparison/outputs"):
        Path("index.json").write_text(
            json.dumps({"tracks": [{"track": payload["track"]} for payload in track_payloads]}),
            encoding="utf-8",
        )
        return {
            "index_path": "index.json",
            "review_path": "review.md",
            "total_table_json_path": "total.json",
            "total_table_csv_path": "total.csv",
            "total_review_path": "total_review.md",
        }

    monkeypatch.setattr(run_all_tracks, "run_track_config", fake_run_track_config)
    monkeypatch.setattr(run_all_tracks, "write_index_and_review", fake_write_index_and_review)

    assert run_all_tracks.main(["--resume"]) == 0
    assert calls == [(run_all_tracks.DEFAULT_TRACK_CONFIGS[0], True)]
