from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class DecisionListPolicy:
    ordered_actions: dict[int, list[int]]


def select_action(
    policy: DecisionListPolicy,
    current_state: int,
    observed_traversal_row: np.ndarray,
    visit_count: int = 0,
    forbidden_states: set[int] | None = None,
) -> int:
    candidate_actions = policy.ordered_actions.get(current_state)
    if not candidate_actions:
        raise RuntimeError(f"no decision-list actions configured for state {current_state}")

    blocked_states = set() if forbidden_states is None else set(forbidden_states)
    shift = visit_count % len(candidate_actions)
    rotated_actions = candidate_actions[shift:] + candidate_actions[:shift]
    for next_state in rotated_actions:
        if next_state in blocked_states:
            continue
        if observed_traversal_row[next_state] != 0:
            return next_state

    raise RuntimeError(f"no traversable action available for state {current_state}")
