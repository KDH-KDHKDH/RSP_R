from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
import osqp
from osqp.interface import OSQPException
from scipy import sparse

from gp3_r.eval.network import NetworkData, PathMetrics, edge_vector_array, enumerate_simple_paths, path_metrics_from_edge_ids, shortest_path, shortest_path_between


@dataclass(frozen=True)
class Gp3StepResult:
    path: PathMetrics
    used_fallback: bool
    recovered_path_count: int


@dataclass(frozen=True)
class VariancePathResult:
    path: PathMetrics
    used_fallback: bool


@dataclass(frozen=True)
class SolverRuntime:
    requested_backend: str
    resolved_backend: str
    requested_device: str
    resolved_device: str
    osqp_algebra: str


def run_gp3(
    network: NetworkData,
    zeta: float,
    gap_tolerance: float,
    max_iterations: int,
    solver_backend: str = "osqp",
    progress_callback: Optional[Callable[[Dict[str, object]], None]] = None,
    initial_state: Optional[Dict[str, object]] = None,
) -> Dict[str, object]:
    if solver_backend not in {"osqp", "cuosqp"}:
        raise ValueError("unsupported solver_backend: %s" % solver_backend)
    solver_runtime = _resolve_solver_runtime(solver_backend)

    mean_vector = network.mu.reshape(-1, 1)
    covariance = np.asarray(network.cov, dtype=float)
    h_matrix = (zeta ** 2) * covariance - mean_vector.dot(mean_vector.T)
    lambda_min = float(np.min(np.linalg.eigvalsh(h_matrix)))
    q_matrix = h_matrix - (lambda_min - 1.0) * np.eye(network.link_count)
    status = "converged"

    if initial_state is None:
        let_path = shortest_path(network, zeta=zeta)
        if progress_callback is not None:
            progress_callback(_initial_snapshot(event="let_ready", path=let_path, zeta=zeta))
        variance_result = _solve_simple_path_least_variance(network=network, solver_runtime=solver_runtime, fallback_path=let_path)
        variance_path = variance_result.path
        if progress_callback is not None:
            progress_callback(
                {
                    "event": "variance_path_ready",
                    "zeta": zeta,
                    "variance_path_edge_ids": list(variance_path.edge_ids),
                    "variance_path_objective": variance_path.objective_value,
                    "variance_path_std": variance_path.std_cost,
                    "used_fallback": variance_result.used_fallback,
                }
            )
        t_min = float(let_path.mean_cost + zeta * variance_path.std_cost)
        t_max = float(let_path.objective_value)
        lower_bound_history = [t_min]
        upper_bound_history = [t_max]
        gap_history = [_relative_gap(t_max=t_max, t_min=t_min)]
        best_path = let_path
        qp_fallback_count = 0
        iteration_count = 0
        variance_fallback_used = variance_result.used_fallback
        start_iteration = 1
    else:
        let_path = path_metrics_from_edge_ids(network, tuple(int(edge_id) for edge_id in initial_state["let_path_edge_ids"]), zeta=zeta)
        variance_path = path_metrics_from_edge_ids(
            network,
            tuple(int(edge_id) for edge_id in initial_state["variance_path_edge_ids"]),
            zeta=zeta,
        )
        best_path = path_metrics_from_edge_ids(network, tuple(int(edge_id) for edge_id in initial_state["best_path_edge_ids"]), zeta=zeta)
        t_min = float(initial_state["t_min"])
        t_max = float(initial_state["t_max"])
        lower_bound_history = [float(value) for value in initial_state["lower_bound_history"]]
        upper_bound_history = [float(value) for value in initial_state["upper_bound_history"]]
        gap_history = [float(value) for value in initial_state["gap_history"]]
        qp_fallback_count = int(initial_state["qp_fallback_count"])
        iteration_count = int(initial_state["iteration_count"])
        variance_fallback_used = bool(initial_state.get("variance_fallback_used", False))
        start_iteration = iteration_count + 1

    for iteration_index in range(start_iteration, max_iterations + 1):
        current_gap = _relative_gap(t_max=t_max, t_min=t_min)
        if current_gap <= gap_tolerance:
            break
        iteration_count = iteration_index
        candidate_t = (t_min + t_max) / 2.0
        linear_term = 2.0 * candidate_t * mean_vector + (lambda_min - 1.0) * np.ones((network.link_count, 1))
        step_result = _solve_rsp_path(
            network=network,
            q_matrix=q_matrix,
            linear_term=linear_term.reshape(-1),
            travel_budget=candidate_t,
            fallback_path=best_path,
            zeta=zeta,
            solver_runtime=solver_runtime,
        )
        if step_result.used_fallback:
            qp_fallback_count += 1
        candidate_path = step_result.path
        candidate_objective = candidate_path.objective_value

        if candidate_objective < t_max:
            t_max = candidate_objective
            best_path = candidate_path
        if candidate_objective < t_min:
            t_min = candidate_objective
        elif candidate_objective < candidate_t:
            t_max = candidate_objective
            best_path = candidate_path
        else:
            t_min = candidate_t

        lower_bound_history.append(float(t_min))
        upper_bound_history.append(float(t_max))
        gap_history.append(_relative_gap(t_max=t_max, t_min=t_min))
        if progress_callback is not None:
            progress_callback(
                {
                    "event": "iteration",
                    "zeta": zeta,
                    "iteration_count": iteration_count,
                    "candidate_t": float(candidate_t),
                    "t_min": float(t_min),
                    "t_max": float(t_max),
                    "current_gap": float(gap_history[-1]),
                    "best_objective": float(best_path.objective_value),
                    "best_path_edge_ids": list(best_path.edge_ids),
                    "let_path_edge_ids": list(let_path.edge_ids),
                    "variance_path_edge_ids": list(variance_path.edge_ids),
                    "qp_fallback_count": int(qp_fallback_count),
                    "used_fallback": bool(step_result.used_fallback),
                    "recovered_path_count": int(step_result.recovered_path_count),
                    "exact_fallback_enabled": bool(network.exact_fallback_allowed),
                    "exact_fallback_used": bool(qp_fallback_count or variance_fallback_used),
                    "lower_bound_history": [float(value) for value in lower_bound_history],
                    "upper_bound_history": [float(value) for value in upper_bound_history],
                    "gap_history": [float(value) for value in gap_history],
                    "variance_fallback_used": bool(variance_fallback_used),
                }
            )
    else:
        status = "max_iterations_reached"
        iteration_count = max_iterations

    relative_gap = _relative_gap(t_max=t_max, t_min=t_min)
    if relative_gap <= gap_tolerance:
        status = "converged"
    exact_fallback_used = bool(qp_fallback_count or variance_fallback_used)
    if progress_callback is not None:
        progress_callback(
            {
                "event": "terminal",
                "zeta": zeta,
                "status": status,
                "iteration_count": iteration_count,
                "final_gap": relative_gap,
                "relative_gap": relative_gap,
                "t_min": float(t_min),
                "t_max": float(t_max),
                "best_objective": best_path.objective_value,
                "best_path_edge_ids": list(best_path.edge_ids),
                "exact_fallback_enabled": network.exact_fallback_allowed,
                "exact_fallback_used": exact_fallback_used,
            }
        )

    return {
        "path": best_path,
        "let_path": let_path,
        "variance_path": variance_path,
        "iteration_count": iteration_count,
        "relative_gap": relative_gap,
        "final_gap": relative_gap,
        "lower_bound_history": lower_bound_history,
        "upper_bound_history": upper_bound_history,
        "gap_history": gap_history,
        "qp_fallback_count": qp_fallback_count,
        "solver_backend": solver_backend,
        "solver_backend_resolved": solver_runtime.resolved_backend,
        "requested_device": solver_runtime.requested_device,
        "resolved_device": solver_runtime.resolved_device,
        "status": status,
        "gap_tolerance": gap_tolerance,
        "max_iterations": max_iterations,
        "t_min": float(t_min),
        "t_max": float(t_max),
        "exact_fallback_enabled": network.exact_fallback_allowed,
        "exact_fallback_used": exact_fallback_used,
        "fallback_policy": "exact_small_graph" if network.exact_fallback_allowed else "previous_path_only",
        "variance_fallback_used": variance_fallback_used,
    }


