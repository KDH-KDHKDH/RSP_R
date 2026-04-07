import json
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from fma_r.app.runner import run_matrix


def test_run_matrix_writes_summary(monkeypatch) -> None:
    def fake_run_batch(config):
        return {
            "run_name": "simple_batch_smoke",
            "scenario": "simple_smoke",
            "map_name": "Simple",
            "kappa": 0.3,
            "tf": 1.05,
            "K": 20,
            "record_count": 1,
            "result_path": "FMA_R/artifacts/tuning/simple_batch_smoke.json",
            "dataset_mode": "fma_network_csv",
            "variance_mode": "randomized_from_kappa",
            "evaluation_contract": "baseline_reference_plus_reproduction_recompute",
            "time_contract": "offline_is_reproduction_total_includes_reference",
            "summary": {
                "metric_name": "prob_true",
                "mean_metric_value": 0.66,
                "std_metric_value": 0.0,
                "mean_reproduction_time_s": 0.08,
                "mean_total_time_s": 0.2,
            },
        }

    monkeypatch.setattr("fma_r.app.runner.run_batch", fake_run_batch)
    result = run_matrix("FMA_R/configs/runs/template_matrix_smoke.yaml")
    result_path = Path(result["result_path"])
    log_path = Path(result["log_path"])

    assert result["schema_version"] == "fma_r.v1"
    assert result["mode"] == "matrix"
    assert len(result["rows"]) == 1
    assert result["rows"][0]["metric_name"] == "prob_true"
    assert result_path.is_file()
    assert log_path.is_file()

    saved = json.loads(result_path.read_text(encoding="utf-8"))
    assert saved["rows"][0]["run_name"] == "simple_batch_smoke"
