import json
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from gp3_r.app.config import CheckpointConfig, OutputConfig, ResumeConfig
from gp3_r.app.runlog import annotate_runtime_summary, create_runtime_session


def test_runtime_session_writes_text_log_event_log_and_checkpoint() -> None:
    output = OutputConfig(
        log_dir=PROJECT_ROOT / "artifacts" / "logs",
        event_log_dir=PROJECT_ROOT / "artifacts" / "logs",
        ckpt_dir=PROJECT_ROOT / "artifacts" / "checkpoints" / "test_runlog",
        log_name_pattern="{name_token}_{mode}_{ts}.log",
        event_name_pattern="{name_token}_{mode}_{ts}.jsonl",
        ckpt_name_pattern="{name_token}_{mode}_{ts}_iter_{iteration}_{tag}.ckpt.json",
    )
    checkpoint = CheckpointConfig(enabled=True, every_iterations=1, save_latest=True, save_best=True)
    resume = ResumeConfig(enabled=False, checkpoint_dir=None)

    with create_runtime_session(
        mode="single",
        run_name="runlog_smoke",
        scenario_name="simple_parallel_smoke",
        output=output,
        checkpoint=checkpoint,
        resume=resume,
        name_token="runlog_smoke",
    ) as session:
        session.logger.log("run_start", origin=1, destination=2)
        checkpoint_path = session.checkpoint_payload(
            name_token="runlog_smoke",
            snapshot={
                "iteration_count": 1,
                "best_objective": 3.0,
                "t_min": 1.0,
                "t_max": 3.0,
                "lower_bound_history": [1.0],
                "upper_bound_history": [3.0],
                "gap_history": [0.5],
                "best_path_edge_ids": [0, 1],
                "let_path_edge_ids": [0, 1],
                "variance_path_edge_ids": [0, 1],
                "qp_fallback_count": 0,
                "variance_fallback_used": False,
            },
            run_identity={
                "run_name": "runlog_smoke",
                "scenario_name": "simple_parallel_smoke",
                "origin": 1,
                "destination": 2,
                "zeta": 1.0,
                "solver_backend": "osqp",
                "dataset_kind": "simple_parallel",
                "dataset_options": {"edge_count": 50},
                "source_alignment_mode": "matlab_public_smoke",
                "source_map_id": None,
                "source_dataset_name": None,
            },
        )
        summary = {}
        annotate_runtime_summary(summary, session)

    assert Path(summary["runtime"]["log_path"]).is_file()
    assert Path(summary["runtime"]["event_log_path"]).is_file()
    assert checkpoint_path.is_file()

    event_lines = Path(summary["runtime"]["event_log_path"]).read_text(encoding="utf-8").splitlines()
    records = [json.loads(line) for line in event_lines]
    assert records[0]["event"] == "run_start"
    assert any(record["event"] == "checkpoint_saved" for record in records)