def _initial_snapshot(*, event: str, path: PathMetrics, zeta: float) -> Dict[str, object]:
    return {
        "event": event,
        "zeta": zeta,
        "path_edge_ids": list(path.edge_ids),
        "path_node_ids": [node_id + 1 for node_id in path.node_ids],
        "path_objective": path.objective_value,
        "path_mean_cost": path.mean_cost,
        "path_std_cost": path.std_cost,
    }


def _solve_simple_path_least_variance(network: NetworkData, solver_runtime: SolverRuntime, fallback_path: PathMetrics) -> VariancePathResult:
    relaxed_solution = _solve_box_qp(
        p_matrix=2.0 * network.cov,
        q_vector=np.zeros(network.link_count, dtype=float),
        network=network,
        mean_budget=None,
        osqp_algebra=solver_runtime.osqp_algebra,
    )
    if relaxed_solution is None:
        if not network.exact_fallback_allowed:
            return VariancePathResult(path=fallback_path, used_fallback=True)
        return VariancePathResult(path=fallback_path, used_fallback=True)
    try:
        candidate_paths = _decompose_relaxed_solution(network=network, relaxed_solution=relaxed_solution)
    except RuntimeError:
        candidate_paths = []
    if not candidate_paths:
        if not network.exact_fallback_allowed:
            return VariancePathResult(path=fallback_path, used_fallback=True)
        return VariancePathResult(path=_exact_min_variance_path(network=network, fallback_path=fallback_path), used_fallback=True)
    return VariancePathResult(path=min(candidate_paths, key=lambda item: item.std_cost), used_fallback=False)


