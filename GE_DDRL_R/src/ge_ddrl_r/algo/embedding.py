from __future__ import annotations

from typing import Callable

from gensim.models import Word2Vec
import gensim
import numpy as np

from ge_ddrl_r.algo.env import RoutingEnv


PolicyFunc = Callable[..., tuple[int, int]]


class Path2Vec:
    def __init__(
        self,
        *,
        env: RoutingEnv,
        dimensions: int = 16,
        walk_length: int = 100,
        num_walks: int = 200,
        workers: int = 1,
        policy_func: str | PolicyFunc = "LET",
        epsilon: float = 0.01,
        seed: int = 0,
    ) -> None:
        if dimensions <= 0:
            raise ValueError(f"dimensions must be > 0, got {dimensions}")
        self.env = env
        self.termination = env.termination
        self.dimensions = dimensions
        self.walk_length = walk_length
        self.num_walks = num_walks
        self.workers = workers
        self.policy_func = policy_func
        self.epsilon = epsilon
        self.rng = np.random.RandomState(seed)
        self.walks = self._ensure_vocab_coverage(self.generate_policy_walks(num_walks=num_walks, epi=epsilon))
        self.model = self.fit(window=1, min_count=1, epochs=30, batch_words=10000, compute_loss=False)
        self.version = 0
        self._node_vector_cache = self._build_node_vector_cache()

    def get_dijkstra_action(self, state: int) -> tuple[int, int]:
        return self.env.get_dijkstra_action(state)

    def generate_policy_epsilon_walk(self, epi: float = 0.01) -> list[str]:
        state_idx = self.env.reset() - 1
        walk = [str(state_idx)]
        while state_idx != self.termination - 1 and len(walk) < self.walk_length:
            actions = self.env.get_actions(state_idx + 1)
            if not actions:
                break
            if float(self.rng.rand()) <= epi:
                action = actions[int(self.rng.randint(0, len(actions)))]
            else:
                if self.policy_func == "LET":
                    action = self.get_dijkstra_action(state_idx + 1)
                else:
                    action = self.policy_func(env=self.env, state=state_idx + 1)
            while not self.env.LET_plan[int(action[1])] and actions:
                action = actions[int(self.rng.randint(0, len(actions)))]
            state_idx = int(action[1])
            walk.append(str(state_idx))
        while len(walk) < self.walk_length:
            walk.append(str(self.termination - 1))
        return walk

    def generate_policy_walks(self, *, num_walks: int, epi: float) -> list[list[str]]:
        return [self.generate_policy_epsilon_walk(epi=epi) for _ in range(num_walks)]

    def _ensure_vocab_coverage(self, walks: list[list[str]]) -> list[list[str]]:
        present = {token for walk in walks for token in walk}
        for node_idx in range(self.env.state_size):
            token = str(node_idx)
            if token not in present:
                # Seed missing nodes so smoke-scale corpora still cover the full routing graph.
                walks.append([token, token])
        return walks

    def fit(self, **skip_gram_params) -> gensim.models.Word2Vec:
        if "workers" not in skip_gram_params:
            skip_gram_params["workers"] = self.workers
        if "vector_size" not in skip_gram_params:
            skip_gram_params["vector_size"] = self.dimensions
        if "sg" not in skip_gram_params:
            skip_gram_params["sg"] = 1
        return Word2Vec(self.walks, **skip_gram_params)

    def _build_node_vector_cache(self) -> np.ndarray:
        cache = np.zeros((self.env.state_size + 1, self.dimensions), dtype=np.float32)
        for state in range(1, self.env.state_size + 1):
            token = str(state - 1)
            cache[state] = self.model.wv.get_vector(token, norm=True).astype(np.float32, copy=False)
        return cache

    def soft_update(self, tau: float = 0.01) -> None:
        if tau <= 0:
            return
        update_count = max(1, int(tau * self.num_walks))
        refreshed = self.generate_policy_walks(num_walks=update_count, epi=self.epsilon)
        self.walks = refreshed + self.walks[update_count:]
        self.model.train(self.walks, epochs=30, total_examples=self.model.corpus_count)
        self.version += 1
        self._node_vector_cache = self._build_node_vector_cache()

    def get(self, state: int) -> np.ndarray:
        return self._node_vector_cache[int(state)].reshape(1, -1)
