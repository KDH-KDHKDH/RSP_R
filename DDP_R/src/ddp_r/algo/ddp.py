from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from ddp_r.algo.policy import DecisionListPolicy
from ddp_r.app.runlog import RunLogger
from ddp_r.eval.network import Network, compute_let


@dataclass
class ActionEstimate:
    next_state: int
    probability: float
    q_value: float
    j_value: float
    q_variance: float
    z_value: float


@dataclass
class PolicyEvaluationResult:
    destination: int
    zeta: float
    state_values_v: np.ndarray
    state_values_j: np.ndarray
    state_actions: dict[int, list[ActionEstimate]]
    policy: DecisionListPolicy
    policy_iterations: int
    evaluation_iterations: int
    converged: bool


def fit_policy(
    network: Network,
    destination: int,
    zeta: float,
    *,
    delta_z: float = 0.01,
    delta_pi: float = 1.0,
    max_policy_iterations: int = 100,
    max_value_iterations: int = 500,
    no_action_penalty_q: float = 100.0,
    no_action_penalty_j: float = 100.0,
    logger: RunLogger | None = None,
) -> PolicyEvaluationResult:
    if not (0 <= destination < network.node_count):
        raise IndexError(f"destination out of range: {destination}")
    if zeta < 0:
        raise ValueError("zeta must be non-negative")

    state_actions = _initialize_state_actions(network, destination)
    policy = DecisionListPolicy(ordered_actions={state: [action.next_state for action in actions] for state, actions in state_actions.items()})

    value_v = np.zeros(network.node_count, dtype=float)
    value_j = np.zeros(network.node_count, dtype=float)
    previous_policy_signature = _policy_signature(policy, network.node_count)
    evaluation_iterations_used = 0
    converged = False
    last_delta = float("inf")
    policy_distance = float("inf")

    if logger is not None:
        logger.log(
            "ddp_fit_start",
            destination=destination + 1,
            zeta=zeta,
            max_policy_iterations=max_policy_iterations,
            max_value_iterations=max_value_iterations,
            delta_z=delta_z,
            delta_pi=delta_pi,
        )

    for policy_iteration in range(1, max_policy_iterations + 1):
        for evaluation_iteration in range(1, max_value_iterations + 1):
            _update_q_values(network, value_v, state_actions, destination)
            value_v = _update_state_values_v(state_actions, destination, network.node_count, no_action_penalty_q)
            delta = _update_j_and_z_values(network, value_j, value_v, state_actions, destination, zeta)
            value_j = _update_state_values_j(state_actions, value_v, value_j, destination, network.node_count, no_action_penalty_j)
            evaluation_iterations_used = evaluation_iteration
            if delta <= delta_z:
                break
        last_delta = delta

        policy = _update_policy_from_z(state_actions)
        current_signature = _policy_signature(policy, network.node_count)
        policy_distance = _policy_distance(previous_policy_signature, current_signature)
        value_converged = last_delta <= delta_z
        policy_converged = policy_distance <= delta_pi
        converged = value_converged and policy_converged
        if logger is not None:
            logger.log(
                "ddp_policy_iteration",
                destination=destination + 1,
                policy_iteration=policy_iteration,
                evaluation_iterations=evaluation_iterations_used,
                delta_z=last_delta,
                policy_distance=policy_distance,
                value_converged=value_converged,
                policy_converged=policy_converged,
                converged=converged,
            )
        if converged:
            break
        previous_policy_signature = current_signature
    else:
        policy_iteration = max_policy_iterations

    if logger is not None:
        logger.log(
            "ddp_fit_done",
            destination=destination + 1,
            converged=converged,
            policy_iterations=policy_iteration,
            evaluation_iterations=evaluation_iterations_used,
            last_delta_z=last_delta,
            final_policy_distance=policy_distance,
        )

    return PolicyEvaluationResult(
        destination=destination,
        zeta=zeta,
        state_values_v=value_v,
        state_values_j=value_j,
        state_actions=state_actions,
        policy=policy,
        policy_iterations=policy_iteration,
        evaluation_iterations=evaluation_iterations_used,
        converged=converged,
    )


def evaluate_policy(
    network: Network,
    policy: DecisionListPolicy,
    destination: int,
    zeta: float,
    *,
    delta_z: float = 0.01,
    max_value_iterations: int = 500,
    no_action_penalty_q: float = 100.0,
    no_action_penalty_j: float = 100.0,
) -> PolicyEvaluationResult:
    if not (0 <= destination < network.node_count):
        raise IndexError(f"destination out of range: {destination}")

    state_actions = _initialize_state_actions(network, destination)
    _apply_policy_order(state_actions, policy)

    value_v = np.zeros(network.node_count, dtype=float)
    value_j = np.zeros(network.node_count, dtype=float)
    converged = False
    evaluation_iterations_used = 0

    for evaluation_iteration in range(1, max_value_iterations + 1):
        _update_q_values(network, value_v, state_actions, destination)
        value_v = _update_state_values_v(state_actions, destination, network.node_count, no_action_penalty_q)
        delta = _update_j_and_z_values(network, value_j, value_v, state_actions, destination, zeta)
        value_j = _update_state_values_j(state_actions, value_v, value_j, destination, network.node_count, no_action_penalty_j)
        evaluation_iterations_used = evaluation_iteration
        if delta <= delta_z:
            converged = True
            break

    return PolicyEvaluationResult(
        destination=destination,
        zeta=zeta,
        state_values_v=value_v,
        state_values_j=value_j,
        state_actions=state_actions,
        policy=_update_policy_from_z(state_actions) if not converged else policy,
        policy_iterations=0,
        evaluation_iterations=evaluation_iterations_used,
        converged=converged,
    )


