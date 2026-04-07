import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import pytest

from utils.runtime import checkpoint_paths, ensure_yaml_dict, parse_early_stop_config, parse_ods_config


def test_ensure_yaml_dict_rejects_non_mapping():
    with pytest.raises(ValueError):
        ensure_yaml_dict(["not", "a", "dict"], "config.yaml")


def test_parse_ods_config_requires_dict_shape():
    with pytest.raises(ValueError):
        parse_ods_config({"ods": [[1, 24]]})


def test_parse_ods_config_returns_train_and_eval_lists():
    train_ods, eval_ods = parse_ods_config(
        {"ods": {"train": [[1, 24], [3, 24]], "eval": [[24, 1]]}}
    )
    assert train_ods == [[1, 24], [3, 24]]
    assert eval_ods == [[24, 1]]


def test_checkpoint_paths_adds_best_suffix():
    last_path, best_path = checkpoint_paths("checkpoints/model.pt")
    assert last_path == "checkpoints/model.pt"
    assert best_path == "checkpoints/model_best.pt"


def test_parse_early_stop_config_returns_explicit_fields():
    early_stop = parse_early_stop_config(
        {"early_stop": {"enable": True, "patience": 3, "min_delta": 0.01, "warmup_steps": 2}}
    )
    assert early_stop == {
        "enable": True,
        "patience": 3,
        "min_delta": pytest.approx(0.01),
        "warmup_steps": 2,
    }
