import csv
import json
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parent


def test_replication_directories_exist() -> None:
    expected_dirs = [
        "comparison",
        "data",
        "docs",
        "frontend",
        "GE_DDRL",
        "GE_DDRL_R",
        "GP4",
        "FMA",
        "FMA_R",
        "GP4_R",
        "SEGAC",
        "SEGAC_R",
        "DDP",
        "DDP_R",
        "CTD",
        "CTD_R",
        "GP3",
        "GP3_R",
    ]
    for directory_name in expected_dirs:
        directory_path = REPO_ROOT / directory_name
        assert directory_path.is_dir(), f"missing directory: {directory_path}"


def test_fma_baseline_assets_exist() -> None:
    expected_paths = [
        "FMA/README.md",
        "FMA/main.py",
        "FMA/fma.py",
        "FMA/prakash.py",
        "FMA/cao.py",
        "FMA/evaluation.py",
        "FMA/Networks",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.exists(), f"missing FMA asset: {target_path}"


def test_fma_replication_docs_exist() -> None:
    expected_docs = [
        "FMA_R/README.md",
        "FMA_R/PLAN.md",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing FMA_R doc: {target_path}"


def test_fma_python_scaffold_exists() -> None:
    expected_paths = [
        "FMA_R/pyproject.toml",
        "FMA_R/requirements.txt",
        "FMA_R/configs/legacy/scenarios/sioux_shared_smoke.yaml",
        "FMA_R/configs/scenarios/sioux_shared_benchmark.yaml",
        "FMA_R/configs/presets/sioux_shared_default.yaml",
        "FMA_R/configs/legacy/runs/sioux_shared_smoke.yaml",
        "FMA_R/configs/runs/sioux_shared_benchmark_batch.yaml",
        "FMA_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml",
        "FMA_R/scripts/run_single.py",
        "FMA_R/scripts/run_batch.py",
        "FMA_R/scripts/run_matrix.py",
        "FMA_R/src/fma_r/__init__.py",
        "FMA_R/src/fma_r/paper_inventory.py",
        "FMA_R/src/fma_r/algo/__init__.py",
        "FMA_R/src/fma_r/algo/fma.py",
        "FMA_R/src/fma_r/algo/policy.py",
        "FMA_R/src/fma_r/eval/__init__.py",
        "FMA_R/src/fma_r/eval/io.py",
        "FMA_R/src/fma_r/eval/network.py",
        "FMA_R/src/fma_r/eval/metrics.py",
        "FMA_R/src/fma_r/app/__init__.py",
        "FMA_R/src/fma_r/app/config.py",
        "FMA_R/src/fma_r/app/runlog.py",
        "FMA_R/src/fma_r/app/runner.py",
        "FMA_R/src/fma_r/vendor/__init__.py",
        "FMA_R/src/fma_r/vendor/networkx_compat.py",
        "FMA_R/PLAN.md",
        "FMA_R/tests/test_phase1_single_run.py",
        "FMA_R/tests/test_batch_run.py",
        "FMA_R/tests/test_matrix_run.py",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing FMA_R scaffold file: {target_path}"


def test_fma_artifact_directories_exist() -> None:
    expected_dirs = [
        "FMA_R/artifacts/official",
        "FMA_R/artifacts/tuning",
        "FMA_R/artifacts/logs",
    ]
    for relative_path in expected_dirs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_dir(), f"missing FMA_R artifact directory: {target_path}"


def test_ddp_baseline_assets_exist() -> None:
    expected_paths = [
        "DDP/README.md",
        "DDP/main.m",
        "DDP/DDP_DL.m",
        "DDP/Pi_tau.m",
        "DDP/AO_star.m",
        "DDP/RAO_star.m",
        "DDP/Kahni_RSP.m",
        "DDP/Zyf_RSP.m",
        "DDP/experiment",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.exists(), f"missing DDP asset: {target_path}"


def test_root_baseline_docs_exist() -> None:
    expected_docs = [
        "PLAN.md",
        "comparison/README.md",
        "comparison/catalog.py",
        "comparison/docs/README.md",
        "comparison/docs/core_schema_review_standard.md",
        "comparison/docs/siouxfalls_shared_scientific_audit.md",
        "comparison/docs/track_layering_plan.md",
        "comparison/configs/README.md",
        "comparison/configs/benchmarks/README.md",
        "comparison/configs/benchmarks/chengdu_weekday_peak_multi_od_v1.yaml",
        "comparison/configs/benchmarks/siouxfalls_shared_v1.yaml",
        "comparison/configs/chengdu_weekday_peak_multi_od_v1.yaml",
        "comparison/configs/siouxfalls_shared_v1.yaml",
        "comparison/notebooks/README.md",
        "comparison/notebooks/comparison_dashboard.ipynb",
        "comparison/outputs/README.md",
        "comparison/scripts/run_all_tracks.py",
        "comparison/tests/test_catalog.py",
        "comparison/tests/test_runner.py",
        "frontend/README.md",
        "frontend/config/maps/siouxfalls.yaml",
        "frontend/config/maps/anaheim.yaml",
        "frontend/config/layouts/README.md",
        "frontend/scripts/build_frontend_bundle.py",
        "frontend/scripts/serve.py",
        "frontend/src/rsp_frontend/__init__.py",
        "frontend/src/rsp_frontend/bundle.py",
        "frontend/tests/test_bundle.py",
        "frontend/web/index.html",
        "frontend/web/app.css",
        "frontend/web/app.js",
        "frontend/web/data/result_explorer_bundle.json",
        "docs/IMPLEMENTATION_BASELINE.md",
        "docs/DOC_CLEANUP_PLAN.md",
        "docs/DOC_REVIEW_STANDARD.md",
        "docs/DOC_DELETE_CANDIDATES.md",
        "docs/REPOSITORY_FINAL_STATE_PLAN.md",
        "docs/R_PROJECTS_INDEX.md",
        "docs/R_DATASET_INDEX.md",
        "data/README.md",
        "data/ADAPTER_MAPPING.md",
        "data/registry/datasets.yaml",
        "data/registry/adapter_mapping.yaml",
        "data/schemas/README.md",
        "data/schemas/edges_schema.md",
        "data/schemas/odlists_schema.md",
        "data/schemas/demand_schema.md",
        "data/datasets/siouxfalls/README.md",
        "data/datasets/siouxfalls/meta.yaml",
        "data/datasets/siouxfalls/edges.csv",
        "data/datasets/siouxfalls/odlists.yaml",
        "data/datasets/siouxfalls/demand.csv",
        "data/datasets/chengdu/README.md",
        "data/datasets/chengdu/meta.yaml",
        "data/datasets/chengdu/edges_topology.csv",
        "data/datasets/chengdu/edges_weekday_offpeak.csv",
        "data/datasets/chengdu/edges_weekday_peak.csv",
        "data/datasets/chengdu/edges_weekend_offpeak.csv",
        "data/datasets/chengdu/edges_weekend_peak.csv",
        "data/datasets/chengdu/odlists.yaml",
        "data/datasets/chengdu/demand.csv",
        "data/datasets/chengdu/weekday_offpeak/edges.csv",
        "data/datasets/chengdu/weekday_offpeak/odlists.yaml",
        "data/datasets/chengdu/weekday_offpeak/demand.csv",
        "data/datasets/chengdu/weekday_offpeak/meta.yaml",
        "data/datasets/chengdu/weekday_peak/edges.csv",
        "data/datasets/chengdu/weekday_peak/odlists.yaml",
        "data/datasets/chengdu/weekday_peak/demand.csv",
        "data/datasets/chengdu/weekday_peak/meta.yaml",
        "data/datasets/chengdu/weekend_offpeak/edges.csv",
        "data/datasets/chengdu/weekend_offpeak/odlists.yaml",
        "data/datasets/chengdu/weekend_offpeak/demand.csv",
        "data/datasets/chengdu/weekend_offpeak/meta.yaml",
        "data/datasets/chengdu/weekend_peak/edges.csv",
        "data/datasets/chengdu/weekend_peak/odlists.yaml",
        "data/datasets/chengdu/weekend_peak/demand.csv",
        "data/datasets/chengdu/weekend_peak/meta.yaml",
        "data/datasets/anaheim/README.md",
        "data/datasets/anaheim/meta.yaml",
        "data/datasets/anaheim/edges.csv",
        "data/datasets/anaheim/odlists.yaml",
        "data/datasets/anaheim/demand.csv",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing root baseline doc: {target_path}"


def test_root_legacy_docs_index_exists() -> None:
    expected_docs = [
        "docs/legacy/README.md",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing root legacy doc: {target_path}"


def test_root_utility_scripts_exist() -> None:
    expected_scripts = [
        "scripts/build_anaheim_canonical_dataset.py",
    ]
    for relative_path in expected_scripts:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing root utility script: {target_path}"


def test_root_pipeline_scripts_removed() -> None:
    removed_scripts = [
        "scripts/run_siouxfalls_official_pipeline.sh",
        "scripts/run_chengdu_official_pipeline.sh",
        "scripts/run_chengdu_multi_od_official_pipeline.sh",
        "scripts/run_anaheim_official_pipeline.sh",
        "scripts/run_chengdu_tuned5_pipeline.sh",
    ]
    for relative_path in removed_scripts:
        target_path = REPO_ROOT / relative_path
        assert not target_path.exists(), f"unexpected legacy root pipeline script: {target_path}"


def test_ddp_replication_docs_exist() -> None:
    expected_docs = [
        "DDP_R/README.md",
        "DDP_R/configs/README.md",
        "DDP_R/scripts/README.md",
        "DDP_R/outputs/README.md",
        "DDP_R/artifacts/README.md",
        "DDP_R/artifacts/official/README.md",
        "DDP_R/artifacts/tuning/README.md",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing DDP_R doc: {target_path}"


def test_ctd_baseline_assets_exist() -> None:
    expected_paths = [
        "CTD/README.md",
        "CTD/most_simple_network_CTD.m",
        "CTD/func_epsilon_greedy_action.m",
        "CTD/func_next_state.m",
        "CTD/func_reward_four_distribution.m",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.exists(), f"missing CTD asset: {target_path}"


def test_ctd_replication_docs_exist() -> None:
    expected_docs = [
        "CTD_R/README.md",
        "CTD_R/PLAN.md",
        "CTD_R/pyproject.toml",
        "CTD_R/requirements.txt",
        "CTD_R/configs/legacy/scenarios/sioux_falls_smoke.json",
        "CTD_R/configs/legacy/scenarios/sioux_shared_benchmark_batch.json",
        "CTD_R/configs/legacy/presets/sioux_default.json",
        "CTD_R/configs/legacy/presets/sioux_compare_medium.json",
        "CTD_R/configs/legacy/runs/sioux_smoke.json",
        "CTD_R/configs/legacy/runs/sioux_shared_benchmark_batch.json",
        "CTD_R/configs/legacy/runs/sioux_zeta_scan_smoke.json",
        "CTD_R/configs/legacy/runs/sioux_lambda_variance_scan_smoke.json",
        "CTD_R/configs/legacy/runs/template_matrix_smoke.json",
        "CTD_R/scripts/run_single.py",
        "CTD_R/scripts/run_batch.py",
        "CTD_R/scripts/run_matrix.py",
        "CTD_R/src/ctd_r/__init__.py",
        "CTD_R/src/ctd_r/algo/__init__.py",
        "CTD_R/src/ctd_r/algo/td_learning.py",
        "CTD_R/src/ctd_r/eval/__init__.py",
        "CTD_R/src/ctd_r/eval/graph.py",
        "CTD_R/src/ctd_r/eval/io.py",
        "CTD_R/src/ctd_r/app/__init__.py",
        "CTD_R/src/ctd_r/app/config.py",
        "CTD_R/src/ctd_r/app/runlog.py",
        "CTD_R/src/ctd_r/app/runner.py",
        "CTD_R/src/ctd_r/app/experiment.py",
        "CTD_R/src/ctd_r/paper_inventory.py",
        "CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp",
        "CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_trips.tntp",
        "CTD_R/tests/test_single_run.py",
        "CTD_R/tests/test_batch_run.py",
        "CTD_R/tests/test_matrix_run.py",
        "CTD_R/tests/test_runtime.py",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing CTD_R asset: {target_path}"


def test_gp3_baseline_assets_exist() -> None:
    expected_paths = [
        "GP3/README.md",
        "GP3/Readme-python.md",
        "GP3/main.m",
        "GP3/main_sioux_network.m",
        "GP3/main_chengdu_time.m",
        "GP3/func_GP3.m",
        "GP3/func_GP3_accelerate.m",
        "GP3/func_rsp_SP.m",
        "GP3/func_rsp_SG.m",
        "GP3/func_rsp_LR.m",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.exists(), f"missing GP3 asset: {target_path}"


def test_gp4_reference_assets_exist() -> None:
    expected_paths = [
        "GP4/README.md",
        "GP4/main.py",
        "GP4/GP4.py",
        "GP4/benchmark.py",
        "GP4/evaluation.py",
        "GP4/func.py",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing GP4 reference asset: {target_path}"


def test_gp4_replication_docs_exist() -> None:
    expected_docs = [
        "GP4_R/README.md",
        "GP4_R/PLAN.md",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing GP4_R doc: {target_path}"


def test_gp4_python_scaffold_exists() -> None:
    expected_paths = [
        "GP4_R/pyproject.toml",
        "GP4_R/requirements.txt",
        "GP4_R/scripts/run_single.py",
        "GP4_R/scripts/run_batch.py",
        "GP4_R/scripts/run_matrix.py",
        "GP4_R/src/gp4_r/__init__.py",
        "GP4_R/src/gp4_r/paper_inventory.py",
        "GP4_R/src/gp4_r/algo/__init__.py",
        "GP4_R/src/gp4_r/algo/gp4.py",
        "GP4_R/src/gp4_r/algo/benchmarks.py",
        "GP4_R/src/gp4_r/eval/__init__.py",
        "GP4_R/src/gp4_r/eval/io.py",
        "GP4_R/src/gp4_r/eval/network.py",
        "GP4_R/src/gp4_r/eval/metrics.py",
        "GP4_R/src/gp4_r/app/__init__.py",
        "GP4_R/src/gp4_r/app/config.py",
        "GP4_R/src/gp4_r/app/runlog.py",
        "GP4_R/src/gp4_r/app/runner.py",
        "GP4_R/configs/legacy/scenarios/sioux_shared_smoke.yaml",
        "GP4_R/configs/scenarios/sioux_shared_benchmark_batch.yaml",
        "GP4_R/configs/presets/gp4_shared_default.yaml",
        "GP4_R/configs/legacy/runs/sioux_shared_smoke.yaml",
        "GP4_R/configs/runs/sioux_shared_benchmark_batch.yaml",
        "GP4_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml",
        "GP4_R/PLAN.md",
        "GP4_R/tests/test_phase0_scaffold.py",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing GP4_R scaffold file: {target_path}"


def test_gp4_artifact_directories_exist() -> None:
    expected_dirs = [
        "GP4_R/artifacts/official",
        "GP4_R/artifacts/tuning",
        "GP4_R/artifacts/logs",
    ]
    for relative_path in expected_dirs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_dir(), f"missing GP4_R artifact directory: {target_path}"


def test_gp3_replication_docs_exist() -> None:
    expected_docs = [
        "GP3_R/README.md",
        "GP3_R/PLAN.md",
        "GP3_R/configs/README.md",
        "GP3_R/scripts/README.md",
        "GP3_R/outputs/README.md",
        "GP3_R/artifacts/README.md",
        "GP3_R/artifacts/checkpoints/README.md",
        "GP3_R/artifacts/official/README.md",
        "GP3_R/artifacts/tuning/README.md",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing GP3_R doc: {target_path}"


def test_gp3_python_scaffold_exists() -> None:
    expected_paths = [
        "GP3_R/pyproject.toml",
        "GP3_R/requirements.txt",
        "GP3_R/scripts/run_single.py",
        "GP3_R/scripts/run_batch.py",
        "GP3_R/scripts/run_matrix.py",
        "GP3_R/src/gp3_r/__init__.py",
        "GP3_R/src/gp3_r/paper_inventory.py",
        "GP3_R/src/gp3_r/algo/__init__.py",
        "GP3_R/src/gp3_r/algo/gp3.py",
        "GP3_R/src/gp3_r/eval/__init__.py",
        "GP3_R/src/gp3_r/eval/io.py",
        "GP3_R/src/gp3_r/eval/network.py",
        "GP3_R/src/gp3_r/eval/metrics.py",
        "GP3_R/src/gp3_r/app/__init__.py",
        "GP3_R/src/gp3_r/app/config.py",
        "GP3_R/src/gp3_r/app/runlog.py",
        "GP3_R/src/gp3_r/app/result_schema.py",
        "GP3_R/src/gp3_r/app/runner.py",
        "GP3_R/configs/legacy/scenarios/simple_parallel_smoke.yaml",
        "GP3_R/configs/legacy/scenarios/sioux_public_smoke.yaml",
        "GP3_R/configs/scenarios/siouxfalls_shared_v1.yaml",
        "GP3_R/configs/legacy/scenarios/chengdu_weekend_offpeak.yaml",
        "GP3_R/configs/legacy/scenarios/chengdu_weekend_peak.yaml",
        "GP3_R/configs/legacy/scenarios/chengdu_weekday_offpeak.yaml",
        "GP3_R/configs/legacy/scenarios/chengdu_weekday_peak.yaml",
        "GP3_R/configs/presets/gp3_default.yaml",
        "GP3_R/configs/legacy/runs/simple_smoke.yaml",
        "GP3_R/configs/legacy/runs/sioux_smoke.yaml",
        "GP3_R/configs/legacy/runs/sioux_batch_smoke.yaml",
        "GP3_R/configs/legacy/runs/siouxfalls_shared_smoke.yaml",
        "GP3_R/configs/runs/siouxfalls_shared_batch.yaml",
        "GP3_R/configs/legacy/runs/siouxfalls_shared_matrix.yaml",
        "GP3_R/configs/legacy/runs/chengdu_weekday_peak.yaml",
        "GP3_R/configs/legacy/runs/chengdu_compare_zeta_1.yaml",
        "GP3_R/configs/legacy/runs/chengdu_compare_zeta_5.yaml",
        "GP3_R/configs/legacy/runs/chengdu_compare_zeta_10.yaml",
        "GP3_R/configs/legacy/runs/simple_checkpoint_smoke.yaml",
        "GP3_R/configs/legacy/runs/template_matrix_smoke.yaml",
        "GP3_R/tests/test_phase0_scaffold.py",
        "GP3_R/tests/test_single_run.py",
        "GP3_R/tests/test_batch_run.py",
        "GP3_R/tests/test_matrix_run.py",
        "GP3_R/tests/test_source_alignment.py",
        "GP3_R/tests/test_runlog.py",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing GP3_R scaffold file: {target_path}"


def test_gp3_artifact_directories_exist() -> None:
    expected_dirs = [
        "GP3_R/artifacts/official",
        "GP3_R/artifacts/tuning",
        "GP3_R/artifacts/logs",
        "GP3_R/artifacts/checkpoints",
    ]
    for relative_path in expected_dirs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_dir(), f"missing GP3_R artifact directory: {target_path}"


def test_ddp_python_scaffold_exists() -> None:
    expected_paths = [
        "DDP_R/pyproject.toml",
        "DDP_R/requirements.txt",
        "DDP_R/artifacts/README.md",
        "DDP_R/artifacts/official/README.md",
        "DDP_R/artifacts/tuning/README.md",
        "DDP_R/outputs/README.md",
        "DDP_R/configs/README.md",
        "DDP_R/configs/legacy/scenarios/chengdu_weekday_offpeak.yaml",
        "DDP_R/configs/legacy/scenarios/chengdu_weekday_peak.yaml",
        "DDP_R/configs/legacy/scenarios/chengdu_weekend_offpeak.yaml",
        "DDP_R/configs/legacy/scenarios/chengdu_weekend_peak.yaml",
        "DDP_R/configs/scenarios/siouxfalls_shared_v1.yaml",
        "DDP_R/configs/legacy/presets/ddp_default.yaml",
        "DDP_R/configs/legacy/presets/ddp_tuned.yaml",
        "DDP_R/configs/legacy/runs/chengdu_smoke.yaml",
        "DDP_R/configs/legacy/runs/chengdu_batch.yaml",
        "DDP_R/configs/legacy/runs/chengdu_matrix.yaml",
        "DDP_R/configs/legacy/runs/siouxfalls_shared_smoke.yaml",
        "DDP_R/configs/runs/siouxfalls_shared_batch.yaml",
        "DDP_R/configs/legacy/runs/siouxfalls_shared_matrix.yaml",
        "DDP_R/configs/legacy/runs/chengdu_compare_zeta_1.yaml",
        "DDP_R/configs/legacy/runs/chengdu_compare_zeta_5.yaml",
        "DDP_R/configs/legacy/runs/chengdu_compare_zeta_10.yaml",
        "DDP_R/src/ddp_r/__init__.py",
        "DDP_R/src/ddp_r/algo/__init__.py",
        "DDP_R/src/ddp_r/algo/ddp.py",
        "DDP_R/src/ddp_r/algo/policy.py",
        "DDP_R/src/ddp_r/eval/__init__.py",
        "DDP_R/src/ddp_r/eval/io.py",
        "DDP_R/src/ddp_r/eval/network.py",
        "DDP_R/src/ddp_r/eval/metrics.py",
        "DDP_R/src/ddp_r/eval/simulator.py",
        "DDP_R/src/ddp_r/app/__init__.py",
        "DDP_R/src/ddp_r/app/config.py",
        "DDP_R/src/ddp_r/app/experiment.py",
        "DDP_R/src/ddp_r/app/runlog.py",
        "DDP_R/src/ddp_r/app/runner.py",
        "DDP_R/scripts/run_single.py",
        "DDP_R/scripts/run_batch.py",
        "DDP_R/scripts/run_matrix.py",
        "DDP_R/tests/test_phase1_skeleton.py",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing DDP_R scaffold file: {target_path}"


def test_ddp_artifact_directories_exist() -> None:
    expected_dirs = [
        "DDP_R/artifacts/official",
        "DDP_R/artifacts/tuning",
        "DDP_R/artifacts/logs",
    ]
    for relative_path in expected_dirs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_dir(), f"missing DDP_R artifact directory: {target_path}"


def test_root_readme_mentions_workspace_pairs() -> None:
    readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert "PLAN.md" in readme_text
    assert "data/" in readme_text
    assert "docs/" in readme_text
    assert "DOC_CLEANUP_PLAN.md" in readme_text
    assert "DOC_REVIEW_STANDARD.md" in readme_text
    assert "DOC_DELETE_CANDIDATES.md" in readme_text
    assert "REPOSITORY_FINAL_STATE_PLAN.md" in readme_text
    assert "R_PROJECTS_INDEX.md" in readme_text
    assert "R_DATASET_INDEX.md" in readme_text
    assert "DDP/" in readme_text
    assert "DDP_R/" in readme_text
    assert "FMA_R/" in readme_text
    assert "SEGAC_R/" in readme_text
    assert "CTD/" in readme_text
    assert "CTD_R/" in readme_text
    assert "GP3/" in readme_text
    assert "GP3_R/" in readme_text
    assert "GP4/" in readme_text
    assert "GP4_R/" in readme_text
    assert "GE_DDRL/" in readme_text
    assert "GE_DDRL_R/" in readme_text
    assert "shared-main-sample" in readme_text


def test_data_registry_lists_three_dataset_families() -> None:
    registry_text = (REPO_ROOT / "data/registry/datasets.yaml").read_text(encoding="utf-8")
    assert "siouxfalls:" in registry_text
    assert "chengdu:" in registry_text
    assert "anaheim:" in registry_text


def test_siouxfalls_canonical_dataset_is_populated() -> None:
    registry_payload = yaml.safe_load((REPO_ROOT / "data/registry/datasets.yaml").read_text(encoding="utf-8"))
    assert registry_payload["datasets"]["siouxfalls"]["status"] == "canonical_ready"

    meta_payload = yaml.safe_load((REPO_ROOT / "data/datasets/siouxfalls/meta.yaml").read_text(encoding="utf-8"))
    assert meta_payload["status"] == "canonical_ready"
    assert meta_payload["canonical_semantics"]["edge_count"] == 76
    assert meta_payload["canonical_semantics"]["node_count"] == 24
    assert meta_payload["canonical_semantics"]["non_zero_od_count"] == 528
    assert meta_payload["canonical_semantics"]["total_od_flow"] == 360600.0

    with (REPO_ROOT / "data/datasets/siouxfalls/edges.csv").open(encoding="utf-8", newline="") as handle:
        edge_rows = list(csv.DictReader(handle))
    assert len(edge_rows) == 76
    assert edge_rows[0]["edge_id"] == "1"
    assert edge_rows[0]["from"] == "1"
    assert edge_rows[0]["to"] == "2"
    assert float(edge_rows[0]["cost_var"]) > 0.0
    assert float(edge_rows[0]["cost_std"]) > 0.0
    assert edge_rows[0]["traversal_probability"] == "1.0"

    with (REPO_ROOT / "data/datasets/siouxfalls/demand.csv").open(encoding="utf-8", newline="") as handle:
        demand_rows = list(csv.DictReader(handle))
    assert len(demand_rows) == 528
    assert demand_rows[0] == {"origin": "1", "destination": "2", "demand": "100.0"}
    assert sum(float(row["demand"]) for row in demand_rows) == 360600.0

    odlists_payload = yaml.safe_load((REPO_ROOT / "data/datasets/siouxfalls/odlists.yaml").read_text(encoding="utf-8"))
    assert odlists_payload["od_lists"]["shared_smoke"] == [[2, 13], [1, 24]]
    assert sorted(odlists_payload["od_lists"]["shared_train_10"]) == [[origin, 22] for origin in range(1, 11)]
    assert sorted(odlists_payload["od_lists"]["shared_eval_10"]) == [[origin, 22] for origin in range(11, 21)]


def test_shared_sioux_batch_compare_configs_use_split_train_eval_refs() -> None:
    ddp_batch = yaml.safe_load((REPO_ROOT / "DDP_R/configs/runs/siouxfalls_shared_batch.yaml").read_text(encoding="utf-8"))
    gp3_batch = yaml.safe_load((REPO_ROOT / "GP3_R/configs/runs/siouxfalls_shared_batch.yaml").read_text(encoding="utf-8"))
    ctd_batch = yaml.safe_load(
        (REPO_ROOT / "CTD_R/configs/scenarios/sioux_shared_benchmark_batch.yaml").read_text(encoding="utf-8")
    )
    segac_batch = yaml.safe_load((REPO_ROOT / "SEGAC_R/configs/scenarios/sioux_shared_benchmark_batch.yaml").read_text(encoding="utf-8"))
    fma_batch = yaml.safe_load((REPO_ROOT / "FMA_R/configs/scenarios/sioux_shared_benchmark.yaml").read_text(encoding="utf-8"))
    gp4_batch = yaml.safe_load(
        (REPO_ROOT / "GP4_R/configs/scenarios/sioux_shared_benchmark_batch.yaml").read_text(encoding="utf-8")
    )
    ge_ddrl_batch = yaml.safe_load(
        (REPO_ROOT / "GE_DDRL_R/configs/scenarios/sioux_shared_benchmark_batch.yaml").read_text(encoding="utf-8")
    )
    compare_track = yaml.safe_load((REPO_ROOT / "comparison/configs/siouxfalls_shared_v1.yaml").read_text(encoding="utf-8"))

    assert ddp_batch["od_mode"] == "multi"
    assert ddp_batch["benchmark"]["metric_name"] == "empirical_mean_std_objective"
    assert gp3_batch["od_mode"] == "multi"
    assert gp3_batch["benchmark"]["metric_name"] == "empirical_mean_std_objective"

    assert ctd_batch["od_mode"] == "multi"
    assert ctd_batch["train_ods_ref"] == "shared_train_10"
    assert ctd_batch["eval_ods_ref"] == "shared_eval_10"
    assert ctd_batch["batch_kind"] == "shared_od_benchmark"
    assert "nu" not in ctd_batch

    assert segac_batch["od_mode"] == "multi"
    assert segac_batch["train_ods_ref"] == "shared_train_10"
    assert segac_batch["eval_ods_ref"] == "shared_eval_10"

    assert fma_batch["od_mode"] == "multi"
    assert fma_batch["train_ods_ref"] == "shared_train_10"
    assert fma_batch["eval_ods_ref"] == "shared_eval_10"

    assert gp4_batch["od_mode"] == "multi"
    assert gp4_batch["train_ods_ref"] == "shared_train_10"
    assert gp4_batch["eval_ods_ref"] == "shared_eval_10"

    assert ge_ddrl_batch["od_mode"] == "multi"
    assert ge_ddrl_batch["train_ods_ref"] == "shared_train_10"
    assert ge_ddrl_batch["eval_ods_ref"] == "shared_eval_10"
    assert "supplementary_unseen_eval_ods_ref" not in ge_ddrl_batch

    assert [entry["project"] for entry in compare_track["entries"]] == ["DDP_R", "GP3_R", "CTD_R", "SEGAC_R", "FMA_R", "GP4_R", "GE_DDRL_R"]


def test_chengdu_multi_od_official_configs_use_shared_eval_100() -> None:
    ctd_run = json.loads(
        (REPO_ROOT / "CTD_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.json").read_text(encoding="utf-8")
    )
    ddp_run = yaml.safe_load(
        (REPO_ROOT / "DDP_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    gp3_run = yaml.safe_load(
        (REPO_ROOT / "GP3_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    gp4_run = yaml.safe_load(
        (REPO_ROOT / "GP4_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    fma_run = yaml.safe_load(
        (REPO_ROOT / "FMA_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    segac_run = yaml.safe_load(
        (REPO_ROOT / "SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    ge_ddrl_run = yaml.safe_load(
        (REPO_ROOT / "GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    ctd_scenario = json.loads(
        (REPO_ROOT / "CTD_R/configs/legacy/scenarios/chengdu_weekday_peak_multi_od_official.json").read_text(encoding="utf-8")
    )
    ddp_scenario = yaml.safe_load(
        (REPO_ROOT / "DDP_R/configs/legacy/scenarios/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    gp3_scenario = yaml.safe_load(
        (REPO_ROOT / "GP3_R/configs/legacy/scenarios/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    gp4_scenario = yaml.safe_load(
        (REPO_ROOT / "GP4_R/configs/legacy/scenarios/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    fma_scenario = yaml.safe_load(
        (REPO_ROOT / "FMA_R/configs/legacy/scenarios/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    segac_scenario = yaml.safe_load(
        (REPO_ROOT / "SEGAC_R/configs/legacy/scenarios/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    ge_ddrl_scenario = yaml.safe_load(
        (REPO_ROOT / "GE_DDRL_R/configs/legacy/scenarios/chengdu_weekday_peak_multi_od_official.yaml").read_text(encoding="utf-8")
    )
    compare_track = yaml.safe_load(
        (REPO_ROOT / "comparison/configs/chengdu_weekday_peak_multi_od_v1.yaml").read_text(encoding="utf-8")
    )
    benchmark_meta = yaml.safe_load(
        (REPO_ROOT / "comparison/configs/benchmarks/chengdu_weekday_peak_multi_od_v1.yaml").read_text(encoding="utf-8")
    )

    assert ctd_run["run_name"] == "chengdu_weekday_peak_multi_od_official"
    assert ddp_run["run_name"] == "chengdu_weekday_peak_multi_od_official"
    assert gp3_run["run_name"] == "chengdu_weekday_peak_multi_od_official"
    assert gp4_run["run_name"] == "chengdu_weekday_peak_multi_od_official"
    assert fma_run["run_name"] == "chengdu_weekday_peak_multi_od_official"
    assert segac_run["run_name"] == "chengdu_weekday_peak_multi_od_official"
    assert ge_ddrl_run["run_name"] == "chengdu_weekday_peak_multi_od_official"

    assert ctd_scenario["benchmark"]["name"] == "chengdu_weekday_peak_multi_od_v1"
    assert ctd_scenario["train_ods_ref"] == "shared_eval_100"
    assert ctd_scenario["eval_ods_ref"] == "shared_eval_100"
    assert ctd_scenario["trips_path"] == "../../../../data/datasets/chengdu/weekday_peak/demand.csv"

    assert ddp_scenario["name"] == "chengdu_weekday_peak_multi_od_official"
    assert ddp_scenario["train_ods_ref"] == "shared_eval_100"
    assert ddp_scenario["eval_ods_ref"] == "shared_eval_100"
    assert ddp_scenario["dataset_mode"] == "root_chengdu_canonical_edges"

    assert gp3_scenario["name"] == "chengdu_weekday_peak_multi_od_official"
    assert gp3_scenario["train_ods_ref"] == "shared_eval_100"
    assert gp3_scenario["eval_ods_ref"] == "shared_eval_100"
    assert gp3_scenario["dataset"]["kind"] == "root_chengdu_canonical_edges"

    assert gp4_scenario["benchmark"]["name"] == "chengdu_weekday_peak_multi_od_v1"
    assert gp4_scenario["train_ods_ref"] == "shared_eval_100"
    assert gp4_scenario["eval_ods_ref"] == "shared_eval_100"

    assert fma_scenario["benchmark"]["name"] == "chengdu_weekday_peak_multi_od_v1"
    assert fma_scenario["train_ods_ref"] == "shared_eval_100"
    assert fma_scenario["eval_ods_ref"] == "shared_eval_100"

    assert segac_scenario["benchmark"]["name"] == "chengdu_weekday_peak_multi_od_v1"
    assert segac_scenario["train_ods_ref"] == "shared_eval_100"
    assert segac_scenario["eval_ods_ref"] == "shared_eval_100"
    assert segac_scenario["dataset"]["csv_path"] == "data/datasets/chengdu/weekday_peak/edges.csv"

    assert ge_ddrl_scenario["benchmark"]["name"] == "chengdu_weekday_peak_multi_od_v1"
    assert ge_ddrl_scenario["train_ods_ref"] == "shared_eval_100"
    assert ge_ddrl_scenario["eval_ods_ref"] == "shared_eval_100"

    assert [entry["project"] for entry in compare_track["entries"]] == ["DDP_R", "GP3_R", "CTD_R", "SEGAC_R", "FMA_R", "GP4_R", "GE_DDRL_R"]
    assert benchmark_meta["benchmark_name"] == "chengdu_weekday_peak_multi_od_v1"
    assert benchmark_meta["shared_definitions"]["maintained_official_train_ods_ref"] == "shared_eval_100"
    assert benchmark_meta["shared_definitions"]["maintained_official_eval_ods_ref"] == "shared_eval_100"
    assert benchmark_meta["shared_definitions"]["maintained_official_eval_ods_count"] == 100


def test_anaheim_all_to_one_contracts_are_consistent() -> None:
    odlists_payload = yaml.safe_load((REPO_ROOT / "data/datasets/anaheim/odlists.yaml").read_text(encoding="utf-8"))
    train_pairs = odlists_payload["od_lists"]["shared_train_50"]
    eval_pairs = odlists_payload["od_lists"]["shared_eval_50"]

    assert len(train_pairs) == 50
    assert len(eval_pairs) == 50
    assert len({pair[1] for pair in train_pairs}) == 2
    assert len({pair[1] for pair in eval_pairs}) == 2
    assert {pair[1] for pair in train_pairs}.isdisjoint({pair[1] for pair in eval_pairs})


def test_ctd_and_segac_sample_defaults_share_same_sioux_contract() -> None:
    ctd_scenario = json.loads((REPO_ROOT / "CTD_R/configs/legacy/scenarios/sioux_falls_smoke.json").read_text(encoding="utf-8"))
    ctd_preset = json.loads((REPO_ROOT / "CTD_R/configs/legacy/presets/sioux_default.json").read_text(encoding="utf-8"))
    segac_single = yaml.safe_load((REPO_ROOT / "SEGAC_R/configs/legacy/scenarios/sioux_single_smoke.yaml").read_text(encoding="utf-8"))
    segac_batch = yaml.safe_load((REPO_ROOT / "SEGAC_R/configs/scenarios/sioux_shared_benchmark_batch.yaml").read_text(encoding="utf-8"))
    segac_single_preset = yaml.safe_load(
        (REPO_ROOT / "SEGAC_R/configs/legacy/presets/segac_single_smoke.yaml").read_text(encoding="utf-8")
    )

    assert ctd_scenario["network_path"] == "../../../../data/datasets/siouxfalls/edges.csv"
    assert ctd_scenario["trips_path"] == "../../../../data/datasets/siouxfalls/demand.csv"
    assert ctd_scenario["od_mode"] == "single"
    assert ctd_scenario["train_ods_ref"] == "shared_smoke"
    assert ctd_scenario["eval_ods_ref"] == "shared_smoke"
    assert ctd_scenario["max_steps"] == 24
    assert "nu" not in ctd_scenario
    assert ctd_preset["comparison_eval"]["enabled"] is True
    assert ctd_preset["comparison_eval"]["budget_alpha"] == 1.05

    assert segac_single["dataset"]["csv_path"] == "data/datasets/siouxfalls/edges.csv"
    assert segac_single["od_mode"] == "single"
    assert segac_single["train_ods_ref"] == "shared_smoke"
    assert segac_single["eval_ods_ref"] == "shared_smoke"
    assert segac_single["dataset"]["max_steps"] == 24
    assert "ods" not in segac_single

    assert segac_batch["dataset"]["csv_path"] == "data/datasets/siouxfalls/edges.csv"
    assert segac_batch["od_mode"] == "multi"
    assert segac_batch["train_ods_ref"] == "shared_train_10"
    assert segac_batch["eval_ods_ref"] == "shared_eval_10"
    assert segac_batch["dataset"]["max_steps"] == 24
    assert "ods" not in segac_batch
    assert segac_single_preset["budget"]["alpha"] == 1.05


def test_data_adapter_mapping_lists_project_contracts() -> None:
    adapter_text = (REPO_ROOT / "data/registry/adapter_mapping.yaml").read_text(encoding="utf-8")
    assert "DDP_R:" in adapter_text
    assert "GP3_R:" in adapter_text
    assert "CTD_R:" in adapter_text
    assert "SEGAC_R:" in adapter_text
    assert "FMA_R:" in adapter_text
    assert "GP4_R:" in adapter_text
    assert "GE_DDRL_R:" in adapter_text


def test_ge_ddrl_reference_assets_exist() -> None:
    expected_paths = [
        "GE_DDRL/README.md",
        "GE_DDRL/main.py",
        "GE_DDRL/Env.py",
        "GE_DDRL/GE.py",
        "GE_DDRL/FQF.py",
        "GE_DDRL/func_new.py",
        "GE_DDRL/Maps/SiouxFalls/SiouxFalls_network.xlsx",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing GE_DDRL reference asset: {target_path}"


def test_ge_ddrl_replication_docs_exist() -> None:
    expected_docs = [
        "GE_DDRL_R/README.md",
        "GE_DDRL_R/PLAN.md",
        "GE_DDRL_R/configs/README.md",
        "GE_DDRL_R/scripts/README.md",
        "GE_DDRL_R/artifacts/README.md",
        "GE_DDRL_R/artifacts/official/README.md",
        "GE_DDRL_R/artifacts/tuning/README.md",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing GE_DDRL_R doc: {target_path}"


def test_ge_ddrl_python_scaffold_exists() -> None:
    expected_paths = [
        "GE_DDRL_R/pyproject.toml",
        "GE_DDRL_R/requirements.txt",
        "GE_DDRL_R/scripts/run_single.py",
        "GE_DDRL_R/scripts/run_batch.py",
        "GE_DDRL_R/scripts/run_matrix.py",
        "GE_DDRL_R/src/ge_ddrl_r/__init__.py",
        "GE_DDRL_R/src/ge_ddrl_r/paper_inventory.py",
        "GE_DDRL_R/src/ge_ddrl_r/algo/__init__.py",
        "GE_DDRL_R/src/ge_ddrl_r/algo/agent.py",
        "GE_DDRL_R/src/ge_ddrl_r/algo/embedding.py",
        "GE_DDRL_R/src/ge_ddrl_r/algo/env.py",
        "GE_DDRL_R/src/ge_ddrl_r/algo/fqf_models.py",
        "GE_DDRL_R/src/ge_ddrl_r/algo/training_core.py",
        "GE_DDRL_R/src/ge_ddrl_r/eval/__init__.py",
        "GE_DDRL_R/src/ge_ddrl_r/eval/io.py",
        "GE_DDRL_R/src/ge_ddrl_r/app/__init__.py",
        "GE_DDRL_R/src/ge_ddrl_r/app/config.py",
        "GE_DDRL_R/src/ge_ddrl_r/app/runlog.py",
        "GE_DDRL_R/src/ge_ddrl_r/app/runner.py",
        "GE_DDRL_R/configs/legacy/scenarios/sioux_shared_smoke.yaml",
        "GE_DDRL_R/configs/scenarios/sioux_shared_benchmark_batch.yaml",
        "GE_DDRL_R/configs/legacy/presets/ge_ddrl_shared_default.yaml",
        "GE_DDRL_R/configs/legacy/runs/sioux_shared_smoke.yaml",
        "GE_DDRL_R/configs/runs/sioux_shared_benchmark_batch.yaml",
        "GE_DDRL_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml",
        "GE_DDRL_R/tests/test_phase0_scaffold.py",
    ]
    for relative_path in expected_paths:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing GE_DDRL_R scaffold file: {target_path}"


def test_ge_ddrl_artifact_directories_exist() -> None:
    expected_dirs = [
        "GE_DDRL_R/artifacts/official",
        "GE_DDRL_R/artifacts/tuning",
        "GE_DDRL_R/artifacts/logs",
    ]
    for relative_path in expected_dirs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_dir(), f"missing GE_DDRL_R artifact directory: {target_path}"


def test_segac_replication_docs_exist() -> None:
    expected_docs = [
        "SEGAC_R/README.md",
        "SEGAC_R/PLAN.md",
        "SEGAC_R/pyproject.toml",
        "SEGAC_R/configs/legacy/scenarios/sioux_single_smoke.yaml",
        "SEGAC_R/configs/legacy/scenarios/sioux_batch_smoke.yaml",
        "SEGAC_R/configs/scenarios/sioux_shared_benchmark_batch.yaml",
        "SEGAC_R/configs/legacy/presets/segac_single_smoke.yaml",
        "SEGAC_R/configs/presets/segac_shared_benchmark_batch_cpu.yaml",
        "SEGAC_R/configs/legacy/runs/sioux_single_smoke.yaml",
        "SEGAC_R/configs/legacy/presets/segac_batch_smoke.yaml",
        "SEGAC_R/configs/legacy/runs/sioux_batch_smoke.yaml",
        "SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml",
        "SEGAC_R/configs/legacy/runs/template_matrix_smoke.yaml",
        "SEGAC_R/scripts/run_single.py",
        "SEGAC_R/scripts/run_batch.py",
        "SEGAC_R/scripts/run_matrix.py",
        "SEGAC_R/src/segac_r/__init__.py",
        "SEGAC_R/src/segac_r/paper_inventory.py",
        "SEGAC_R/src/segac_r/algo/__init__.py",
        "SEGAC_R/src/segac_r/algo/segac_trainer.py",
        "SEGAC_R/src/segac_r/eval/__init__.py",
        "SEGAC_R/src/segac_r/eval/env.py",
        "SEGAC_R/src/segac_r/eval/map_info.py",
        "SEGAC_R/src/segac_r/eval/models.py",
        "SEGAC_R/src/segac_r/app/__init__.py",
        "SEGAC_R/src/segac_r/app/config.py",
        "SEGAC_R/src/segac_r/app/runlog.py",
        "SEGAC_R/src/segac_r/app/runner.py",
        "SEGAC_R/src/segac_r/app/experiment.py",
        "SEGAC_R/tests/test_template_entrypoints.py",
    ]
    for relative_path in expected_docs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_file(), f"missing SEGAC_R asset: {target_path}"


def test_segac_artifact_directories_exist() -> None:
    expected_dirs = [
        "SEGAC_R/artifacts/official",
        "SEGAC_R/artifacts/tuning",
        "SEGAC_R/artifacts/logs",
    ]
    for relative_path in expected_dirs:
        target_path = REPO_ROOT / relative_path
        assert target_path.is_dir(), f"missing SEGAC_R artifact directory: {target_path}"


def test_change_logs_record_ddp_setup() -> None:
    change_logs_text = (REPO_ROOT / "CHANGE_LOGS.md").read_text(encoding="utf-8")
    assert "DDP_R" in change_logs_text


def test_change_logs_record_ctd_setup() -> None:
    change_logs_text = (REPO_ROOT / "CHANGE_LOGS.md").read_text(encoding="utf-8")
    assert "CTD/" in change_logs_text
    assert "CTD_R" in change_logs_text


def test_change_logs_record_fma_setup() -> None:
    change_logs_text = (REPO_ROOT / "CHANGE_LOGS.md").read_text(encoding="utf-8")
    assert "FMA_R" in change_logs_text


def test_change_logs_record_segac_setup() -> None:
    change_logs_text = (REPO_ROOT / "CHANGE_LOGS.md").read_text(encoding="utf-8")
    assert "SEGAC_R" in change_logs_text


def test_change_logs_record_gp3_setup() -> None:
    change_logs_text = (REPO_ROOT / "CHANGE_LOGS.md").read_text(encoding="utf-8")
    assert "GP3/" in change_logs_text
    assert "GP3_R" in change_logs_text


def test_change_logs_record_ge_ddrl_setup() -> None:
    change_logs_text = (REPO_ROOT / "CHANGE_LOGS.md").read_text(encoding="utf-8")
    assert "GE_DDRL/" in change_logs_text
    assert "GE_DDRL_R" in change_logs_text
