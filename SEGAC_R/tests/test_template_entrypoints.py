import json
from pathlib import Path
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
for path in [SRC_ROOT, PROJECT_ROOT]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


from segac_r.app.config import load_matrix_config, load_run_config
from segac_r.app.experiment import run_batch, run_matrix
from segac_r.app.runner import run_single


def test_load_run_config_merges_single_layers() -> None:
    config = load_run_config("SEGAC_R/configs/legacy/runs/sioux_single_smoke.yaml")
    assert config["run_name"] == "sioux_single_smoke"
    assert config["execution_mode"] == "single"
    assert config["mode"] == "off-policy"
    assert config["od_mode"] == "single"
    assert config["train_ods_ref"] == "shared_smoke"
    assert config["eval_ods_ref"] == "shared_smoke"
    assert config["dataset"]["csv_name"] == "sioux_network"
    assert config["dataset"]["csv_path"] == "data/datasets/siouxfalls/edges.csv"
    assert config["dataset"]["origin"] == 2
    assert config["dataset"]["destination"] == 13
    assert config["dataset"]["max_steps"] == 24
    assert config["ods"]["train"] == [[2, 13]]
    assert config["ods"]["eval"] == [[2, 13]]
    assert config["benchmark"]["name"] == "siouxfalls_shared_v1"
    assert config["output"]["result_path"].endswith("SEGAC_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_single_smoke/result.json")


def test_load_run_config_merges_batch_layers_with_same_shared_od() -> None:
    config = load_run_config("SEGAC_R/configs/legacy/runs/sioux_batch_smoke.yaml")
    assert config["run_name"] == "sioux_batch_smoke"
    assert config["execution_mode"] == "batch"
    assert config["od_mode"] == "multi"
    assert config["train_ods_ref"] == "shared_smoke"
    assert config["eval_ods_ref"] == "shared_smoke"
    assert config["dataset"]["origin"] == 2
    assert config["dataset"]["destination"] == 13
    assert config["dataset"]["max_steps"] == 24
    assert config["ods"]["train"] == [[2, 13], [1, 24]]
    assert config["ods"]["eval"] == [[2, 13], [1, 24]]
    assert config["budget"]["alpha"] == 1.05


def test_load_run_config_reads_shared_benchmark_batch_run() -> None:
    config = load_run_config("SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml")
    assert config["run_name"] == "sioux_shared_benchmark_batch"
    assert config["execution_mode"] == "batch"
    assert config["device"] == "cuda"
    assert config["online_eval_device"] == "cpu"
    assert config["train_ods_ref"] == "shared_train_10"
    assert config["eval_ods_ref"] == "shared_eval_10"
    assert config["supplementary_unseen_eval_ods_ref"] is None
    assert len(config["ods"]["train"]) == 10
    assert len(config["ods"]["eval"]) == 10
    assert all(pair[1] == 22 for pair in config["ods"]["train"])
    assert all(pair[1] == 22 for pair in config["ods"]["eval"])
    assert config["ods"]["supplementary_unseen_eval"] == []


def test_load_run_config_reads_chengdu_single_slot_contract() -> None:
    config = load_run_config("SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml")
    assert config["run_name"] == "chengdu_weekday_peak_single_slot_official"
    assert config["execution_mode"] == "single"
    assert config["od_mode"] == "single"
    assert config["train_ods_ref"] == "shared_smoke"
    assert config["eval_ods_ref"] == "shared_smoke"
    assert config["od_path"].endswith("data/datasets/chengdu/weekday_peak/odlists.yaml")
    assert config["dataset"]["csv_path"] == "data/datasets/chengdu/weekday_peak/edges.csv"
    assert config["dataset"]["origin"] == 1
    assert config["dataset"]["destination"] == 81
    assert config["ods"]["train"] == [[1, 81]]
    assert config["ods"]["eval"] == [[1, 81]]


def test_load_run_config_reads_chengdu_tuned5_gpu_request_contract() -> None:
    config = load_run_config("SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml")
    assert config["run_name"] == "chengdu_weekday_peak_tuned5_official"
    assert config["execution_mode"] == "batch"
    assert config["train_ods_ref"] == "shared_eval_tuned5"
    assert config["eval_ods_ref"] == "shared_eval_tuned5"
    assert config["device"] == "cuda"
    assert config["online_eval_device"] == "cpu"


def test_load_run_config_reads_anaheim_single_smoke_contract() -> None:
    config = load_run_config("SEGAC_R/configs/legacy/runs/anaheim_single_smoke.yaml")
    assert config["run_name"] == "anaheim_single_smoke"
    assert config["execution_mode"] == "single"
    assert config["od_mode"] == "single"
    assert config["train_ods_ref"] == "shared_smoke"
    assert config["eval_ods_ref"] == "shared_smoke"
    assert config["od_path"].endswith("data/datasets/anaheim/odlists.yaml")
    assert config["dataset"]["csv_path"] == "data/datasets/anaheim/edges.csv"
    assert config["dataset"]["origin"] == 4
    assert config["dataset"]["destination"] == 2
    assert config["ods"]["train"] == [[4, 2]]
    assert config["ods"]["eval"] == [[4, 2]]


