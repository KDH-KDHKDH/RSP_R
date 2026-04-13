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
        assert map_id == 1
        assert map_dir.endswith("/FMA/Networks/")
        assert nu == 0.3

    def update_OD(self, od_pair):
        self.updated_od = list(od_pair)


class FakeBaselineSolver:
    def __init__(self, map_obj, budget, K):
        assert budget == 13.5
        assert K == 180
        self._destination = map_obj.updated_od[1]

    def policy_iteration(self):
        node_path0 = [0, 2, 3, self._destination - 1]
        return 0.61 + self._destination / 1000.0, 0.47, 0.12, node_path0, [1, 2, 3]


class FakeBaselineModule:
    FMA_MAP = FakeBaselineMap
    FMA = FakeBaselineSolver


def fake_run_rfma_reproduction(project_root, map_name, origin, destination, budget, kappa, K, network_csv_path, variance, rng=None):
    assert Path(project_root) == PROJECT_ROOT
    assert map_name == "SiouxFalls"
    assert budget == 13.5
    assert kappa == 0.3
    assert K == 180
    assert Path(network_csv_path) == (PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "edges.csv")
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
        "profile": {
            "policy_evaluation_time_s": 0.05,
            "candidate_search_time_s": 0.01,
            "candidate_count": 4,
            "improved_count": 1,
            "non_evaluation_time_s": 0.02,
        },
    }


def test_run_batch_writes_result_and_csv(monkeypatch) -> None:
    monkeypatch.setattr("fma_r.app.runner.run_rfma_reproduction", fake_run_rfma_reproduction)
    result = run_batch(
        "FMA_R/configs/runs/sioux_shared_benchmark_batch.yaml",
        baseline_module=FakeBaselineModule(),
    )
    result_path = Path(result["result_path"])
    csv_path = Path(result["csv_path"])
    log_path = Path(result["log_path"])

    assert result["schema_version"] == "fma_r.v1"
    assert result["mode"] == "batch"
    assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert result["record_count"] == 20
    assert result["summary"]["metric_name"] == "sota_lower_bound"
    assert result["summary"]["mean_metric_value"] == pytest.approx(0.60)
    assert result["timing"]["setup_time_s"] is None
    assert result["timing"]["train_time_s"] is None
    assert result["timing"]["decision_time_s"] >= 0.0
    assert result["timing"]["online_time_s"] is None
    assert result["timing"]["policy_evaluation_time_s"] == pytest.approx(1.0)
    assert result["timing"]["candidate_search_time_s"] == pytest.approx(0.2)
    assert result["timing"]["offline_time_s"] == pytest.approx(result["timing"]["total_time_s"])
    assert Path(result["benchmark_report_path"]).is_file()
    assert result_path.is_file()
    assert csv_path.is_file()
    assert log_path.is_file()

    saved = json.loads(result_path.read_text(encoding="utf-8"))
    assert saved["records"][0]["origin"] == 14
    assert saved["records"][0]["destination"] == 22
    assert saved["records"][0]["metric_value"] == pytest.approx(0.60)
    assert saved["records"][1]["origin"] == 3
    assert saved["records"][2]["origin"] == 19
    assert saved["records"][3]["origin"] == 7
    assert saved["records"][4]["destination"] == 22
    assert saved["records"][0]["train_time_s"] is None
    assert saved["records"][0]["online_time_s"] is None
    assert saved["records"][0]["policy_evaluation_time_s"] == pytest.approx(0.05)
    assert saved["records"][0]["candidate_search_time_s"] == pytest.approx(0.01)

    benchmark_report = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert benchmark_report["project"] == "FMA_R"
    assert benchmark_report["report_kind"] == "batch"
    assert benchmark_report["is_aggregate"] is True
    assert benchmark_report["metric_name"] == "sota_lower_bound"
    assert benchmark_report["benchmark_rows"][0]["metric_name"] == "sota_lower_bound"
    assert benchmark_report["benchmark_rows"][0]["task_family"] == "Bound/Approximation"
    assert benchmark_report["benchmark_rows"][0]["empirical_sota_at_T"] == pytest.approx(0.82)
    assert benchmark_report["benchmark_rows"][0]["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert benchmark_report["benchmark_rows"][0]["setup_time_s"] is None
    assert benchmark_report["benchmark_rows"][0]["train_time_s"] is None
    assert benchmark_report["benchmark_rows"][0]["online_time_s"] is None
    assert benchmark_report["benchmark_rows"][0]["offline_time_s"] == pytest.approx(
        benchmark_report["benchmark_rows"][0]["total_time_s"]
    )

    csv_text = csv_path.read_text(encoding="utf-8")
    assert "metric_name" in csv_text
    assert "sota_lower_bound" in csv_text
