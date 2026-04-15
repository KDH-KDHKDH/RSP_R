from __future__ import annotations

import csv
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parent
ANAHEIM_ROOT = REPO_ROOT / "data" / "datasets" / "anaheim"


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_canonical_anaheim_meta_marks_dataset_ready() -> None:
    meta_payload = yaml.safe_load((ANAHEIM_ROOT / "meta.yaml").read_text(encoding="utf-8"))
    assert meta_payload["status"] == "canonical_ready"
    assert meta_payload["canonical_semantics"]["edge_count"] == 914
    assert meta_payload["canonical_semantics"]["node_count"] == 416
    assert meta_payload["canonical_semantics"]["zone_count"] == 38
    assert meta_payload["canonical_semantics"]["shared_train_50_count"] == 50
    assert meta_payload["canonical_semantics"]["shared_eval_50_count"] == 50


def test_canonical_anaheim_edges_keep_stochastic_fields() -> None:
    rows = _read_csv_rows(ANAHEIM_ROOT / "edges.csv")
    assert len(rows) == 914
    assert all(float(row["cost_std"]) > 0.0 for row in rows)
    assert all(float(row["cost_var"]) > 0.0 for row in rows)
    assert all(0.0 < float(row["traversal_probability"]) <= 1.0 for row in rows)
    assert any(float(row["traversal_probability"]) < 1.0 for row in rows)


def test_canonical_anaheim_demand_and_odlists_match_50_plus_50_contract() -> None:
    demand_rows = _read_csv_rows(ANAHEIM_ROOT / "demand.csv")
    od_payload = yaml.safe_load((ANAHEIM_ROOT / "odlists.yaml").read_text(encoding="utf-8"))

    assert len(demand_rows) == 1406
    assert od_payload["od_lists"]["shared_smoke"] == [[4, 2]]
    assert len(od_payload["od_lists"]["shared_train_50"]) == 50
    assert len(od_payload["od_lists"]["shared_eval_50"]) == 50
    assert len(od_payload["od_lists"]["all_positive"]) == 1406

    train_destinations = {pair[1] for pair in od_payload["od_lists"]["shared_train_50"]}
    eval_destinations = {pair[1] for pair in od_payload["od_lists"]["shared_eval_50"]}
    assert train_destinations.isdisjoint(eval_destinations)
    assert train_destinations == {30, 38}
    assert eval_destinations == {18, 29}