def test_load_run_config_reads_anaheim_50x50_batch_contract() -> None:
    config = load_run_config("SEGAC_R/configs/runs/anaheim_shared_50x50_batch.yaml")
    assert config["run_name"] == "anaheim_shared_50x50_batch"
    assert config["execution_mode"] == "batch"
    assert config["od_mode"] == "multi"
    assert config["scenario_name"] == "anaheim_shared_50x50_v1"
    assert config["train_ods_ref"] == "shared_train_50"
    assert config["eval_ods_ref"] == "shared_eval_50"
    assert config["device"] == "cuda"
    assert config["online_eval_device"] == "cpu"
    assert config["od_path"].endswith("data/datasets/anaheim/odlists.yaml")
    assert config["dataset"]["csv_path"] == "data/datasets/anaheim/edges.csv"
    assert len(config["ods"]["train"]) == 50
    assert len(config["ods"]["eval"]) == 50


def test_load_matrix_config_reads_run_list() -> None:
    config = load_matrix_config("SEGAC_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml")
    assert config["execution_mode"] == "matrix"
    assert config["matrix_name"] == "sioux_shared_benchmark_matrix"
    assert len(config["run_paths"]) == 1
    assert config["output"]["result_path"].endswith(
        "SEGAC_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_matrix/result.json"
    )


def test_run_single_writes_structured_result() -> None:
    result = run_single("SEGAC_R/configs/legacy/runs/sioux_single_smoke.yaml")
    assert result["schema_version"] == "segac_r.v1"
    assert result["algorithm"] == "SE-GAC"
    assert result["mode"] == "single"
    assert Path(result["log_path"]).is_file()
    assert Path(result["checkpoint_path"]).is_file()
    assert Path(result["config_path"]).is_file()
    assert Path(result["scenario_path"]).is_file()
    assert Path(result["preset_path"]).is_file()
    assert result["requested_device"] == "cpu"
    assert result["resolved_device"] == "cpu"
    assert result["training_device_requested"] == "cpu"
    assert result["training_device_resolved"] == "cpu"
    assert result["online_eval_device_requested"] == "cpu"
    assert result["online_eval_device_resolved"] == "cpu"
    assert result["device_note"] == "after_load_eval_uses_online_eval_device"
    assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert result["evaluation_contract"] == "loaded_policy_mean_score_eval"
    assert result["time_contract"] == "offline_warm_start_plus_train_online_eval"
    assert result["od_mode"] == "single"
    assert result["train_ods_ref"] == "shared_smoke"
    assert result["eval_ods_ref"] == "shared_smoke"
    assert Path(result["network"]).name == "edges.csv"
    assert result["budget_alpha"] > 0.0
    assert result["budget_source"] == "alpha_times_t_let"
    assert result["t_let"] > 0.0
    assert result["budget"] == pytest.approx(result["budget_alpha"] * result["t_let"])
    assert result["benchmark_name"] == "siouxfalls_shared_v1"
    assert result["timing"]["setup_time_s"] is None
    assert result["timing"]["train_time_s"] >= 0.0
    assert result["timing"]["decision_time_s"] >= 0.0
    assert result["timing"]["cpu_after_load_eval_time_s"] >= 0.0
    assert Path(result["benchmark_report_path"]).is_file()
    benchmark_report = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert benchmark_report["benchmark_rows"][0]["setup_time_s"] is None
    assert benchmark_report["benchmark_rows"][0]["config_path"] == result["config_path"]
    assert benchmark_report["benchmark_rows"][0]["training_device_requested"] == "cpu"
    assert benchmark_report["benchmark_rows"][0]["online_eval_device_resolved"] == "cpu"
    assert benchmark_report["benchmark_rows"][0]["cpu_after_load_eval_time_s"] >= 0.0
    log_text = Path(result["log_path"]).read_text(encoding="utf-8")
    assert "run_start" in log_text
    assert "setup" in log_text
    assert "warm_start" in log_text
    assert "checkpoint" in log_text
    assert "run_done" in log_text


