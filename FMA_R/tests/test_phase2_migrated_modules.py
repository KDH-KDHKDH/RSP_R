from pathlib import Path
import sys

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from fma_r.algo.fma import run_baseline_fma, run_rfma_reproduction
from fma_r.eval.io import load_network_table, load_variance_vector
from fma_r.eval.metrics import calculate_gaussian_on_time_probability, calculate_sota_probability
from fma_r.eval.network import aggregate_moments, calculate_link_moments
from fma_r.paper_inventory import PAPER_INVENTORY


class FakeBaselineMap:
    def __init__(self):
        self.cov = np.diag([1.0, 2.0, 3.0])
        self.dij_cost = 10.0
        self.updated_od = None

    def generate_real_map(self, map_id, map_dir, nu):
        assert map_id == 0
        assert map_dir.endswith("/FMA/Networks/")
        assert nu == 0.3

    def update_OD(self, od_pair):
        self.updated_od = list(od_pair)


class FakeBaselineSolver:
    def __init__(self, map_obj, budget, K):
        assert map_obj.updated_od == [1, 6]
        assert budget == 10.5
        assert K == 20

    def policy_iteration(self):
        return 0.61, 0.47, 0.12, [0, 2, 3, 5], [1, 2, 3]


class FakeBaselineModule:
    FMA_MAP = FakeBaselineMap
    FMA = FakeBaselineSolver


def test_load_network_assets() -> None:
    df = load_network_table(PROJECT_ROOT / "Networks" / "Simple" / "Simple_network.csv")
    assert list(df.columns) == ["From", "To", "Cost"]
    assert df.shape[0] == 9

    canonical_df = load_network_table(PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "edges.csv")
    assert list(canonical_df.columns) == ["From", "To", "Cost"]
    assert canonical_df.shape[0] == 76

    variance = load_variance_vector(PROJECT_ROOT / "Networks" / "SiouxFalls" / "variance.npy")
    assert variance.ndim == 1
    assert variance.shape[0] > 0


def test_moment_helpers() -> None:
    df = calculate_link_moments(
        csv_path=PROJECT_ROOT / "Networks" / "Simple" / "Simple_network.csv",
        kappa=0.3,
        variance=np.ones(9),
    )
    assert "M4" in df.columns
    assert df.loc[0, "variance"] == 1.0

    merged = aggregate_moments((1.0, 2.0, 3.0, 4.0), (10.0, 20.0, 30.0, 40.0))
    assert merged == pytest.approx((11.0, 42.0, 153.0, 524.0))


def test_metric_helpers() -> None:
    path_moments = (10.0, 104.0, 0.0, 15000.0)
    prob_true = calculate_gaussian_on_time_probability(path_moments, 10.5)
    delay_bound = calculate_sota_probability(path_moments, 10.5)
    assert 0.0 <= prob_true <= 1.0
    assert 0.0 <= delay_bound <= 1.0


def test_run_baseline_fma_uses_source_module() -> None:
    result = run_baseline_fma(
        project_root=PROJECT_ROOT,
        map_name="Simple",
        origin=1,
        destination=6,
        kappa=0.3,
        tf=1.05,
        K=20,
        baseline_module=FakeBaselineModule(),
    )
    assert result["T"] == 10.5
    assert result["prob_true"] == 0.61
    assert result["node_path"] == [1, 3, 4, 6]
    assert np.array_equal(result["variance"], np.array([1.0, 2.0, 3.0]))


def test_run_rfma_reproduction_uses_networkx_compat_fallback() -> None:
    result = run_rfma_reproduction(
        project_root=PROJECT_ROOT,
        map_name="Simple",
        origin=1,
        destination=6,
        budget=10.5,
        kappa=0.3,
        K=20,
        variance=np.ones(9),
    )
    assert "metrics" in result
    assert "node_path" in result


def test_paper_inventory_tracks_migrated_modules() -> None:
    assert "src/fma_r/eval/network.py" in PAPER_INVENTORY["migrated_modules"]
    assert "src/fma_r/algo/policy.py" in PAPER_INVENTORY["migrated_modules"]
