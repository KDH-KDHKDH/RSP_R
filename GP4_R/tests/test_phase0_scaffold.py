from pathlib import Path
import shutil
import sys
import uuid

import pytest
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from gp4_r.app.config import load_matrix_config, load_run_config
from gp4_r.app.runner import run_batch, run_matrix, run_single
from gp4_r.eval.io import load_graph
from gp4_r.paper_inventory import PAPER_INVENTORY


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_gp4" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_phase0_docs_exist() -> None:
    expected_docs = [
        "README.md",
        "docs/README.md",
        "docs/project_status.md",
        "docs/review_standard.md",
        "docs/result_schema.md",
        "docs/result_audit.md",
        "docs/upstream_mapping.md",
        "configs/README.md",
        "scripts/README.md",
        "artifacts/README.md",
        "artifacts/official/README.md",
        "artifacts/tuning/README.md",
    ]
    for relative_path in expected_docs:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def test_phase0_scaffold_exists() -> None:
    expected_paths = [
        "pyproject.toml",
        "requirements.txt",
        "scripts/run_single.py",
        "scripts/run_batch.py",
        "scripts/run_matrix.py",
        "src/gp4_r/__init__.py",
        "src/gp4_r/paper_inventory.py",
        "src/gp4_r/algo/__init__.py",
        "src/gp4_r/algo/gp4.py",
        "src/gp4_r/algo/benchmarks.py",
        "src/gp4_r/eval/__init__.py",
        "src/gp4_r/eval/io.py",
        "src/gp4_r/eval/network.py",
        "src/gp4_r/eval/metrics.py",
        "src/gp4_r/app/__init__.py",
        "src/gp4_r/app/config.py",
        "src/gp4_r/app/runlog.py",
        "src/gp4_r/app/runner.py",
        "configs/scenarios/simple_smoke.yaml",
        "configs/scenarios/sioux_smoke.yaml",
        "configs/presets/gp4_smoke.yaml",
        "configs/runs/simple_smoke.yaml",
        "configs/runs/simple_batch_smoke.yaml",
        "configs/runs/sioux_smoke.yaml",
        "configs/runs/sioux_batch_smoke.yaml",
        "configs/runs/sioux_matrix_smoke.yaml",
        "configs/runs/template_matrix_smoke.yaml",
    ]
    for relative_path in expected_paths:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def test_loaders_parse_expected_defaults() -> None:
    single = load_run_config(PROJECT_ROOT / "configs/runs/simple_smoke.yaml")
    assert single["mode"] == "single"
    assert single["run_name"] == "simple_smoke"
    assert single["algorithm"] == "GP4"

    batch = load_run_config(PROJECT_ROOT / "configs/runs/simple_batch_smoke.yaml")
    assert batch["mode"] == "batch"
    assert len(batch["od_pairs"]) == 2

    matrix = load_matrix_config(PROJECT_ROOT / "configs/runs/template_matrix_smoke.yaml")
    assert matrix["mode"] == "matrix"
    assert len(matrix["run_paths"]) == 2

    sioux = load_run_config(PROJECT_ROOT / "configs/runs/sioux_smoke.yaml")
    assert sioux["map_name"] == "sioux"
    assert sioux["network_path"] == "data/datasets/siouxfalls/edges.csv"
    assert sioux["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert sioux["variance_source"] == "canonical_edge_var"

    sioux_batch = load_run_config(PROJECT_ROOT / "configs/runs/sioux_batch_smoke.yaml")
    assert sioux_batch["mode"] == "batch"
    assert len(sioux_batch["od_pairs"]) == 2


def test_runner_smoke_paths() -> None:
    single = run_single(PROJECT_ROOT / "configs/runs/simple_smoke.yaml")
    assert single["mode"] == "single"
    assert single["algorithm"] == "GP4"
    assert 0.0 <= single["on_time_arrival_probability"] <= 1.0
    assert single["selected_edge_id"] in {0, 3}
    assert len(single["selected_path_edge_ids"]) >= 1
    assert single["evaluation_contract"] == "upstream_aligned_proactive_sampling_with_plm_surrogate_backbone"
    assert single["time_contract"] == "offline_equals_total_phase1_single"
    assert single["graph_name"] == "simple"
    assert single["variance_source"] == "simple_fixed"

    batch = run_batch(PROJECT_ROOT / "configs/runs/simple_batch_smoke.yaml")
    assert batch["mode"] == "batch"
    assert batch["record_count"] == 2

    matrix = run_matrix(PROJECT_ROOT / "configs/runs/template_matrix_smoke.yaml")
    assert matrix["mode"] == "matrix"
    assert matrix["row_count"] == 2

    sioux = run_single(PROJECT_ROOT / "configs/runs/sioux_smoke.yaml")
    assert sioux["graph_name"] == "sioux"
    assert sioux["variance_source"] == "canonical_edge_var"
    assert sioux["graph_variance_source"] == "canonical_edge_var"
    assert 0.0 <= sioux["on_time_arrival_probability"] <= 1.0

    sioux_batch = run_batch(PROJECT_ROOT / "configs/runs/sioux_batch_smoke.yaml")
    assert sioux_batch["mode"] == "batch"
    assert sioux_batch["record_count"] == 2
    assert 0.0 <= sioux_batch["summary"]["mean_metric_value"] <= 1.0

    sioux_matrix = run_matrix(PROJECT_ROOT / "configs/runs/sioux_matrix_smoke.yaml")
    assert sioux_matrix["mode"] == "matrix"
    assert sioux_matrix["row_count"] == 2


def test_batch_respects_result_path_pattern() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "batch_pattern.yaml"
        pattern_dir = (tmp_path / "outputs").as_posix()
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "batch_pattern",
                    "mode": "batch",
                    "scenario": "simple_smoke.yaml",
                    "preset": "gp4_smoke.yaml",
                    "od_pairs": [[1, 3], [2, 3]],
                    "output": {
                        "batch_result_path": f"{pattern_dir}/batch.json",
                        "result_path_pattern": f"{pattern_dir}/od_{{idx}}_{{origin}}_{{destination}}.json",
                    },
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )

        result = run_batch(run_path)
        assert result["record_count"] == 2
        assert (tmp_path / "outputs" / "batch.json").is_file()
        assert (tmp_path / "outputs" / "od_0_1_3.json").is_file()
        assert (tmp_path / "outputs" / "od_1_2_3.json").is_file()
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_batch_default_single_result_paths_are_unique() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "batch_default_paths.yaml"
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "batch_default_paths",
                    "mode": "batch",
                    "scenario": "simple_smoke.yaml",
                    "preset": "gp4_smoke.yaml",
                    "od_pairs": [[1, 3], [2, 3]],
                    "output": {
                        "batch_result_path": (tmp_path / "outputs" / "batch.json").as_posix(),
                    },
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )

        result = run_batch(run_path)
        assert result["record_count"] == 2
        single_paths = [Path(str(row["result_path"])) for row in result["records"]]
        assert len({path.as_posix() for path in single_paths}) == 2
        for path in single_paths:
            assert path.is_file()
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_batch_result_path_collision_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "batch_collision.yaml"
        out_dir = tmp_path / "outputs"
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "batch_collision",
                    "mode": "batch",
                    "scenario": "simple_smoke.yaml",
                    "preset": "gp4_smoke.yaml",
                    "od_pairs": [[1, 3], [2, 3]],
                    "output": {
                        "batch_result_path": (out_dir / "batch.json").as_posix(),
                        "result_path_pattern": (out_dir / "same.json").as_posix(),
                    },
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="batch result path collision detected"):
            run_batch(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_sioux_duplicate_variance_rows_fail_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        fake_csv = tmp_path / "dup_variance.csv"
        fake_csv.write_text(
            "\n".join(
                [
                    "From,To,Var",
                    "1,2,2.1",
                    "1,2,2.2",
                ]
            ),
            encoding="utf-8",
        )
        from gp4_r.eval.io import _load_variance_from_csv

        with pytest.raises(ValueError, match="duplicate variance row found"):
            _load_variance_from_csv(fake_csv)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_sioux_root_canonical_loader_uses_tracked_edges() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/runs/sioux_smoke.yaml")
    graph = load_graph(config)

    assert graph.graph_name == "sioux"
    assert graph.variance_source == "canonical_edge_var"
    assert len(graph.edges) == 76
    assert graph.edges[0].edge_id == 0
    assert graph.edges[0].src == 1
    assert graph.edges[0].dst == 2
    assert graph.edges[0].mean == pytest.approx(6.0)
    assert graph.edges[0].var == pytest.approx(1e-6)


def test_invalid_zeta_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "invalid_zeta.yaml"
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "invalid_zeta",
                    "mode": "single",
                    "scenario": "simple_smoke.yaml",
                    "preset": "gp4_smoke.yaml",
                    "zeta": 0,
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="zeta must be > 0"):
            load_run_config(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_invalid_sampling_count_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "invalid_sampling.yaml"
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "invalid_sampling",
                    "mode": "single",
                    "scenario": "simple_smoke.yaml",
                    "preset": "gp4_smoke.yaml",
                    "sampling_count": 0,
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="sampling_count must be >= 1"):
            load_run_config(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_invalid_batch_od_pairs_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "invalid_batch_od.yaml"
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "invalid_batch_od",
                    "mode": "batch",
                    "scenario": "simple_smoke.yaml",
                    "preset": "gp4_smoke.yaml",
                    "od_pairs": [[1], [2, 3, 4]],
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="od_pairs\\[0\\] must contain exactly 2 items"):
            load_run_config(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_paper_inventory_freezes_current_boundary() -> None:
    assert PAPER_INVENTORY["baseline_repo"] == "GP4"
    assert PAPER_INVENTORY["replication_repo"] == "GP4_R"
    assert PAPER_INVENTORY["upstream_commit"] == "cf7126dbf439f2eda05ac3808f546936d49676d7"
    assert PAPER_INVENTORY["current_rating"] == "Upstream Alignment In Progress"
    assert "src/gp4_r/algo/gp4.py" in PAPER_INVENTORY["replication_modules"]
