from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass

import numpy as np

from ddp_r.algo.policy import DecisionListPolicy, select_action
from ddp_r.eval.metrics import compute_competitive_ratio, compute_mean_std, compute_on_time_rate
from ddp_r.eval.network import Network, compute_let


PolicyCallable = Callable[..., int]


@dataclass
class RolloutResult:
    path: list[int]
    travel_cost: float
    audit_penalized_cost: float
    reached_destination: bool
    steps: int
    failure_reason: str | None


@dataclass
class SimulationSummary:
    let_cost: float
    time_budget: float
    mean_cost: float | None
    std_cost: float | None
    on_time_rate: float
    competitive_ratio: float | None
    costs: list[float]
    reached_count: int
    on_time_count: int
    rollout_count: int
    successful_cost_count: int
    failed_cost_count: int
    failure_rate: float
    audit_penalized_mean_cost: float
    audit_penalized_std_cost: float
    audit_penalized_mean_std_objective: float
    audit_penalized_competitive_ratio: float
    audit_penalized_costs: list[float]
    failure_reason_counts: dict[str, int]


def run_rollout(
    network: Network,
    origin: int,
    destination: int,
    policy: DecisionListPolicy | PolicyCallable,
    rng: np.random.Generator,
    max_total_cost: float = 5000.0,
    blocked_penalty: float = 10000.0,
    max_steps: int | None = None,
) -> RolloutResult:
    if max_steps is None:
        max_steps = max(network.node_count * 10, 1)

    mean_matrix = network.mean_matrix.copy()
    std_matrix = network.std_matrix.copy()
    traversal_matrix = network.traversal_matrix.copy()
    visit_counts = np.zeros(network.node_count, dtype=int)

    current_state = origin
    travel_cost = 0.0
    path = [current_state]
    reached_destination = False
    failure_reason: str | None = None

    for _ in range(max_steps):
        if current_state == destination:
            reached_destination = True
            break

        _observe_current_state(current_state, mean_matrix, std_matrix, traversal_matrix, rng)
        try:
            next_state = _select_next_state(
                policy=policy,
                current_state=current_state,
                destination=destination,
                mean_matrix=mean_matrix,
                std_matrix=std_matrix,
                traversal_matrix=traversal_matrix,
                visit_count=int(visit_counts[current_state]),
                visited_states=set(path),
            )
        except RuntimeError:
            failure_reason = "no_action_available"
            break

        if traversal_matrix[current_state, next_state] == 0:
            failure_reason = "selected_edge_blocked_after_observation"
            break

        edge_cost = _sample_edge_cost(mean_matrix[current_state, next_state], std_matrix[current_state, next_state], rng)
        travel_cost += edge_cost
        if travel_cost > max_total_cost:
            failure_reason = "max_total_cost_exceeded"
            break

        visit_counts[current_state] += 1
        current_state = next_state
        path.append(current_state)
    else:
        failure_reason = "max_steps_exceeded"

    if current_state == destination:
        reached_destination = True
        failure_reason = None

    audit_penalized_cost = float(travel_cost)
    if not reached_destination and failure_reason in {
        "no_action_available",
        "selected_edge_blocked_after_observation",
        "max_steps_exceeded",
    }:
        audit_penalized_cost += blocked_penalty

    return RolloutResult(
        path=path,
        travel_cost=float(travel_cost),
        audit_penalized_cost=float(audit_penalized_cost),
        reached_destination=reached_destination,
        steps=len(path) - 1,
        failure_reason=failure_reason,
    )


