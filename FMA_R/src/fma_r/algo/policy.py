import time
from typing import Dict, Optional, Tuple

import numpy as np

from fma_r.eval.metrics import calculate_policy_metrics
from fma_r.eval.network import _require_networkx


def initialize_policy_let(graph, destination: int) -> Dict[int, Optional[int]]:
    nx = _require_networkx()
    try:
        all_paths = nx.shortest_path(graph, target=destination, weight="m1")
    except nx.NetworkXNoPath:
        return {}

    policy: Dict[int, Optional[int]] = {}
    for node, path in all_paths.items():
        if node == destination:
            policy[node] = None
        elif len(path) > 1:
            policy[node] = path[1]
    return policy


def retrieve_policy_path(
    policy: Dict[int, Optional[int]],
    origin: int,
    destination: int,
    max_hops: int = 10000,
) -> Tuple[list, bool]:
    path = [origin]
    seen = {origin}
    current = origin
    for _ in range(max_hops):
        if current == destination:
            return path, True
        next_node = policy.get(current)
        if next_node is None:
            return path, False
        path.append(next_node)
        if next_node in seen:
            return path, False
        seen.add(next_node)
        current = next_node
    return path, False


def run_policy_iteration_paper_like(
    graph,
    origin: int,
    destination: int,
    budget: float,
    K: int = 100,
    max_attempts: int = 100,
    rng=None,
    logger=None,
):
    nx = _require_networkx()
    random = rng if rng is not None else np.random
    start_time = time.perf_counter()

    policy = initialize_policy_let(graph, destination)
    path, ok = retrieve_policy_path(policy, origin, destination)
    explored = {tuple(path)} if ok else set()

    best_metrics = calculate_policy_metrics(graph, policy, origin, destination, budget)
    best_delay = best_metrics["delay_bound"]
    _emit(
        logger,
        "reproduction_init",
        origin=origin,
        destination=destination,
        budget=float(budget),
        delay_bound=float(best_delay),
        node_path=current_path_to_string(path),
    )

    for iteration in range(int(K)):
        current_path, ok = retrieve_policy_path(policy, origin, destination)
        if not ok or len(current_path) < 2:
            _emit(logger, "reproduction_stop", iteration=iteration, reason="invalid_or_short_path")
            break

        new_policy = None
        for _ in range(int(max_attempts)):
            random_node_idx = int(random.choice(len(current_path) - 1))
            node = current_path[random_node_idx]
            out_neighbors = list(graph.successors(node))
            if not out_neighbors:
                continue

            next_node = out_neighbors[int(random.choice(len(out_neighbors)))]
            if next_node == current_path[random_node_idx + 1]:
                continue

            try:
                nx.shortest_path_length(graph, source=next_node, target=destination, weight="m1")
            except nx.NetworkXNoPath:
                continue

            candidate = dict(policy)
            candidate[node] = next_node
            candidate[destination] = None
            candidate_path, candidate_ok = retrieve_policy_path(candidate, origin, destination)
            if not candidate_ok:
                continue
            if tuple(candidate_path) in explored:
                continue

            explored.add(tuple(candidate_path))
            new_policy = candidate
            break

        if new_policy is None:
            _emit(logger, "reproduction_stop", iteration=iteration, reason="no_new_policy")
            break

        candidate_metrics = calculate_policy_metrics(graph, new_policy, origin, destination, budget)
        candidate_delay = float(candidate_metrics["delay_bound"])
        improved = candidate_delay < best_delay
        _emit(
            logger,
            "reproduction_candidate",
            iteration=iteration,
            delay_bound=candidate_delay,
            improved=improved,
            node_path=current_path_to_string(candidate_path),
        )
        if candidate_metrics["delay_bound"] < best_delay:
            policy = new_policy
            best_delay = candidate_metrics["delay_bound"]
            _emit(
                logger,
                "reproduction_improved",
                iteration=iteration,
                delay_bound=float(best_delay),
            )

    elapsed = time.perf_counter() - start_time
    final_path, _ = retrieve_policy_path(policy, origin, destination)
    final_metrics = calculate_policy_metrics(graph, policy, origin, destination, budget)
    _emit(
        logger,
        "reproduction_final",
        elapsed_s=float(elapsed),
        delay_bound=float(final_metrics["delay_bound"]),
        on_time_true=float(final_metrics["on_time_true"]),
        on_time_lower=float(final_metrics["on_time_lower"]),
        node_path=current_path_to_string(final_path),
    )
    return policy, final_metrics, elapsed, final_path


def _emit(logger, event: str, **fields: object) -> None:
    if logger is None:
        return
    logger.log(event, **fields)


def current_path_to_string(path: list[int]) -> str:
    return "->".join(str(node) for node in path)
