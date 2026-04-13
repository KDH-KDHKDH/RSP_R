from pathlib import Path
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from fma_r.eval.metrics import calculate_path_metrics, calculate_policy_metrics
from fma_r.eval.network import _require_networkx


def test_calculate_path_metrics_matches_policy_metrics_for_deterministic_path() -> None:
    nx = _require_networkx()
    graph = nx.DiGraph()
    graph.add_edge(1, 2, m1=1.0, m2=1.4, m3=2.2, m4=4.0, variance=0.4)
    graph.add_edge(2, 4, m1=2.0, m2=4.9, m3=13.4, m4=42.0, variance=0.9)
    graph.add_edge(1, 3, m1=1.5, m2=2.0, m3=3.5, m4=7.0, variance=0.5)
    graph.add_edge(3, 4, m1=2.5, m2=6.8, m3=20.0, m4=68.0, variance=1.1)
    policy = {1: 2, 2: 4, 4: None}
    path = [1, 2, 4]
    budget = 4.25

    policy_metrics = calculate_policy_metrics(graph, policy, 1, 4, budget)
    path_metrics = calculate_path_metrics(graph, path, budget)

    assert path_metrics["delay_bound"] == pytest.approx(policy_metrics["delay_bound"])
    assert path_metrics["on_time_lower"] == pytest.approx(policy_metrics["on_time_lower"])
    assert path_metrics["on_time_true"] == pytest.approx(policy_metrics["on_time_true"])
    assert path_metrics["origin_moments"] == pytest.approx(policy_metrics["origin_moments"])
