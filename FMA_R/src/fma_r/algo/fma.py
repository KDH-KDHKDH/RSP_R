import importlib.util
import inspect
import sys
import time
from pathlib import Path
from typing import Optional

import numpy as np

from fma_r.algo.policy import run_policy_iteration_paper_like
from fma_r.eval.metrics import calculate_path_metrics
from fma_r.eval.network import _require_networkx, build_network


MAP_NAMES = {
    "Simple": 0,
    "SiouxFalls": 1,
    "Anaheim": 2,
    "Winnipeg": 3,
    "Chicago_Sketch": 4,
}


_BASELINE_MODULE_CACHE = None


def supports_upstream_baseline(map_name: str) -> bool:
    return map_name in MAP_NAMES


def _variance_path(project_root: Path, map_name: str) -> Optional[Path]:
    candidate = project_root / "Networks" / map_name / "variance.npy"
    return candidate if candidate.exists() else None


def _load_baseline_fma_module(repo_root: Path):
    global _BASELINE_MODULE_CACHE
    if _BASELINE_MODULE_CACHE is not None:
        return _BASELINE_MODULE_CACHE
    try:
        import networkx  # noqa: F401
    except ModuleNotFoundError:
        from fma_r.vendor.networkx_compat import install_networkx_compat

        install_networkx_compat()
    baseline_root = repo_root / "FMA"
    baseline_fma_path = baseline_root / "fma.py"
    if str(baseline_root) not in sys.path:
        sys.path.insert(0, str(baseline_root))
    spec = importlib.util.spec_from_file_location("fma_r_baseline_fma", baseline_fma_path)
    if spec is None or spec.loader is None:
        raise ImportError("failed to load baseline FMA module: {}".format(baseline_fma_path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _BASELINE_MODULE_CACHE = module
    return module


def build_rfma_graph(
    project_root: Path,
    map_name: str,
    kappa: float,
    network_csv_path: Path,
    variance=None,
    rng=None,
):
    variance_path = _variance_path(project_root, map_name)
    return build_network(
        csv_path=network_csv_path,
        kappa=kappa,
        variance_path=variance_path,
        variance=variance,
        randomize_variance=variance is None and variance_path is None,
        rng=rng,
    )


def run_baseline_fma(
    project_root: Path,
    map_name: str,
    origin: int,
    destination: int,
    kappa: float,
    tf: float,
    K: int,
    baseline_module=None,
    logger=None,
):
    baseline = baseline_module or _load_baseline_fma_module(project_root.parent)
    map_dir = (project_root.parent / "FMA" / "Networks").as_posix() + "/"
    map_id = MAP_NAMES[map_name]

    baseline_map = baseline.FMA_MAP()
    baseline_map.generate_real_map(map_id, map_dir, kappa)
    baseline_map.update_OD([origin, destination])

    variance_vector = np.diag(baseline_map.cov).reshape(-1)
    budget = float(tf * baseline_map.dij_cost)
    solver_kwargs = {}
    if _accepts_parameter(baseline.FMA, "emit"):
        solver_kwargs["emit"] = _logger_emit(logger)
    solver = baseline.FMA(baseline_map, budget, K, **solver_kwargs)
    prob_true, g_delay_bound, time_s, node_path0, _ = solver.policy_iteration()
    node_path = [int(node) + 1 for node in node_path0]

    return {
        "T": budget,
        "prob_true": float(prob_true),
        "g_delay_bound": float(g_delay_bound),
        "on_time_lower": float(1.0 - float(g_delay_bound)),
        "time_s": float(time_s),
        "node_path": node_path,
        "variance": variance_vector,
    }


def run_public_surrogate_baseline(
    project_root: Path,
    map_name: str,
    origin: int,
    destination: int,
    kappa: float,
    tf: float,
    network_csv_path: Path,
    variance=None,
    rng=None,
    logger=None,
):
    started = time.perf_counter()
    nx = _require_networkx()
    graph = build_rfma_graph(
        project_root=project_root,
        map_name=map_name,
        kappa=kappa,
        network_csv_path=network_csv_path,
        variance=variance,
        rng=rng,
    )
    try:
        node_path = nx.shortest_path(graph, source=origin, target=destination, weight="m1")
    except nx.NetworkXNoPath as exc:
        raise ValueError(f"failed to build public LET surrogate path for {map_name}: {origin}->{destination}") from exc
    if len(node_path) < 2:
        raise ValueError(f"failed to build public LET surrogate path for {map_name}: {origin}->{destination}")
    budget = float(
        tf * sum(float(graph[node_path[index]][node_path[index + 1]]["m1"]) for index in range(len(node_path) - 1))
    )
    metrics = calculate_path_metrics(graph, node_path, budget)
    variance_vector = np.asarray([float(edge_data["variance"]) for *_nodes, edge_data in graph.edges(data=True)], dtype=float)
    if logger is not None:
        logger.log(
            "baseline_surrogate",
            source="public_let_surrogate",
            budget=budget,
            prob_true=float(metrics["on_time_true"]),
            g_delay_bound=float(metrics["delay_bound"]),
            node_path=node_path,
        )
    return {
        "T": budget,
        "prob_true": float(metrics["on_time_true"]),
        "g_delay_bound": float(metrics["delay_bound"]),
        "on_time_lower": float(metrics["on_time_lower"]),
        "time_s": float(time.perf_counter() - started),
        "node_path": [int(node) for node in node_path],
        "variance": variance_vector,
    }


def run_rfma_reproduction(
    project_root: Path,
    map_name: str,
    origin: int,
    destination: int,
    budget: float,
    kappa: float,
    K: int,
    network_csv_path: Path,
    variance=None,
    rng=None,
    logger=None,
):
    graph = build_rfma_graph(
        project_root,
        map_name,
        kappa,
        network_csv_path=network_csv_path,
        variance=variance,
        rng=rng,
    )
    policy, metrics, time_s, node_path, profile = run_policy_iteration_paper_like(
        graph,
        origin,
        destination,
        budget,
        K=K,
        rng=rng,
        logger=logger,
    )
    return {
        "policy": policy,
        "metrics": metrics,
        "time_s": float(time_s),
        "node_path": node_path,
        "profile": profile,
    }


def run_fma(
    project_root: Path,
    map_name: str,
    origin: int,
    destination: int,
    kappa: float,
    tf: float,
    K: int,
    network_csv_path: Path,
    baseline_module=None,
    rng=None,
    logger=None,
):
    baseline = run_baseline_fma(
        project_root=project_root,
        map_name=map_name,
        origin=origin,
        destination=destination,
        kappa=kappa,
        tf=tf,
        K=K,
        baseline_module=baseline_module,
        logger=logger,
    )
    variance = baseline.pop("variance")
    reproduction = run_rfma_reproduction(
        project_root=project_root,
        map_name=map_name,
        origin=origin,
        destination=destination,
        budget=baseline["T"],
        kappa=kappa,
        K=K,
        variance=variance,
        rng=rng,
        logger=logger,
        network_csv_path=network_csv_path,
    )
    return baseline, reproduction


def _accepts_parameter(callable_obj, parameter_name: str) -> bool:
    try:
        signature = inspect.signature(callable_obj)
    except (TypeError, ValueError):
        return False
    return parameter_name in signature.parameters


def _logger_emit(logger):
    if logger is None:
        return None
    def emit(event: str, **fields: object) -> None:
        logger.log(event, **fields)

    return emit