def test_run_batch_writes_structured_result() -> None:
    result = run_batch("SEGAC_R/configs/legacy/runs/sioux_batch_smoke.yaml")
    assert result["schema_version"] == "segac_r.v1"
    assert result["algorithm"] == "SE-GAC"
    assert result["mode"] == "batch"
    assert Path(result["result_path"]).is_file()
    assert Path(result["log_path"]).is_file()
    assert Path(result["checkpoint_path"]).is_file()
    assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert result["evaluation_contract"] == "loaded_policy_mean_score_eval"
    assert result["time_contract"] == "offline_train_online_eval"
    assert result["od_mode"] == "multi"
    assert result["train_ods_ref"] == "shared_smoke"
    assert result["eval_ods_ref"] == "shared_smoke"
    assert len(result["records"]) == result["eval_od_count"]
    assert len(result["eval_records"]) == len(result["records"])
    assert len(result["train_eval_records"]) == result["train_eval_od_count"]
    assert result["train_eval_metric_name"] == "empirical_sota_at_T_train_ods"
    assert result["eval_metric_name"] == "empirical_sota_at_T_eval_ods"
    assert result["train_eval_metric_value"] >= 0.0
    assert result["eval_metric_value"] == pytest.approx(result["mean_score"])
    assert result["eval_metric_std"] == pytest.approx(result["std_score"])
    assert result["train_eval_evaluation_contract"] == "loaded_policy_mean_score_eval_on_train_ods"
    assert result["eval_evaluation_contract"] == "loaded_policy_mean_score_eval_on_eval_ods"
    assert result["requested_device"] == "cpu"
    assert result["resolved_device"] == "cpu"
    assert result["training_device_requested"] == "cpu"
    assert result["training_device_resolved"] == "cpu"
    assert result["online_eval_device_requested"] == "cpu"
    assert result["online_eval_device_resolved"] == "cpu"
    assert result["device_note"] == "after_load_eval_uses_online_eval_device"
    assert result["timing"]["setup_time_s"] is None
    assert result["timing"]["train_time_s"] >= 0.0
    assert result["timing"]["decision_time_s"] >= 0.0
    assert result["timing"]["train_eval_time_s"] >= 0.0
    assert result["timing"]["eval_time_s"] >= 0.0
    assert result["timing"]["cpu_after_load_eval_time_s"] >= 0.0
    assert Path(result["benchmark_report_path"]).is_file()
    benchmark_report = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert benchmark_report["benchmark_rows"][0]["setup_time_s"] is None
    assert benchmark_report["benchmark_rows"][0]["record_count"] == result["eval_od_count"]
    assert benchmark_report["benchmark_rows"][0]["od_pair_count"] == result["eval_od_count"]
    assert benchmark_report["benchmark_rows"][0]["train_eval_record_count"] == result["train_eval_od_count"]
    assert benchmark_report["benchmark_rows"][0]["train_eval_metric_name"] == "empirical_sota_at_T_train_ods"
    assert benchmark_report["benchmark_rows"][0]["eval_metric_name"] == "empirical_sota_at_T_eval_ods"
    assert benchmark_report["benchmark_rows"][0]["train_eval_time_s"] >= 0.0
    assert benchmark_report["benchmark_rows"][0]["eval_time_s"] >= 0.0
    assert benchmark_report["benchmark_rows"][0]["config_path"] == result["config_path"]
    assert benchmark_report["benchmark_rows"][0]["training_device_requested"] == "cpu"
    assert benchmark_report["benchmark_rows"][0]["online_eval_device_resolved"] == "cpu"
    assert benchmark_report["benchmark_rows"][0]["cpu_after_load_eval_time_s"] >= 0.0
    assert benchmark_report["native_metrics"]["train_eval_metric_value"] == pytest.approx(result["train_eval_metric_value"])
    assert len(benchmark_report["native_metrics"]["train_eval_records"]) == result["train_eval_od_count"]
    assert len(benchmark_report["native_metrics"]["eval_records"]) == len(result["records"])
    log_text = Path(result["log_path"]).read_text(encoding="utf-8")
    assert "run_start" in log_text
    assert "epoch" in log_text
    assert "train_eval" in log_text
    assert "epoch_eval" in log_text
    assert "final" in log_text
    assert "run_done" in log_text


def test_run_matrix_writes_structured_summary() -> None:
    result = run_matrix("SEGAC_R/configs/legacy/runs/template_matrix_smoke.yaml")
    assert result["schema_version"] == "segac_r.v1"
    assert result["algorithm"] == "SE-GAC"
    assert result["mode"] == "matrix"
    assert result["row_count"] == 2
    assert Path(result["log_path"]).is_file()
    assert Path("SEGAC_R/artifacts/official/benchmarks/siouxfalls_shared_v1/template_matrix_smoke/result.json").is_file()
    assert Path("SEGAC_R/artifacts/official/benchmarks/siouxfalls_shared_v1/template_matrix_smoke/rows.csv").is_file()
    assert {row["execution_mode"] for row in result["rows"]} == {"single", "batch"}
    assert {row["metric_name"] for row in result["rows"]} == {"mean_score"}
    assert {row["train_ods_ref"] for row in result["rows"]} == {"shared_smoke"}
    assert {row["eval_ods_ref"] for row in result["rows"]} == {"shared_smoke"}
    assert Path(result["benchmark_report_path"]).is_file()
    log_text = Path(result["log_path"]).read_text(encoding="utf-8")
    assert "matrix_case_start" in log_text
    assert "matrix_case_done" in log_text
    assert "run_done" in log_text
