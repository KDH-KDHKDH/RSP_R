"""Small exploration helpers.

These utilities are not central to the current training entrypoints, but they
are kept as compact standalone tools for experiments.
"""

from __future__ import annotations

import numpy as np


class LinearDecay:
    """Linearly decay epsilon from `max_eps` to `min_eps`.

    The decay lasts for half of `total_episodes`, then stays at the floor.
    """

    def __init__(self, total_episodes: int, max_eps: float = 1.0, min_eps: float = 0.05) -> None:
        self.total_episodes = float(total_episodes)
        self.max_eps = float(max_eps)
        self.min_eps = float(min_eps)
        self.decay_episodes = max(1.0, 0.5 * self.total_episodes)
        self.current_episode = 0.0
        self.eps = self.max_eps

    def update(self) -> float:
        self.current_episode += 1.0
        if self.current_episode <= self.decay_episodes:
            progress = self.current_episode / self.decay_episodes
            self.eps = self.max_eps - progress * (self.max_eps - self.min_eps)
        else:
            self.eps = self.min_eps
        return float(self.eps)


class OUNoise:
    """Classic Ornstein-Uhlenbeck noise process."""

    def __init__(
        self,
        action_dimension: int,
        mu: float = 0.0,
        theta: float = 0.15,
        sigma: float = 0.3,
    ) -> None:
        self.action_dimension = int(action_dimension)
        self.mu = float(mu)
        self.theta = float(theta)
        self.sigma = float(sigma)
        self.state = np.full(self.action_dimension, self.mu, dtype=np.float32)

    def reset(self) -> None:
        self.state = np.full(self.action_dimension, self.mu, dtype=np.float32)

    def noise(self) -> np.ndarray:
        drift = self.theta * (self.mu - self.state)
        diffusion = self.sigma * np.random.randn(self.action_dimension).astype(np.float32)
        self.state = self.state + drift + diffusion
        return self.state.copy()


def main() -> None:
    """Manual smoke output for the exploration helpers."""

    print("=== explore smoke test ===")

    decay = LinearDecay(total_episodes=10, max_eps=1.0, min_eps=0.1)
    eps_values = [decay.update() for _ in range(12)]
    print("LinearDecay eps:", [round(value, 3) for value in eps_values])

    noise_process = OUNoise(action_dimension=3, mu=0.0, theta=0.15, sigma=0.3)
    samples = [noise_process.noise() for _ in range(5)]
    print("OUNoise first 5:", [np.round(value, 3).tolist() for value in samples])


if __name__ == "__main__":
    main()
