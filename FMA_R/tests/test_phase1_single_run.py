import json
from pathlib import Path
import shutil
import sys

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from fma_r.algo.fma import run_public_surrogate_baseline
from fma_r.app.config import load_run_config
from fma_r.app.runner import run_single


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
        assert map_obj.updated_od == [8, 16]
        assert budget == 13.5
        assert K == 180

    def policy_iteration(self):
        return 0.61, 0.47, 0.12, [7, 8, 9, 15], [1, 2, 3]


class FakeBaselineModule:
    FMA_MAP = FakeBaselineMap
    FMA = FakeBaselineSolver


class FixedChoiceRng:
    def rand(self, size):
        return np.linspace(0.2, 0.8, size)

    def choice(self, upper):
        return 0


def fake_run_rfma_reproduction(project_root, map_name, origin, destination, budget, kappa, K, network_csv_path, variance, rng=None):
    assert Path(project_root) == PROJECT_ROOT
    assert map_name == "SiouxFalls"
    assert origin == 8
    assert destination == 16
    assert budget == 13.5
    assert kappa == 0.3
    assert K == 180
    assert Path(network_csv_path) == (PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "edges.csv")
    assert np.array_equal(variance, np.array([1.0, 2.0, 3.0]))
    assert rng is not None
    return {
        "policy": {8: 9},
        "metrics": {
            "on_time_true": 0.63,
            "delay_bound": 0.44,
            "on_time_lower": 0.56,
        },
        "time_s": 0.08,
        "node_path": [8, 9, 10, 16],
        "profile": {
            "policy_evaluation_time_s": 0.05,
            "candidate_search_time_s": 0.01,
            "candidate_count": 4,
            "improved_count": 1,
            "non_evaluation_time_s": 0.02,
        },
    }


def test_load_run_config_merges_layers() -> None:
    config = load_run_config("FMA_R/configs/legacy/runs/sioux_shared_smoke.yaml")
    assert config["run_name"] == "sioux_shared_smoke"
    assert config["scenario_name"] == "sioux_shared_smoke"
    assert config["map_name"] == "SiouxFalls"
    assert config["origin"] == 2
    assert config["destination"] == 13
    assert config["kappa"] == 0.3
    assert config["tf"] == 1.35
    assert config["K"] == 180
    assert config["seed"] == 808
    assert config["train_ods_ref"] == "shared_smoke"
    assert config["eval_ods_ref"] == "shared_smoke"
    assert config["network_csv_path"] == "data/datasets/siouxfalls/edges.csv"
    assert config["output"]["result_path"].endswith(
        "FMA_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_smoke/result.json"
    )


def test_load_run_config_reads_chengdu_single_slot_contract() -> None:
    config = load_run_config("FMA_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml")
    assert config["run_name"] == "chengdu_weekday_peak_single_slot_official"
    assert config["scenario_name"] == "chengdu_weekday_peak_single_slot_official"
    assert config["map_name"] == "Chengdu"
    assert config["origin"] == 1
    assert config["destination"] == 81
    assert config["od_path"].endswith("data/datasets/chengdu/weekday_peak/odlists.yaml")
    assert config["network_csv_path"] == "data/datasets/chengdu/weekday_peak/edges.csv"


def test_load_run_config_reads_anaheim_single_smoke_contract() -> None:
    config = load_run_config("FMA_R/configs/legacy/runs/anaheim_shared_smoke.yaml")
    assert config["run_name"] == "anaheim_shared_smoke"
    assert config["scenario_name"] == "anaheim_shared_smoke"
    assert config["map_name"] == "Anaheim"
    assert config["origin"] == 4
    assert config["destination"] == 2
    assert config["od_path"].endswith("data/datasets/anaheim/odlists.yaml")
    assert config["network_csv_path"] == "data/datasets/anaheim/edges.csv"


def test_load_run_config_reads_anaheim_50x50_batch_contract() -> None:
    config = load_run_config("FMA_R/configs/runs/anaheim_shared_50x50_batch.yaml")
    assert config["run_name"] == "anaheim_shared_50x50_batch"
    assert config["scenario_name"] == "anaheim_shared_50x50_v1"
    assert config["map_name"] == "Anaheim"
    assert config["train_ods_ref"] == "shared_train_50"
    assert config["eval_ods_ref"] == "shared_eval_50"
    assert config["od_path"].endswith("data/datasets/anaheim/odlists.yaml")
    assert config["network_csv_path"] == "data/datasets/anaheim/edges.csv"
    assert len(config["od_pairs"]) == 50


def test_public_surrogate_baseline_runs_on_canonical_csv() -> None:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_fma" / "surrogate_baseline_case"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=False)
    csv_path = tmp_dir / "chengdu_like.csv"
    csv_path.write_text(
        "from,to,cost_mean\n1,2,2.0\n2,3,3.0\n1,3,6.0\n",
        encoding="utf-8",
    )
    try:
        result = run_public_surrogate_baseline(
            project_root=PROJECT_ROOT,
            map_name="Chengdu",
            origin=1,
            destination=3,
            kappa=0.3,
            tf=1.05,
            network_csv_path=csv_path,
            rng=FixedChoiceRng(),
        )

        assert result["T"] > 0.0
        assert result["prob_true"] >= 0.0
        assert result["g_delay_bound"] >= 0.0
        assert result["node_path"] == [1, 2, 3]
        assert result["variance"].shape == (3,)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

