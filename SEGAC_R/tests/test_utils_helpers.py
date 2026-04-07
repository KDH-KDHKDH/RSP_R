import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import numpy as np
import pytest
import torch

from utils.explore import LinearDecay, OUNoise
from utils.is_utils import (
    step_ratio_from_logp,
    trajectory_ratio_from_step_ratios,
    wis_step_weights,
    wis_sum_weights,
)
from utils.od_sampler import sample_od_pairs, shortest_hops, split_train_eval, to_yaml_block


class TinyMap:
    def __init__(self):
        self.n_node = 4
        self.graph = {
            1: [2],
            2: [3],
            3: [4],
            4: [],
        }

    def get_next_nodes(self, node):
        return self.graph[int(node)]


def test_step_and_trajectory_ratio_helpers():
    current_logp = torch.log(torch.tensor([[0.4, 0.5], [0.25, 0.5]], dtype=torch.float32))
    behavior_logp = torch.log(torch.tensor([[0.2, 0.5], [0.5, 0.25]], dtype=torch.float32))

    step_ratios = step_ratio_from_logp(current_logp, behavior_logp)
    assert torch.allclose(step_ratios, torch.tensor([[2.0, 1.0], [0.5, 2.0]]))

    traj_ratios = trajectory_ratio_from_step_ratios(step_ratios)
    assert torch.allclose(traj_ratios, torch.tensor([2.0, 1.0]))

    wis_weights = wis_sum_weights(traj_ratios)
    assert torch.allclose(wis_weights.sum(), torch.tensor(1.0))

    step_weights = wis_step_weights(step_ratios)
    assert torch.allclose(step_weights.sum(dim=0), torch.ones(2))


def test_step_ratio_shape_validation():
    with pytest.raises(ValueError):
        step_ratio_from_logp(torch.ones(2), torch.ones(2, 1))


def test_shortest_hops_and_sampling_helpers():
    map_info = TinyMap()

    assert shortest_hops(map_info, 1, 4) == 3
    assert shortest_hops(map_info, 4, 1) is None

    pairs, stats = sample_od_pairs(map_info, num_pairs=2, min_hops=2, max_tries=200)
    assert len(pairs) == 2
    assert stats.num_sampled == 2
    assert all(shortest_hops(map_info, origin, destination) >= 2 for origin, destination in pairs)

    train_pairs, eval_pairs = split_train_eval([(1, 3), (1, 4), (2, 4)], n_train=2)
    assert train_pairs == [(1, 3), (1, 4)]
    assert eval_pairs == [(2, 4)]

    yaml_block = to_yaml_block(train_pairs, eval_pairs)
    assert "ods:" in yaml_block
    assert "  train:" in yaml_block
    assert "    - [1, 3]" in yaml_block
    assert "  eval:" in yaml_block


def test_linear_decay_reaches_floor():
    decay = LinearDecay(total_episodes=10, max_eps=1.0, min_eps=0.1)
    values = [decay.update() for _ in range(8)]
    assert values[0] < 1.0
    assert values[-1] == pytest.approx(0.1)


def test_ou_noise_reset_and_shape():
    np.random.seed(0)
    noise = OUNoise(action_dimension=3, mu=0.0, theta=0.15, sigma=0.3)
    sample = noise.noise()
    assert sample.shape == (3,)
    assert not np.allclose(sample, np.zeros(3))
    noise.reset()
    assert np.allclose(noise.state, np.zeros(3, dtype=np.float32))
