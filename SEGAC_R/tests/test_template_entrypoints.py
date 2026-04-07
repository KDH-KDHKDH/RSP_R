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
    config = load_run_config("SEGAC_R/configs/runs/sioux_single_smoke.yaml")
    assert config["run_name"] == "sioux_single_smoke"
    assert config["execution_mode"] == "single"
    assert config["mode"] == "off-policy"
    assert config["dataset"]["csv_name"] == "sioux_network"
    assert config["dataset"]["csv_path"] == "data/datasets/siouxfalls/edges.csv"
    assert config["output"]["result_path"].endswith("SEGAC_R/artifacts/official/sioux_single_smoke.json")


def test_load_run_config_reads_cpu_compare_run() -> None:
    config = load_run_config("SEGAC_R/configs/runs/sioux_single_compare_cpu.yaml")
    assert config["run_name"] == "sioux_single_compare_cpu"
    assert config["execution_mode"] == "single"
    assert config["device"] == "cpu"
    assert config["budget"]["alpha"] == 1.05


def test_load_matrix_config_reads_run_list() -> None:
    config = load_matrix_config("SEGAC_R/configs/runs/template_matrix_smoke.yaml")
    assert config["execution_mode"] == "matrix"
    assert config["matrix_name"] == "template_matrix_smoke"
    assert len(config["run_paths"]) == 2
    assert config["output"]["result_path"].endswith("SEGAC_R/artifacts/official/template_matrix_smoke.json")


def test_run_single_writes_structured_result() -> None:
    result = run_single("SEGAC_R/configs/runs/sioux_single_smoke.yaml")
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
    assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert result["evaluation_contract"] == "loaded_policy_mean_score_eval"
    assert result["time_contract"] == "offline_warm_start_plus_train_online_eval"
    assert Path(result["network"]).name == "edges.csv"
    assert result["budget_alpha"] > 0.0
    assert result["budget_source"] == "alpha_times_t_let"
    assert result["t_let"] > 0.0
    assert result["budget"] == pytest.approx(result["budget_alpha"] * result["t_let"])
    assert result["timing"]["offline_time_s"] >= 0.0
    assert result["timing"]["online_time_s"] >= 0.0
    log_text = Path(result["log_path"]).read_text(encoding="utf-8")
    assert "run_start" in log_text
    assert "setup" in log_text
    assert "warm_start" in log_text
    assert "checkpoint" in log_text
    assert "run_done" in log_text


def test_run_batch_writes_structured_result() -> None:
    result = run_batch("SEGAC_R/configs/runs/sioux_batch_smoke.yaml")
    assert result["schema_version"] == "segac_r.v1"
    assert result["algorithm"] == "SE-GAC"
    assert result["mode"] == "batch"
    assert Path(result["result_path"]).is_file()
    assert Path(result["log_path"]).is_file()
    assert Path(result["checkpoint_path"]).is_file()
    assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert result["evaluation_contract"] == "loaded_policy_mean_score_eval"
    assert result["time_contract"] == "offline_train_online_eval"
    assert len(result["records"]) == 2
    log_text = Path(result["log_path"]).read_text(encoding="utf-8")
    assert "run_start" in log_text
    assert "epoch" in log_text
    assert "epoch_eval" in log_text
    assert "final" in log_text
    assert "run_done" in log_text


def test_run_matrix_writes_structured_summary() -> None:
    result = run_matrix("SEGAC_R/configs/runs/template_matrix_smoke.yaml")
    assert result["schema_version"] == "segac_r.v1"
    assert result["algorithm"] == "SE-GAC"
    assert result["mode"] == "matrix"
    assert result["row_count"] == 2
    assert Path(result["log_path"]).is_file()
    assert Path("SEGAC_R/artifacts/official/template_matrix_smoke.json").is_file()
    assert Path("SEGAC_R/artifacts/official/template_matrix_smoke.csv").is_file()
    assert {row["execution_mode"] for row in result["rows"]} == {"single", "batch"}
    assert {row["metric_name"] for row in result["rows"]} == {"mean_score"}
    log_text = Path(result["log_path"]).read_text(encoding="utf-8")
    assert "matrix_case_start" in log_text
    assert "matrix_case_done" in log_text
    assert "run_done" in log_text
