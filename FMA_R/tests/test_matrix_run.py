import json
from pathlib import Path
import sys
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from fma_r.app.runner import run_matrix


def test_run_matrix_writes_summary(monkeypatch) -> None:
    benchmark_report_path = Path(
        "FMA_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_batch/benchmark_report.json"
    )
    benchmark_report_path.parent.mkdir(parents=True, exist_ok=True)
    benchmark_report_path.write_text(
        json.dumps(
            {
                "schema_version": "project_benchmark.v1",
                "report_kind": "batch",
                "is_aggregate": True,
                "project": "FMA_R",
                "benchmark_name": "siouxfalls_shared_v1",
                "benchmark_family": "siouxfalls_shared",
                "metric_name": "sota_lower_bound",
                "run_name": "sioux_shared_benchmark_batch",
                "scenario": "sioux_shared_benchmark",
                "result_path": "FMA_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_batch/result.json",
                "log_path": "FMA_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_batch/logs/run.log",
                "benchmark_rows": [
                    {
                        "schema_version": "benchmark_row.v1",
                        "track": "siouxfalls_shared_v1",
                        "benchmark_name": "siouxfalls_shared_v1",
                        "benchmark_family": "siouxfalls_shared",
                        "environment_name": "uv-py312",
                        "track_group": "benchmark",
                        "paper_role": "project_report",
                        "maturity_level": "project_side",
                        "algorithm": "FMA_COMPARE",
                        "project": "FMA_R",
                        "variant": "RFMA",
                        "run_name": "sioux_shared_benchmark_batch",
                        "scenario": "sioux_shared_benchmark",
                        "origin": 1,
                        "destination": 24,
                        "seed": 808,
                        "requested_device": "cpu",
                        "resolved_device": "cpu",
                        "setup_time_s": None,
                        "offline_time_s": 0.2,
                        "online_time_s": None,
                        "train_time_s": None,
                        "decision_time_s": 0.08,
                        "total_time_s": 0.2,
                        "status": "completed",
                        "metric_name": "sota_lower_bound",
                        "metric_value": 0.835,
                        "task_family": "Bound/Approximation",
                        "primary_metric_name": "sota_lower_bound",
                        "primary_metric_value": 0.835,
                        "empirical_sota_at_T": 0.91,
                        "project_specific_metric_name": "sota_bound_gap",
                        "project_specific_metric_value": 0.075,
                        "episodes_to_within_1pct": None,
                        "best_metric": None,
                        "episodes_ran": None,
                        "budget_alpha": 1.05,
                        "config_path": "FMA_R/configs/runs/sioux_shared_benchmark_batch.yaml",
                        "dataset_mode": "root_siouxfalls_canonical_edges",
                        "evaluation_contract": "baseline_reference_plus_reproduction_recompute",
                        "time_contract": "offline_is_reproduction_total_includes_reference",
                    }
                ],
                "native_metrics": {},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    def fake_run_batch(config):
        return {
            "run_name": "sioux_shared_benchmark_batch",
            "scenario": "sioux_shared_benchmark",
            "map_name": "SiouxFalls",
            "kappa": 0.3,
            "tf": 1.05,
            "K": 20,
            "record_count": 2,
            "result_path": "FMA_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_batch/result.json",
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "variance_mode": "variance_npy",
            "evaluation_contract": "baseline_reference_plus_reproduction_recompute",
            "time_contract": "offline_is_reproduction_total_includes_reference",
            "summary": {
                "metric_name": "sota_lower_bound",
                "mean_metric_value": 0.835,
                "std_metric_value": 0.0,
                "mean_reproduction_time_s": 0.08,
                "mean_total_time_s": 0.2,
            },
        }

    monkeypatch.setattr("fma_r.app.runner.run_batch", fake_run_batch)
    result = run_matrix("FMA_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml")
    result_path = Path(result["result_path"])
    log_path = Path(result["log_path"])

    assert result["schema_version"] == "fma_r.v1"
    assert result["mode"] == "matrix"
    assert len(result["rows"]) == 1
    assert result["rows"][0]["metric_name"] == "sota_lower_bound"
    assert result["benchmark_name"] == "siouxfalls_shared_v1"
    assert result["benchmark_report_path"].endswith("benchmark_report.json")
    assert result_path.is_file()
    assert log_path.is_file()

    saved = json.loads(result_path.read_text(encoding="utf-8"))
    assert saved["rows"][0]["run_name"] == "sioux_shared_benchmark_batch"
    matrix_report = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert matrix_report["report_kind"] == "matrix"
    assert matrix_report["is_aggregate"] is True
    assert matrix_report["metric_name"] == "sota_lower_bound"
    assert matrix_report["benchmark_rows"][0]["metric_name"] == "sota_lower_bound"
    assert matrix_report["benchmark_rows"][0]["metric_value"] == pytest.approx(0.835)
    assert matrix_report["benchmark_rows"][0]["setup_time_s"] is None
    assert matrix_report["benchmark_rows"][0]["train_time_s"] is None
    assert matrix_report["benchmark_rows"][0]["online_time_s"] is None
