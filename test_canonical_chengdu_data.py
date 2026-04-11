from __future__ import annotations

import csv
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parent
CHENGDU_ROOT = REPO_ROOT / "data" / "datasets" / "chengdu"
SCENARIO_FILES = [
    "edges_weekday_offpeak.csv",
    "edges_weekday_peak.csv",
    "edges_weekend_offpeak.csv",
    "edges_weekend_peak.csv",
]


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_canonical_chengdu_meta_marks_dataset_ready() -> None:
    meta_payload = yaml.safe_load((CHENGDU_ROOT / "meta.yaml").read_text(encoding="utf-8"))
    assert meta_payload["status"] == "canonical_ready"
    assert meta_payload["canonical_semantics"]["edge_count"] == 5943
    assert meta_payload["canonical_semantics"]["node_count"] == 1902


def test_canonical_chengdu_scenario_edges_keep_precomputed_variance() -> None:
    for file_name in SCENARIO_FILES:
        rows = _read_csv_rows(CHENGDU_ROOT / file_name)
        assert len(rows) == 5943
        assert all(float(row["cost_std"]) > 0.0 for row in rows)
        assert all(float(row["cost_var"]) > 0.0 for row in rows)


def test_canonical_chengdu_topology_matches_all_scenario_tables() -> None:
    topology_rows = _read_csv_rows(CHENGDU_ROOT / "edges_topology.csv")
    expected_topology = [(row["from"], row["to"], row["length"]) for row in topology_rows]
    assert len(expected_topology) == 5943

    for file_name in SCENARIO_FILES:
        scenario_rows = _read_csv_rows(CHENGDU_ROOT / file_name)
        actual_topology = [(row["from"], row["to"], row["length"]) for row in scenario_rows]
        assert actual_topology == expected_topology


def test_canonical_chengdu_odlists_keep_shared_eval_and_smoke() -> None:
    od_payload = yaml.safe_load((CHENGDU_ROOT / "odlists.yaml").read_text(encoding="utf-8"))
    assert od_payload["od_lists"]["shared_smoke"] == [[1, 81]]
    assert len(od_payload["od_lists"]["shared_eval"]) == 30