def _solve_rsp_path(
    network: NetworkData,
    q_matrix: np.ndarray,
    linear_term: np.ndarray,
    travel_budget: float,
    fallback_path: PathMetrics,
    zeta: float,
    solver_runtime: SolverRuntime,
) -> Gp3StepResult:
    relaxed_solution = _solve_box_qp(
        p_matrix=2.0 * q_matrix,
        q_vector=linear_term,
        network=network,
        mean_budget=travel_budget,
        osqp_algebra=solver_runtime.osqp_algebra,
    )
    if relaxed_solution is None:
        if not network.exact_fallback_allowed:
            return Gp3StepResult(path=fallback_path, used_fallback=True, recovered_path_count=0)
        exact_path = _exact_rsp_path(network=network, q_matrix=q_matrix, linear_term=linear_term, travel_budget=travel_budget, zeta=zeta, fallback_path=fallback_path)
        return Gp3StepResult(path=exact_path, used_fallback=True, recovered_path_count=0)

    try:
        candidate_paths = _decompose_relaxed_solution(network=network, relaxed_solution=relaxed_solution)
    except RuntimeError:
        candidate_paths = []
    if not candidate_paths:
        if not network.exact_fallback_allowed:
            return Gp3StepResult(path=fallback_path, used_fallback=True, recovered_path_count=0)
        exact_path = _exact_rsp_path(network=network, q_matrix=q_matrix, linear_term=linear_term, travel_budget=travel_budget, zeta=zeta, fallback_path=fallback_path)
        return Gp3StepResult(path=exact_path, used_fallback=True, recovered_path_count=0)

    objective_values: List[Tuple[float, PathMetrics]] = []
    for candidate_path in candidate_paths:
        candidate_vector = edge_vector_array(candidate_path)
        mean_cost = float(np.dot(network.mu, candidate_vector))
        if mean_cost > travel_budget + 1e-8:
            continue
        qp_value = float(candidate_vector.dot(q_matrix).dot(candidate_vector) + np.dot(candidate_vector, linear_term))
        objective_values.append((qp_value, path_metrics_from_edge_ids(network, candidate_path.edge_ids, zeta=zeta)))

    if not objective_values:
        if not network.exact_fallback_allowed:
            return Gp3StepResult(path=fallback_path, used_fallback=True, recovered_path_count=len(candidate_paths))
        exact_path = _exact_rsp_path(network=network, q_matrix=q_matrix, linear_term=linear_term, travel_budget=travel_budget, zeta=zeta, fallback_path=fallback_path)
        return Gp3StepResult(path=exact_path, used_fallback=True, recovered_path_count=len(candidate_paths))

    _, best_candidate = min(objective_values, key=lambda item: item[0])
    return Gp3StepResult(path=best_candidate, used_fallback=False, recovered_path_count=len(candidate_paths))


