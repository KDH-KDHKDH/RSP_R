from __future__ import annotations

import csv
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent
SIOUX_ROOT = REPO_ROOT / "data" / "datasets" / "siouxfalls"


def test_canonical_siouxfalls_edges_include_non_zero_variance() -> None:
    edges_path = SIOUX_ROOT / "edges.csv"
    with edges_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert rows, f"expected non-empty canonical edges file: {edges_path}"
    assert all(float(row["cost_std"]) > 0.0 for row in rows)
    assert all(float(row["cost_var"]) > 0.0 for row in rows)


def test_canonical_siouxfalls_dataset_stays_flat_without_temp_edge_variants() -> None:
    assert not (SIOUX_ROOT / "edges_variance_tmp.csv").exists()
    assert not (REPO_ROOT / "data" / "scripts" / "generate_siouxfalls_variance_tmp.py").exists()
