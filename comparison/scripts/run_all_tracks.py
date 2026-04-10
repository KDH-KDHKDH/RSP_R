from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from comparison.runner import run_track_config, write_index_and_review


DEFAULT_TRACK_CONFIGS = [
    "comparison/configs/siouxfalls_shared_v1.yaml",
]

FULL_SEVEN_TRACK_CONFIGS = [
    "comparison/configs/siouxfalls_shared_v1.yaml",
]

SMOKE_SEVEN_TRACK_CONFIGS = [
    "comparison/configs/siouxfalls_shared_v1.yaml",
]

PRESET_TRACK_CONFIGS = {
    "default": DEFAULT_TRACK_CONFIGS,
    "full-seven": FULL_SEVEN_TRACK_CONFIGS,
    "smoke-seven": SMOKE_SEVEN_TRACK_CONFIGS,
}


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run repository comparison tracks and regenerate the total review.")
    parser.add_argument(
        "track_configs",
        nargs="*",
        help="Explicit comparison track config paths. If omitted, the selected preset is used.",
    )
    parser.add_argument(
        "--preset",
        choices=sorted(PRESET_TRACK_CONFIGS.keys()),
        default="default",
        help="Built-in track list preset to use when no explicit track config paths are provided.",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse completed per-row comparison outputs when the generated result file already exists.",
    )
    return parser


def _validate_index_tracks(*, index_path: str | Path, expected_tracks: list[str]) -> None:
    resolved_path = Path(index_path)
    with resolved_path.open("r", encoding="utf-8") as handle:
        index_payload = json.load(handle)
    tracks = index_payload.get("tracks")
    if not isinstance(tracks, list):
        raise ValueError("comparison index missing tracks list")
    actual_tracks = [str(item.get("track", "")) for item in tracks if isinstance(item, dict)]
    if actual_tracks != expected_tracks:
        raise ValueError(
            "comparison index track list does not match requested track payloads: "
            f"expected={expected_tracks}, actual={actual_tracks}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv or sys.argv[1:])
    track_config_paths = list(args.track_configs or PRESET_TRACK_CONFIGS[args.preset])
    track_payloads = [run_track_config(track_config_path, resume=bool(args.resume)) for track_config_path in track_config_paths]
    artifact_paths = write_index_and_review(track_payloads=track_payloads)
    _validate_index_tracks(
        index_path=artifact_paths["index_path"],
        expected_tracks=[str(payload["track"]) for payload in track_payloads],
    )
    for payload in track_payloads:
        print(payload["json_path"])
        print(payload["csv_path"])
        print(payload["manifest_json_path"])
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