def _solve_box_qp(
    p_matrix: np.ndarray,
    q_vector: np.ndarray,
    network: NetworkData,
    mean_budget: Optional[float],
    osqp_algebra: str,
) -> Optional[np.ndarray]:
    equality_matrix = sparse.csc_matrix(network.incidence_matrix)
    equality_rhs = _od_balance_vector(network)
    block_rows = [equality_matrix]
    lower_bounds = [equality_rhs]
    upper_bounds = [equality_rhs]
    if mean_budget is not None:
        block_rows.append(sparse.csc_matrix(network.mu.reshape(1, -1)))
        lower_bounds.append(np.asarray([-np.inf], dtype=float))
        upper_bounds.append(np.asarray([mean_budget], dtype=float))

    identity = sparse.eye(network.link_count, format="csc")
    block_rows.append(identity)
    lower_bounds.append(np.zeros(network.link_count, dtype=float))
    upper_bounds.append(np.ones(network.link_count, dtype=float))

    solver = osqp.OSQP(algebra=osqp_algebra)
    solver.setup(
        P=sparse.triu(sparse.csc_matrix(_symmetrize(p_matrix)), format="csc"),
        q=np.asarray(q_vector, dtype=float).reshape(-1),
        A=sparse.vstack(block_rows, format="csc"),
        l=np.concatenate(lower_bounds),
        u=np.concatenate(upper_bounds),
        verbose=False,
    )
    results = solver.solve()
    if results.x is None:
        return None
    status = str(results.info.status or "").strip().lower()
    if status not in {"solved", "solved inaccurate"}:
        return None
    return np.asarray(results.x, dtype=float).reshape(-1)


def _resolve_osqp_algebra(solver_backend: str) -> str:
    return _resolve_solver_runtime(solver_backend).osqp_algebra


def _resolve_solver_runtime(solver_backend: str) -> SolverRuntime:
    if solver_backend == "osqp":
        return SolverRuntime(
            requested_backend="osqp",
            resolved_backend="osqp",
            requested_device="cpu",
            resolved_device="cpu",
            osqp_algebra="builtin",
        )
    if solver_backend == "cuosqp":
        if not _cuda_backend_usable():
            return SolverRuntime(
                requested_backend="cuosqp",
                resolved_backend="osqp",
                requested_device="cuda",
                resolved_device="cpu",
                osqp_algebra="builtin",
            )
        return SolverRuntime(
            requested_backend="cuosqp",
            resolved_backend="cuosqp",
            requested_device="cuda",
            resolved_device="cuda",
            osqp_algebra="cuda",
        )
    raise ValueError(f"unsupported solver_backend: {solver_backend}")


def _cuda_backend_usable() -> bool:
    if not osqp.algebra_available("cuda"):
        return False
    probe_solver = osqp.OSQP(algebra="cuda")
    try:
        probe_solver.setup(
            P=sparse.csc_matrix([[1.0]]),
            q=np.asarray([0.0], dtype=float),
            A=sparse.csc_matrix([[1.0]]),
            l=np.asarray([0.0], dtype=float),
            u=np.asarray([1.0], dtype=float),
            verbose=False,
        )
    except (OSQPException, ValueError):
        return False
    return True


