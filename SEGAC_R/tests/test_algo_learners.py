import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import numpy as np
import torch

from algo.EVFA import ExtendedVFA, OffExtendedVFA
from algo.GPG import GeneralizedPG, OffGeneralizedPG
from utils.buffer import EpisodeBuffer


def _make_episode_record() -> tuple[EpisodeBuffer, float]:
    episode = EpisodeBuffer()
    episode.push(
        state=(0, 3, 10.0),
        action=1,
        next_state=(1, 3, 9.0),
        travel_time=1.0,
        mask=[1.0, 1.0, 0.0, 0.0],
        prob=torch.tensor(-0.3),
        done=0,
    )
    episode.push(
        state=(1, 3, 9.0),
        action=2,
        next_state=(3, 3, 8.0),
        travel_time=1.0,
        mask=[0.0, 1.0, 0.0, 1.0],
        prob=torch.tensor(-0.4),
        done=1,
    )
    return episode, 2.0


def test_generalized_pg_learn_on_policy():
    learner = GeneralizedPG(n_node=4, time_budget=10.0, device="cpu")
    loss = learner.learn([_make_episode_record()], critic=None, now_prob=True)
    assert isinstance(loss, float)
    assert np.isfinite(loss)


def test_off_generalized_pg_learn_off_policy():
    learner = OffGeneralizedPG(n_node=4, time_budget=10.0, device="cpu")
    episodes = [_make_episode_record()]
    cur_log_probs = learner.get_cur_log_probs(episodes)
    loss = learner.learn(episodes, critic=None, cur_log_probs=cur_log_probs)
    assert isinstance(loss, float)
    assert np.isfinite(loss)


def test_extended_vfa_learn_on_policy():
    learner = ExtendedVFA(n_node=4, time_budget=10.0, device="cpu")
    stats = learner.learn([_make_episode_record()])
    assert isinstance(stats.loss, float)
    assert isinstance(stats.bp_mean, float)
    assert np.isfinite(stats.loss)


def test_off_extended_vfa_learn_off_policy():
    value_learner = OffExtendedVFA(n_node=4, time_budget=10.0, device="cpu")
    policy_learner = OffGeneralizedPG(n_node=4, time_budget=10.0, device="cpu")
    episodes = [_make_episode_record()]
    cur_log_probs = policy_learner.get_cur_log_probs(episodes)

    stats, priorities = value_learner.learn(episodes, cur_log_probs=cur_log_probs)
    assert isinstance(stats.loss, float)
    assert isinstance(stats.bp_mean, float)
    assert priorities.shape == (1,)
    assert np.all(priorities > 0)
