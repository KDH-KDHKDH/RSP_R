from __future__ import annotations

import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from comparison.runner import run_track_config, write_index_and_review


DEFAULT_TRACK_CONFIGS = [
    "comparison/configs/routing_track.yaml",
    "comparison/configs/learning_track.yaml",
    "comparison/configs/fma_track.yaml",
    "comparison/configs/gp4_track.yaml",
    "comparison/configs/ge_ddrl_track.yaml",
]


def main(argv: list[str] | None = None) -> int:
    args = list(argv or sys.argv[1:] or DEFAULT_TRACK_CONFIGS)
    track_payloads = [run_track_config(track_config_path) for track_config_path in args]
    artifact_paths = write_index_and_review(track_payloads=track_payloads)
    for payload in track_payloads:
        print(payload["json_path"])
        print(payload["csv_path"])
        if payload.get("summary_json_path"):
            print(payload["summary_json_path"])
        if payload.get("summary_csv_path"):
            print(payload["summary_csv_path"])
    print(artifact_paths["index_path"])
    print(artifact_paths["review_path"])
    print(artifact_paths["total_table_json_path"])
    print(artifact_paths["total_table_csv_path"])
    print(artifact_paths["total_review_path"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
