from __future__ import annotations

import json
import math
import random
import statistics
from dataclasses import dataclass
from pathlib import Path

from .toy_config import ToyConfig
from .toy_network import ToyNetwork, default_toy_network


@dataclass(frozen=True)
class ToyRunResult:
    q_mean_history: tuple[tuple[float, ...], ...]
    q_variance_history: tuple[tuple[float, ...], ...]
    performance_history: tuple[float, ...]
    final_q_mean: tuple[float, ...]
    final_q_variance: tuple[float, ...]
    final_q_table: tuple[float, ...]
    final_best_action: int


def _epsilon_greedy_action(q_table: tuple[float, ...], epsilon: float, rng: random.Random) -> int:
    actions = list(range(len(q_table)))
    if rng.random() >= epsilon:
        return min(actions, key=q_table.__getitem__)
    return actions[rng.randrange(len(actions))]


def _run_single_toy_training(config: ToyConfig, network: ToyNetwork, seed: int) -> ToyRunResult:
    rng = random.Random(seed)
    q_mean = [0.0 for _ in range(network.action_count)]
    q_variance = [0.0 for _ in range(network.action_count)]
    q_mean_history: list[tuple[float, ...]] = []
    q_variance_history: list[tuple[float, ...]] = []
    performance_history: list[float] = []

    for episode_index in range(config.episodes):
        # Record the tables before the update so the history matches the MATLAB-style learning trace.
        q_mean_history.append(tuple(q_mean))
        q_variance_history.append(tuple(q_variance))

        q_table = tuple(q_mean[action] + config.zeta * math.sqrt(max(q_variance[action], 0.0)) for action in range(network.action_count))
        action = _epsilon_greedy_action(q_table=q_table, epsilon=config.epsilon, rng=rng)
        reward = network.sample_reward(action_index=action, rng=rng)

        # Toy Phase 1 keeps the original single-step update structure on purpose.
        delta = reward - q_mean[action]
        q_mean[action] = q_mean[action] + config.alpha * delta

        delta_variance = delta * delta - q_variance[action]
        q_variance[action] = q_variance[action] + config.beta * delta_variance

        if (episode_index + 1) % config.interval == 0:
            updated_q_table = tuple(
                q_mean[index] + config.zeta * math.sqrt(max(q_variance[index], 0.0))
                for index in range(network.action_count)
            )
            best_action = min(range(network.action_count), key=updated_q_table.__getitem__)
            performance_history.append(network.objective_value(best_action, config.zeta))

    final_q_table = tuple(
        q_mean[index] + config.zeta * math.sqrt(max(q_variance[index], 0.0))
        for index in range(network.action_count)
    )
    final_best_action = min(range(network.action_count), key=final_q_table.__getitem__)
    return ToyRunResult(
        q_mean_history=tuple(q_mean_history),
        q_variance_history=tuple(q_variance_history),
        performance_history=tuple(performance_history),
        final_q_mean=tuple(q_mean),
        final_q_variance=tuple(q_variance),
        final_q_table=final_q_table,
        final_best_action=final_best_action,
    )


def _aggregate_history(history_runs: list[tuple[tuple[float, ...], ...]]) -> dict[str, list[list[float]]]:
    history_mean: list[list[float]] = []
    history_std: list[list[float]] = []
    for episode_index in range(len(history_runs[0])):
        episode_mean: list[float] = []
        episode_std: list[float] = []
        for action_index in range(len(history_runs[0][episode_index])):
            values = [run[episode_index][action_index] for run in history_runs]
            episode_mean.append(statistics.fmean(values))
            episode_std.append(statistics.pstdev(values))
        history_mean.append(episode_mean)
        history_std.append(episode_std)
    return {"mean": history_mean, "std": history_std}


def _aggregate_vector(vectors: list[tuple[float, ...]]) -> dict[str, list[float]]:
    return {
        "mean": [statistics.fmean([vector[index] for vector in vectors]) for index in range(len(vectors[0]))],
        "std": [statistics.pstdev([vector[index] for vector in vectors]) for index in range(len(vectors[0]))],
    }


def run_toy_experiment(config: ToyConfig, network: ToyNetwork | None = None) -> dict[str, object]:
    # Phase 1 is deliberately small: one network, one-step episodes, repeated runs for stable averages.
    toy_network = network or default_toy_network()
    run_results = [
        _run_single_toy_training(config=config, network=toy_network, seed=config.seed + run_index)
        for run_index in range(config.average_runs)
    ]

    q_mean_history = _aggregate_history([result.q_mean_history for result in run_results])
    q_variance_history = _aggregate_history([result.q_variance_history for result in run_results])
    performance_history = _aggregate_vector([result.performance_history for result in run_results])
    final_q_mean = _aggregate_vector([result.final_q_mean for result in run_results])
    final_q_variance = _aggregate_vector([result.final_q_variance for result in run_results])
    final_q_table = _aggregate_vector([result.final_q_table for result in run_results])

    best_action_counts = [0 for _ in range(toy_network.action_count)]
    for result in run_results:
        best_action_counts[result.final_best_action] += 1

    best_action_index = min(range(toy_network.action_count), key=final_q_table["mean"].__getitem__)
    return {
        "run_name": config.run_name,
        "phase": "phase_1_toy_python_port",
        "config": {
            "episodes": config.episodes,
            "average_runs": config.average_runs,
            "interval": config.interval,
            "epsilon": config.epsilon,
            "zeta": config.zeta,
            "alpha": config.alpha,
            "beta": config.beta,
            "seed": config.seed,
        },
        "toy_network": {
            "mean_values": list(toy_network.mean_values),
            "std_values": list(toy_network.std_values),
            "true_objective_values": [
                toy_network.objective_value(action_index, config.zeta) for action_index in range(toy_network.action_count)
            ],
            "true_best_action_1based": toy_network.best_action(config.zeta) + 1,
        },
        "final": {
            "best_action_index_1based": best_action_index + 1,
            "best_action_counts_1based": {str(index + 1): count for index, count in enumerate(best_action_counts)},
            "q_mean": final_q_mean,
            "q_variance": final_q_variance,
            "q_table": final_q_table,
        },
        "histories": {
            "q_mean": q_mean_history,
            "q_variance": q_variance_history,
            "performance": performance_history,
        },
    }


def write_toy_summary(summary: dict[str, object], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
