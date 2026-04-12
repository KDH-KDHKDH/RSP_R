from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
for path in [SRC_ROOT, PROJECT_ROOT]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


from segac_r.algo.segac_trainer import EarlyStopController, GeneralizedAC


class DummyTrainer:
    def __init__(self) -> None:
        self.clear_buffer_end = False
        self.eval_calls: list[int] = []
        self.logged_steps: list[str] = []

    def collect(self, batch_size: int = 100, use_teacher: bool = False):
        return [1.0]

    def update(self, batch_size: int = 100):
        return 0.1, 0.2

    def eval(self, num_eval: int, epi_size: int, tag: str = "eval"):
        self.eval_calls.append(len(self.eval_calls) + 1)
        return [1.0]

    def _log(self, event: str, **fields):
        if event == "train":
            self.logged_steps.append(str(fields["step"]))


def test_train_uses_step_based_eval_interval() -> None:
    trainer = DummyTrainer()
    result = GeneralizedAC.train(
        trainer,
        num_train=5,
        collect_batch_size=1,
        update_batch_size=1,
        with_eval=True,
        int_eval=2,
    )

    assert result["epochs_ran"] == 5
    assert len(result["eval_metrics"]) == 2
    assert trainer.eval_calls == [1, 2]
    assert trainer.logged_steps == ["2/5", "4/5"]


def test_early_stop_controller_stops_after_patience_exhausted() -> None:
    monitor = EarlyStopController(enabled=True, patience=2, min_delta=0.0, warmup_steps=0)

    assert monitor.update(1, 0.5) == (True, False)
    assert monitor.update(2, 0.4) == (False, False)
    assert monitor.update(3, 0.4) == (False, True)