def _initialize_state_actions(network: Network, destination: int) -> dict[int, list[ActionEstimate]]:
    shortest_paths = [_compute_let_or_inf(network, state, destination) for state in range(network.node_count)]
    state_actions: dict[int, list[ActionEstimate]] = {}
    for state in range(network.node_count):
        actions: list[ActionEstimate] = []
        if state == destination or not math.isfinite(shortest_paths[state]):
            state_actions[state] = actions
            continue
        for next_state in network.outgoing_nodes[state]:
            if not math.isfinite(shortest_paths[next_state]):
                continue
            q_value = network.mean_matrix[state, next_state] + shortest_paths[next_state]
            actions.append(
                ActionEstimate(
                    next_state=next_state,
                    probability=float(network.traversal_matrix[state, next_state]),
                    q_value=float(q_value),
                    j_value=0.0,
                    q_variance=0.0,
                    z_value=0.0,
                )
            )
        actions.sort(key=lambda action: action.q_value)
        state_actions[state] = actions
    return state_actions


def _compute_let_or_inf(network: Network, origin: int, destination: int) -> float:
    try:
        return compute_let(network, origin, destination)
    except ValueError:
        return float("inf")


def _update_q_values(
    network: Network,
    value_v: np.ndarray,
    state_actions: dict[int, list[ActionEstimate]],
    destination: int,
) -> None:
    for state, actions in state_actions.items():
        if state == destination:
            continue
        for action in actions:
            action.q_value = float(network.mean_matrix[state, action.next_state] + value_v[action.next_state])


def _update_state_values_v(
    state_actions: dict[int, list[ActionEstimate]],
    destination: int,
    node_count: int,
    no_action_penalty_q: float,
) -> np.ndarray:
    next_values = np.zeros(node_count, dtype=float)
    for state in range(node_count):
        if state == destination:
            continue
        actions = state_actions[state]
        value = 0.0
        blocked_prefix = 1.0
        for action in actions:
            value += blocked_prefix * action.probability * action.q_value
            blocked_prefix *= 1.0 - action.probability
        value += no_action_penalty_q * blocked_prefix
        next_values[state] = value
    return next_values


def _update_j_and_z_values(
    network: Network,
    value_j: np.ndarray,
    value_v: np.ndarray,
    state_actions: dict[int, list[ActionEstimate]],
    destination: int,
    zeta: float,
) -> float:
    delta = 0.0
    for state, actions in state_actions.items():
        if state == destination:
            continue
        for action in actions:
            next_state = action.next_state
            mean_cost = float(network.mean_matrix[state, next_state])
            std_cost = float(network.std_matrix[state, next_state])
            previous_z = action.z_value
            action.j_value = float(std_cost * std_cost + mean_cost * mean_cost + value_j[next_state] + 2.0 * mean_cost * value_v[next_state])
            action.q_variance = abs(action.j_value - action.q_value * action.q_value)
            action.z_value = float(action.q_value + zeta * math.sqrt(action.q_variance))
            delta = max(delta, abs(action.z_value - previous_z))
    return delta


def _update_state_values_j(
    state_actions: dict[int, list[ActionEstimate]],
    value_v: np.ndarray,
    current_value_j: np.ndarray,
    destination: int,
    node_count: int,
    no_action_penalty_j: float,
) -> np.ndarray:
    next_values = np.zeros(node_count, dtype=float)
    for state in range(node_count):
        if state == destination:
            continue
        actions = state_actions[state]
        value = 0.0
        blocked_prefix = 1.0
        for action in actions:
            value += blocked_prefix * action.probability * action.j_value
            blocked_prefix *= 1.0 - action.probability
        penalty_term = blocked_prefix * (
            no_action_penalty_j * no_action_penalty_j
            + current_value_j[state]
            + 2.0 * no_action_penalty_j * value_v[state]
        )
        next_values[state] = value + penalty_term
    return next_values


def _update_policy_from_z(state_actions: dict[int, list[ActionEstimate]]) -> DecisionListPolicy:
    ordered_actions: dict[int, list[int]] = {}
    for state, actions in state_actions.items():
        actions.sort(key=lambda action: action.z_value)
        ordered_actions[state] = [action.next_state for action in actions]
    return DecisionListPolicy(ordered_actions=ordered_actions)


def _apply_policy_order(state_actions: dict[int, list[ActionEstimate]], policy: DecisionListPolicy) -> None:
    for state, actions in state_actions.items():
        desired_order = policy.ordered_actions.get(state)
        if desired_order is None:
            continue
        action_map = {action.next_state: action for action in actions}
        if set(desired_order) != set(action_map):
            raise ValueError(f"policy actions do not match network actions at state {state}")
        state_actions[state] = [action_map[next_state] for next_state in desired_order]


def _policy_signature(policy: DecisionListPolicy, node_count: int) -> np.ndarray:
    max_actions = max((len(actions) for actions in policy.ordered_actions.values()), default=0)
    signature = np.zeros((max_actions, node_count), dtype=int)
    for state in range(node_count):
        for index, next_state in enumerate(policy.ordered_actions.get(state, [])):
            signature[index, state] = next_state + 1
    return signature


def _policy_distance(previous_signature: np.ndarray, current_signature: np.ndarray) -> float:
    max_rows = max(previous_signature.shape[0], current_signature.shape[0])
    max_cols = max(previous_signature.shape[1], current_signature.shape[1])
    padded_previous = np.zeros((max_rows, max_cols), dtype=int)
    padded_current = np.zeros((max_rows, max_cols), dtype=int)
    padded_previous[: previous_signature.shape[0], : previous_signature.shape[1]] = previous_signature
    padded_current[: current_signature.shape[0], : current_signature.shape[1]] = current_signature
    return float(np.abs(padded_previous - padded_current).sum())
