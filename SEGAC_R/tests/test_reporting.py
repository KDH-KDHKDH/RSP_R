import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import pytest

from utils.reporting import (
    curve_tail,
    format_ods,
    kv_line,
    mean_score,
    pair_summary,
    score_summary_line,
)


def test_kv_line_formats_flat_fields():
    line = kv_line("setup", mode="off-policy", device="cpu", lr=0.001)
    assert line == "[setup] mode=off-policy | device=cpu | lr=0.0010"


def test_score_summary_line_contains_stats():
    line = score_summary_line("eval", [0.0, 1.0, 1.0], od="1->24")
    assert "[eval]" in line
    assert "od=1->24" in line
    assert "n=3" in line
    assert "mean=0.6667" in line


def test_format_ods_and_curve_tail_are_compact():
    assert format_ods([[1, 24], [24, 1]]) == "[1->24, 24->1]"
    assert curve_tail([0.1, 0.2, 0.3], tail=2) == "[0.2000, 0.3000]"


def test_pair_summary_and_mean_score_are_compact():
    assert pair_summary([(1.0, 0.2), (1.05, 0.33)]) == "[1.000:0.200, 1.050:0.330]"
    assert mean_score([0.0, 1.0, 1.0]) == pytest.approx(2.0 / 3.0)
