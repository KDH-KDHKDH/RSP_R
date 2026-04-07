import json
from pathlib import Path
import sys

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from fma_r.app.config import load_run_config
from fma_r.app.runner import run_single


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


class FixedChoiceRng:
    def rand(self, size):
        return np.linspace(0.2, 0.8, size)

    def choice(self, upper):
        return 0


def fake_run_rfma_reproduction(project_root, map_name, origin, destination, budget, kappa, K, variance, rng=None):
    assert Path(project_root) == PROJECT_ROOT
    assert map_name == "Simple"
    assert origin == 1
    assert destination == 6
    assert budget == 10.5
    assert kappa == 0.3
    assert K == 20
    assert np.array_equal(variance, np.array([1.0, 2.0, 3.0]))
    assert rng is not None
    return {
        "policy": {1: 3},
        "metrics": {
            "on_time_true": 0.63,
            "delay_bound": 0.44,
            "on_time_lower": 0.56,
        },
        "time_s": 0.08,
        "node_path": [1, 3, 4, 6],
    }


def test_load_run_config_merges_layers() -> None:
    config = load_run_config("FMA_R/configs/runs/simple_smoke.yaml")
    assert config["run_name"] == "simple_smoke"
    assert config["scenario_name"] == "simple_smoke"
    assert config["map_name"] == "Simple"
    assert config["origin"] == 1
    assert config["destination"] == 6
    assert config["kappa"] == 0.3
    assert config["tf"] == 1.05
    assert config["K"] == 20
    assert config["seed"] == 808
    assert config["output"]["result_path"].endswith("FMA_R/artifacts/official/simple_smoke.json")


def test_run_single_writes_result_and_log(monkeypatch) -> None:
    monkeypatch.setattr("fma_r.app.runner.run_rfma_reproduction", fake_run_rfma_reproduction)
    result = run_single(
        "FMA_R/configs/runs/simple_smoke.yaml",
        baseline_module=FakeBaselineModule(),
        rng=FixedChoiceRng(),
    )
    result_path = Path(result["result_path"])
    log_path = Path(result["log_path"])

    assert result["schema_version"] == "fma_r.v1"
    assert result["algorithm"] == "FMA_COMPARE"
    assert result["metric_name"] == "prob_true"
    assert result["metric_value"] == pytest.approx(0.63)
    assert result["dataset_mode"] == "fma_network_csv"
    assert result["evaluation_contract"] == "baseline_reference_plus_reproduction_recompute"
    assert result["time_contract"] == "offline_is_reproduction_total_includes_reference"
    assert result["baseline"]["prob_true"] == 0.61
    assert result["reproduction"]["metrics"]["prob_true"] == 0.63
    assert result["diff"]["prob_true_diff"] == pytest.approx(0.02)
    assert result["timing"]["reference_time_s"] >= 0.0
    assert result["timing"]["reproduction_time_s"] >= 0.0
    assert result_path.is_file()
    assert log_path.is_file()

    saved = json.loads(result_path.read_text(encoding="utf-8"))
    assert saved["run_name"] == "simple_smoke"
    assert saved["baseline"]["node_path"] == [1, 3, 4, 6]
    assert saved["reproduction"]["metrics"]["g_delay_bound"] == 0.44

    log_text = log_path.read_text(encoding="utf-8")
    assert "run_start" in log_text
    assert "baseline_start" in log_text
    assert "baseline_done" in log_text
    assert "reproduction_start" in log_text
    assert "reproduction_done" in log_text
    assert "result_written" in log_text
    assert "run_done" in log_text
