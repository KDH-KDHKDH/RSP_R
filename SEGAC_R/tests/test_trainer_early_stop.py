import os
import sys

import pytest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from algo.segac_trainer import EarlyStopController, GeneralizedAC
from utils.env_sota import Env
from utils.map_info import MapInfo
from utils.torch_utils import set_seed


def _make_env(origin: int = 1, destination: int = 24, max_steps: int = 20) -> Env:
    map_info = MapInfo(os.path.join(ROOT_DIR, "maps", "sioux_network.csv"), is_multi=True)
    return Env(map_info=map_info, origin=origin, destination=destination, max_steps=max_steps)


def test_train_stops_early_from_monitored_metric():
    set_seed(0, deterministic=False)

    trainer = GeneralizedAC(
        env=_make_env(),
        time_budget=40.0,
        buffer_size=4,
        lr=1e-2,
        mode="let-ac",
        with_critic=False,
    )
    monitor = EarlyStopController(enabled=True, patience=2, min_delta=0.0, warmup_steps=0)
    metric_stream = iter([0.40, 0.41, 0.40, 0.39, 0.38])
    best_updates = []

    def eval_fn(step: int) -> float:
        return float(next(metric_stream))

    def on_best(step: int, metric: float) -> None:
        best_updates.append((int(step), float(metric)))

    train_out = trainer.train(
        num_train=8,
        collect_batch_size=1,
        update_batch_size=1,
        with_eval=True,
        int_eval=1,
        eval_fn=eval_fn,
        early_stop=monitor,
        on_best=on_best,
    )

    assert train_out["stopped_early"] is True
    assert train_out["epochs_ran"] == 4
    assert train_out["best_step"] == 2
    assert train_out["best_metric"] == pytest.approx(0.41)
    assert best_updates == [(1, 0.4), (2, 0.41)]


def test_train_rejects_enabled_early_stop_without_eval_fn():
    set_seed(0, deterministic=False)

    trainer = GeneralizedAC(
        env=_make_env(),
        time_budget=40.0,
        buffer_size=4,
        lr=1e-2,
        mode="let-ac",
        with_critic=False,
    )
    monitor = EarlyStopController(enabled=True, patience=1, min_delta=0.0, warmup_steps=0)

    with pytest.raises(ValueError):
        trainer.train(
            num_train=1,
            collect_batch_size=1,
            update_batch_size=1,
            with_eval=True,
            int_eval=1,
            eval_fn=None,
            early_stop=monitor,
        )