def run_monte_carlo(
    network: Network,
    origin: int,
    destination: int,
    policy: DecisionListPolicy | PolicyCallable,
    zeta: float,
    budget_alpha: float,
    max_times: int,
    seed: int,
    max_total_cost: float = 5000.0,
    blocked_penalty: float = 10000.0,
) -> SimulationSummary:
    let_cost = compute_let(network, origin, destination)
    if budget_alpha <= 0:
        raise ValueError("budget_alpha must be positive")
    time_budget = let_cost * budget_alpha
    rng = np.random.default_rng(seed)
    rollout_results = [
        run_rollout(
            network=network,
            origin=origin,
            destination=destination,
            policy=policy,
            rng=rng,
            max_total_cost=max_total_cost,
            blocked_penalty=blocked_penalty,
        )
        for _ in range(max_times)
    ]
    successful_costs = [float(result.travel_cost) for result in rollout_results if result.reached_destination]
    audit_penalized_costs = [float(result.audit_penalized_cost) for result in rollout_results]
    reached_flags = [bool(result.reached_destination) for result in rollout_results]
    mean_cost = None
    std_cost = None
    competitive_ratio = None
    if successful_costs:
        mean_cost, std_cost = compute_mean_std(successful_costs)
        competitive_ratio = compute_competitive_ratio(let_cost, mean_cost, std_cost, zeta)
    audit_penalized_mean_cost, audit_penalized_std_cost = compute_mean_std(audit_penalized_costs)
    on_time_rate = compute_on_time_rate(
        costs=[float(result.travel_cost) for result in rollout_results],
        reached_flags=reached_flags,
        time_budget=time_budget,
    )
    failure_reason_counts: dict[str, int] = {}
    for result in rollout_results:
        if result.failure_reason is None:
            continue
        failure_reason_counts[result.failure_reason] = failure_reason_counts.get(result.failure_reason, 0) + 1
    failed_cost_count = len(rollout_results) - len(successful_costs)
    audit_penalized_mean_std_objective = float(audit_penalized_mean_cost + zeta * audit_penalized_std_cost)
    return SimulationSummary(
        let_cost=let_cost,
        time_budget=time_budget,
        mean_cost=mean_cost,
        std_cost=std_cost,
        on_time_rate=on_time_rate,
        competitive_ratio=competitive_ratio,
        costs=successful_costs,
        reached_count=sum(int(reached) for reached in reached_flags),
        on_time_count=sum(
            int(result.reached_destination and result.travel_cost <= time_budget)
            for result in rollout_results
        ),
        rollout_count=len(rollout_results),
        successful_cost_count=len(successful_costs),
        failed_cost_count=failed_cost_count,
        failure_rate=float(failed_cost_count / len(rollout_results)),
        audit_penalized_mean_cost=audit_penalized_mean_cost,
        audit_penalized_std_cost=audit_penalized_std_cost,
        audit_penalized_mean_std_objective=audit_penalized_mean_std_objective,
        audit_penalized_competitive_ratio=compute_competitive_ratio(
            let_cost,
            audit_penalized_mean_cost,
            audit_penalized_std_cost,
            zeta,
        ),
        audit_penalized_costs=audit_penalized_costs,
        failure_reason_counts=failure_reason_counts,
    )


def simulation_summary_to_dict(summary: SimulationSummary) -> dict[str, object]:
    return asdict(summary)


def _select_next_state(
    policy: DecisionListPolicy | PolicyCallable,
    current_state: int,
    destination: int,
    mean_matrix: np.ndarray,
    std_matrix: np.ndarray,
    traversal_matrix: np.ndarray,
    visit_count: int,
    visited_states: set[int] | None = None,
) -> int:
    if isinstance(policy, DecisionListPolicy):
        return select_action(
            policy=policy,
            current_state=current_state,
            observed_traversal_row=traversal_matrix[current_state],
            visit_count=visit_count,
            forbidden_states=visited_states,
        )

    return int(
        policy(
            current_state=current_state,
            destination=destination,
            mean_matrix=mean_matrix,
            std_matrix=std_matrix,
            traversal_matrix=traversal_matrix,
            visit_count=visit_count,
        )
    )


def _sample_edge_cost(mean_cost: float, std_cost: float, rng: np.random.Generator) -> float:
    sampled_cost = float(rng.normal(loc=mean_cost, scale=std_cost))
    return max(sampled_cost, 0.1)


def _observe_current_state(
    current_state: int,
    mean_matrix: np.ndarray,
    std_matrix: np.ndarray,
    traversal_matrix: np.ndarray,
    rng: np.random.Generator,
) -> None:
    node_count = traversal_matrix.shape[0]
    for next_state in range(node_count):
        if traversal_matrix[current_state, next_state] == 0:
            continue

        if rng.random() <= traversal_matrix[current_state, next_state]:
            traversal_matrix[current_state, next_state] = 1.0
        else:
            traversal_matrix[current_state, next_state] = 0.0
            mean_matrix[current_state, next_state] = 0.0
            std_matrix[current_state, next_state] = 0.0

        reverse_probability = traversal_matrix[next_state, current_state]
        if reverse_probability == 0:
            continue
        if rng.random() <= reverse_probability:
            traversal_matrix[next_state, current_state] = 1.0
        else:
            traversal_matrix[next_state, current_state] = 0.0
            mean_matrix[next_state, current_state] = 0.0
            std_matrix[next_state, current_state] = 0.0