def _decompose_relaxed_solution(network: NetworkData, relaxed_solution: np.ndarray, threshold: float = 0.01) -> List[PathMetrics]:
    solution = np.asarray(relaxed_solution, dtype=float).reshape(-1)
    if solution.shape != (network.link_count,):
        raise ValueError("relaxed solution shape does not match link count")

    recovered_paths: List[PathMetrics] = []
    dynamic_mu = np.asarray(network.mu, dtype=float).copy()
    while float(np.sum(solution)) > threshold:
        dynamic_solution = solution.copy()
        mask = solution < threshold
        dynamic_solution[mask] = 100.0
        dynamic_mu[mask] = 100000.0
        edge_value = float(np.min(dynamic_solution))
        edge_index = int(np.argmin(dynamic_solution))
        candidate_path = _shortest_path_through_edge(network=network, edge_index=edge_index, edge_costs=dynamic_mu)
        if candidate_path is None:
            raise RuntimeError("failed to recover an elementary path from the relaxed GP3 solution")
        recovered_paths.append(candidate_path)
        solution = solution - edge_value * edge_vector_array(candidate_path)
        solution[solution < threshold] = 0.0
    return recovered_paths


def _shortest_path_through_edge(network: NetworkData, edge_index: int, edge_costs: np.ndarray) -> Optional[PathMetrics]:
    target_edge = network.edges[edge_index]
    if target_edge.start_node == network.origin_node:
        prefix = path_metrics_from_edge_ids(network, (), zeta=0.0, start_node=network.origin_node)
    else:
        prefix = shortest_path_between(network, network.origin_node, target_edge.start_node, edge_costs=edge_costs, zeta=0.0)
        if prefix is None:
            return None

    if target_edge.end_node == network.destination_node:
        suffix = path_metrics_from_edge_ids(network, (), zeta=0.0, start_node=target_edge.end_node)
    else:
        suffix = shortest_path_between(network, target_edge.end_node, network.destination_node, edge_costs=edge_costs, zeta=0.0)
        if suffix is None:
            return None

    edge_ids = prefix.edge_ids + (edge_index,) + suffix.edge_ids
    if not _is_simple_node_path(network=network, edge_ids=edge_ids):
        return None
    return path_metrics_from_edge_ids(network, edge_ids, zeta=0.0)


def _is_simple_node_path(network: NetworkData, edge_ids: Tuple[int, ...]) -> bool:
    current_node = network.origin_node
    visited_nodes = {current_node}
    for edge_id in edge_ids:
        edge = network.edges[edge_id]
        if edge.start_node != current_node:
            return False
        current_node = edge.end_node
        if current_node in visited_nodes and current_node != network.destination_node:
            return False
        visited_nodes.add(current_node)
    return current_node == network.destination_node


def _relative_gap(t_max: float, t_min: float) -> float:
    if t_max <= 0:
        raise ValueError("t_max must stay positive")
    return abs(t_max - t_min) / t_max


def _od_balance_vector(network: NetworkData) -> np.ndarray:
    balance = np.zeros(network.node_count, dtype=float)
    balance[network.origin_node] = 1.0
    balance[network.destination_node] = -1.0
    return balance


def _symmetrize(matrix: np.ndarray) -> np.ndarray:
    return 0.5 * (np.asarray(matrix, dtype=float) + np.asarray(matrix, dtype=float).T)


def _exact_min_variance_path(network: NetworkData, fallback_path: PathMetrics) -> PathMetrics:
    paths = enumerate_simple_paths(network, zeta=0.0)
    if not paths:
        return fallback_path
    return min(paths, key=lambda item: item.std_cost)


def _exact_rsp_path(
    network: NetworkData,
    q_matrix: np.ndarray,
    linear_term: np.ndarray,
    travel_budget: float,
    zeta: float,
    fallback_path: PathMetrics,
) -> PathMetrics:
    feasible_paths: List[Tuple[float, PathMetrics]] = []
    for path in enumerate_simple_paths(network, zeta=zeta):
        candidate_vector = edge_vector_array(path)
        if float(np.dot(network.mu, candidate_vector)) > travel_budget + 1e-8:
            continue
        qp_value = float(candidate_vector.dot(q_matrix).dot(candidate_vector) + np.dot(candidate_vector, linear_term))
        feasible_paths.append((qp_value, path))
    if not feasible_paths:
        return fallback_path
    _, best_path = min(feasible_paths, key=lambda item: item[0])
    return best_path
