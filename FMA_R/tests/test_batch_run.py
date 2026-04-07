import json
from pathlib import Path
import sys

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from fma_r.app.runner import run_batch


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
        assert budget == 10.5
        assert K == 20
        self._destination = map_obj.updated_od[1]

    def policy_iteration(self):
        node_path0 = [0, 2, 3, self._destination - 1]
        return 0.61 + self._destination / 1000.0, 0.47, 0.12, node_path0, [1, 2, 3]


class FakeBaselineModule:
    FMA_MAP = FakeBaselineMap
    FMA = FakeBaselineSolver


def fake_run_rfma_reproduction(project_root, map_name, origin, destination, budget, kappa, K, variance, rng=None):
    assert Path(project_root) == PROJECT_ROOT
    assert map_name == "Simple"
    assert budget == 10.5
    assert kappa == 0.3
    assert K == 20
    assert np.array_equal(variance, np.array([1.0, 2.0, 3.0]))
    return {
        "policy": {origin: destination},
        "metrics": {
            "on_time_true": 0.60 + destination / 100.0,
            "delay_bound": 0.40,
            "on_time_lower": 0.60,
        },
        "time_s": 0.08,
        "node_path": [origin, destination],
    }


def test_run_batch_writes_result_and_csv(monkeypatch) -> None:
    monkeypatch.setattr("fma_r.app.runner.run_rfma_reproduction", fake_run_rfma_reproduction)
    result = run_batch(
        "FMA_R/configs/runs/simple_batch_smoke.yaml",
        baseline_module=FakeBaselineModule(),
    )
    result_path = Path(result["result_path"])
    csv_path = Path(result["csv_path"])
    log_path = Path(result["log_path"])

    assert result["schema_version"] == "fma_r.v1"
    assert result["mode"] == "batch"
    assert result["dataset_mode"] == "fma_network_csv"
    assert result["record_count"] == 1
    assert result["summary"]["metric_name"] == "prob_true"
    assert result["summary"]["mean_metric_value"] == pytest.approx(0.66)
    assert result_path.is_file()
    assert csv_path.is_file()
    assert log_path.is_file()

    saved = json.loads(result_path.read_text(encoding="utf-8"))
    assert saved["records"][0]["origin"] == 1
    assert saved["records"][0]["destination"] == 6
    assert saved["records"][0]["metric_value"] == pytest.approx(0.66)

    csv_text = csv_path.read_text(encoding="utf-8")
    assert "metric_name" in csv_text
    assert "prob_true" in csv_text