def test_run_single_writes_result_and_log(monkeypatch) -> None:
    monkeypatch.setattr("fma_r.app.runner.run_rfma_reproduction", fake_run_rfma_reproduction)
    result = run_single(
        "FMA_R/configs/legacy/runs/sioux_shared_smoke.yaml",
        baseline_module=FakeBaselineModule(),
        rng=FixedChoiceRng(),
    )
    result_path = Path(result["result_path"])
    log_path = Path(result["log_path"])

    assert result["schema_version"] == "fma_r.v1"
    assert result["algorithm"] == "FMA_COMPARE"
    assert result["metric_name"] == "sota_lower_bound"
    assert result["metric_value"] == pytest.approx(0.56)
    assert result["primary_metric_name"] == "sota_lower_bound"
    assert result["empirical_sota_at_T"] == pytest.approx(0.63)
    assert result["sota_bound_gap"] == pytest.approx(0.07)
    assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert result["evaluation_contract"] == "baseline_reference_plus_reproduction_recompute"
    assert result["time_contract"] == "offline_is_reproduction_total_includes_reference"
    assert result["timing"]["setup_time_s"] is None
    assert result["timing"]["train_time_s"] is None
    assert result["timing"]["decision_time_s"] >= 0.0
    assert result["timing"]["online_time_s"] is None
    assert result["timing"]["offline_time_s"] == pytest.approx(result["timing"]["total_time_s"])
    assert result["baseline"]["prob_true"] == 0.61
    assert result["reproduction"]["metrics"]["prob_true"] == 0.63
    assert result["diff"]["prob_true_diff"] == pytest.approx(0.02)
    assert result["benchmark_name"] == "siouxfalls_shared_v1"
    assert Path(result["benchmark_report_path"]).is_file()
    assert result["timing"]["reference_time_s"] >= 0.0
    assert result["timing"]["reproduction_time_s"] >= 0.0
    assert result["timing"]["policy_evaluation_time_s"] == pytest.approx(0.05)
    assert result["timing"]["candidate_search_time_s"] == pytest.approx(0.01)
    assert result_path.is_file()
    assert log_path.is_file()

    benchmark_report = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert benchmark_report["project"] == "FMA_R"
    assert benchmark_report["report_kind"] == "single"
    assert benchmark_report["is_aggregate"] is False
    assert benchmark_report["metric_name"] == "sota_lower_bound"
    assert benchmark_report["benchmark_rows"][0]["metric_name"] == "sota_lower_bound"
    assert benchmark_report["benchmark_rows"][0]["primary_metric_name"] == "sota_lower_bound"
    assert benchmark_report["benchmark_rows"][0]["task_family"] == "Bound/Approximation"
    assert benchmark_report["benchmark_rows"][0]["metric_value"] == pytest.approx(0.56)
    assert benchmark_report["benchmark_rows"][0]["empirical_sota_at_T"] == pytest.approx(0.63)
    assert benchmark_report["benchmark_rows"][0]["setup_time_s"] is None
    assert benchmark_report["benchmark_rows"][0]["train_time_s"] is None
    assert benchmark_report["benchmark_rows"][0]["decision_time_s"] >= 0.0
    assert benchmark_report["benchmark_rows"][0]["online_time_s"] is None
    assert benchmark_report["benchmark_rows"][0]["offline_time_s"] == pytest.approx(
        benchmark_report["benchmark_rows"][0]["total_time_s"]
    )
    assert benchmark_report["benchmark_rows"][0]["total_time_s"] >= benchmark_report["benchmark_rows"][0]["decision_time_s"]
    assert benchmark_report["benchmark_rows"][0]["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert benchmark_report["benchmark_rows"][0]["evaluation_contract"] == "baseline_reference_plus_reproduction_recompute"
    assert benchmark_report["benchmark_rows"][0]["time_contract"] == "offline_is_reproduction_total_includes_reference"
    assert benchmark_report["benchmark_rows"][0]["paper_supports_unseen_destination"] is False
    assert benchmark_report["benchmark_rows"][0]["reproduction_supports_unseen_destination"] is False

    saved = json.loads(result_path.read_text(encoding="utf-8"))
    assert saved["run_name"] == "sioux_shared_smoke"
    assert saved["train_ods_ref"] == "shared_smoke"
    assert saved["baseline"]["node_path"] == [8, 9, 10, 16]
    assert saved["reproduction"]["metrics"]["g_delay_bound"] == 0.44
    assert saved["reproduction"]["profile"]["policy_evaluation_time_s"] == pytest.approx(0.05)

    log_text = log_path.read_text(encoding="utf-8")
    assert "run_start" in log_text
    assert "baseline_start" in log_text
    assert "baseline_done" in log_text
    assert "reproduction_start" in log_text
    assert "reproduction_done" in log_text
    assert "result_written" in log_text
    assert "run_done" in log_text
