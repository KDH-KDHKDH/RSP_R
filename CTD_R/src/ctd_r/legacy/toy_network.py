from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class ToyNetwork:
    mean_values: tuple[float, ...]
    std_values: tuple[float, ...]

    @property
    def action_count(self) -> int:
        return len(self.mean_values)

    def objective_value(self, action_index: int, zeta: float) -> float:
        return self.mean_values[action_index] + zeta * self.std_values[action_index]

    def best_action(self, zeta: float) -> int:
        objective_values = [self.objective_value(action_index, zeta) for action_index in range(self.action_count)]
        return min(range(self.action_count), key=objective_values.__getitem__)

    def sample_reward(self, action_index: int, rng: random.Random) -> float:
        if action_index == 0:
            return rng.gammavariate(0.25, 4.0)
        if action_index == 1:
            return rng.lognormvariate(0.51, 0.604)
        if action_index == 2:
            return rng.normalvariate(3.0, self.std_values[action_index])
        if action_index == 3:
            # MATLAB `mvnrnd(mu, sigma)` interprets the second scalar as covariance.
            return rng.normalvariate(self.mean_values[action_index], math.sqrt(self.std_values[action_index]))
        raise ValueError(f"invalid action index: {action_index}")


def default_toy_network() -> ToyNetwork:
    mean_values = tuple(float(index) for index in range(1, 5))
    std_values = tuple((4.0 / 3.0) / index + 2.0 / 3.0 for index in range(1, 5))
    return ToyNetwork(mean_values=mean_values, std_values=std_values)
