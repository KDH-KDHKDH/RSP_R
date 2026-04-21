"""High-level trainer that ties together policy, critic and replay buffer.

The trainer is deliberately organized around a few teaching-oriented ideas:

1. `step()` and `LET_step()` describe how one transition is produced.
2. `collect()` only gathers episodes and stores them in the replay buffer.
3. `update()` only consumes replayed episodes and updates model parameters.
4. `warm_start()` is "teacher collect first, then train a little".
5. `train()` is just a small loop around `collect()` and `update()`.

This separation keeps the training flow easy to inspect and easy to test.
"""

from __future__ import annotations

import os
import random
from dataclasses import dataclass
from typing import Any, Callable, Dict, List

import numpy as np
import torch
import torch.nn.functional as F
import torch.optim as optim

from segac_r.algo.EVFA import ExtendedVFA, OffExtendedVFA
from segac_r.algo.GPG import GeneralizedPG, OffGeneralizedPG
from utils.buffer import EpisodeBuffer, EpisodeReplayMemory, PrioritizedEpisodeReplayMemory
from utils.env_sota import Env
from utils.models import build_state_ids_with_time
from utils.reporting import kv_line, mean_score


@dataclass
class EarlyStopController:
    """Track best eval metric and decide whether training should stop."""

    enabled: bool = False
    patience: int = 0
    min_delta: float = 0.0
    warmup_steps: int = 0
    best_metric: float = float("-inf")
    best_step: int = 0
    stale_steps: int = 0

    def update(self, step: int, metric: float) -> tuple[bool, bool]:
        """Record one eval metric and return `(improved, should_stop)`."""

        step = int(step)
        metric = float(metric)
        improved = metric > (self.best_metric + self.min_delta)
        if improved:
            self.best_metric = metric
            self.best_step = step
            self.stale_steps = 0
            return True, False

        if self.enabled and self.patience > 0 and step > self.warmup_steps:
            self.stale_steps += 1
            if self.stale_steps >= self.patience:
                return False, True
        return False, False

    def status(self) -> dict[str, Any]:
        """Return compact status fields for logging."""

        return {
            "best_metric": 0.0 if self.best_step <= 0 else float(self.best_metric),
            "best_step": int(self.best_step),
            "patience_used": int(self.stale_steps),
            "patience": int(self.patience),
        }


class GeneralizedAC:
    """Actor-critic style trainer for the SE-GAC experiments."""

    def __init__(
        self,
        env: Env,
        time_budget: float,
        buffer_size: int = 100,
        lr: float = 1e-2,
        mode: str = "on-policy",
        with_critic: bool = True,
        device: str = "cpu",
        loss_type: str = "mse",
        clear_buffer_end: bool = True,
        use_episode_budget: bool = True,
        with_wis: bool | None = None,
        with_varcon: bool | None = None,
        logger=None,
    ) -> None:
        self.env = env
        self.env.reset()

        self.mode = str(mode)
        self.with_critic = bool(with_critic)
        self.buffer_size = int(buffer_size)
        self.time_budget = float(time_budget)
        self.device = str(device)
        self.loss_type = str(loss_type).lower()
        self.clear_buffer_end = bool(clear_buffer_end)
        self.use_episode_budget = bool(use_episode_budget)
        self.with_wis = with_wis
        self.with_varcon = with_varcon
        self.logger = logger

        n_node = int(self.env.map_info.n_node)
        self.policy = self._build_policy(n_node=n_node, lr=float(lr))
        self.critic = self._build_critic(n_node=n_node, lr=float(lr))
        self.buffer = self._build_buffer()

    def _build_policy(self, n_node: int, lr: float):
        if self.mode == "off-policy":
            return OffGeneralizedPG(
                n_node=n_node,
                time_budget=self.time_budget,
                learning_rate=lr,
                device=self.device,
                use_episode_budget=self.use_episode_budget,
                with_wis=self.with_wis if self.with_wis is not None else True,
            )
        if self.mode in {"on-policy", "let-ac"}:
            return GeneralizedPG(
                n_node=n_node,
                time_budget=self.time_budget,
                learning_rate=lr,
                device=self.device,
                use_episode_budget=self.use_episode_budget,
            )
        raise ValueError(f"Unknown mode={self.mode}. Expect 'on-policy'|'off-policy'|'let-ac'.")

    def _build_critic(self, n_node: int, lr: float):
        if self.mode == "let-ac":
            self.with_critic = False
            return None
        if not self.with_critic:
            return None
        if self.mode == "on-policy":
            return ExtendedVFA(
                n_node=n_node,
                time_budget=self.time_budget,
                learning_rate=lr,
                tau=0.1,
                device=self.device,
                loss_type=self.loss_type,
                use_episode_budget=self.use_episode_budget,
            )
        if self.mode == "off-policy":
            return OffExtendedVFA(
                n_node=n_node,
                time_budget=self.time_budget,
                learning_rate=lr,
                tau=0.1,
                device=self.device,
                loss_type=self.loss_type,
                with_varcon=self.with_varcon if self.with_varcon is not None else True,
                use_episode_budget=self.use_episode_budget,
            )
        raise ValueError(f"Unknown mode={self.mode}.")

    def _build_buffer(self):
        if self.mode == "off-policy":
            return PrioritizedEpisodeReplayMemory(self.buffer_size)
        if self.mode in {"on-policy", "let-ac"}:
            return EpisodeReplayMemory(self.buffer_size)
        raise ValueError(f"Unknown mode={self.mode}.")

    @staticmethod
    def _to_scalar_log_prob(value: Any) -> torch.Tensor:
        if isinstance(value, torch.Tensor):
            return value.reshape(())
        return torch.as_tensor(float(value), dtype=torch.float32)

    def _teacher_action(self, epsilon: float) -> int:
        if random.random() <= float(epsilon):
            return int(random.choice(self.env.map_info.get_next_nodes(self.env.position)))

        path = self.env.LET_path[self.env.position - 1]
        if path is None or len(path) < 2:
            return int(random.choice(self.env.map_info.get_next_nodes(self.env.position)))
        return int(path[1])

    def _episode_success(self) -> bool:
        return bool(self.env.done == 1 and self.env.cost_time <= self.time_budget)

    def _push_transition(
        self,
        episode: EpisodeBuffer,
        state,
        action: int,
        next_state,
        mask,
        log_prob,
        cost: float,
        done: int,
    ) -> None:
        episode.push(
            state=state,
            action=action,
            next_state=next_state,
            travel_time=float(cost),
            mask=mask,
            prob=self._to_scalar_log_prob(log_prob).detach(),
            done=int(done),
        )

    def modify_time_budget(self, time_budget: float) -> None:
        self.time_budget = float(time_budget)
        self.policy.time_budget = self.time_budget
        if self.critic is not None:
            self.critic.time_budget = self.time_budget

    def _log(self, event: str, **fields: Any) -> None:
        if self.logger is not None:
            self.logger.log(event, **fields)
            return
        fallback_fields = dict(fields)
        if "tag" in fallback_fields:
            fallback_fields["eval_tag"] = fallback_fields.pop("tag")
        print(kv_line(event, **fallback_fields))

    def save(self, save_path: str) -> None:
        payload: Dict[str, Any] = {
            "meta": {
                "mode": self.mode,
                "time_budget": self.time_budget,
                "buffer_size": self.buffer_size,
                "with_critic": self.with_critic,
                "loss_type": self.loss_type,
                "with_wis": self.with_wis,
                "with_varcon": self.with_varcon,
            },
            "policy": self.policy.state_dict(),
        }
        if hasattr(self.policy, "optimizer"):
            payload["policy_opt"] = self.policy.optimizer.state_dict()
        if self.critic is not None:
            payload["critic"] = self.critic.state_dict()
            if hasattr(self.critic, "opt"):
                payload["critic_opt"] = self.critic.opt.state_dict()

        folder = os.path.dirname(save_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        torch.save(payload, save_path)

    def load(self, load_path: str, strict: bool = True, load_opt: bool = True) -> Dict[str, Any]:
        ckpt = torch.load(load_path, map_location=self.device)
        meta = ckpt.get("meta", {})

        self.policy.load_state_dict(ckpt["policy"], strict=strict)
        if load_opt and "policy_opt" in ckpt and hasattr(self.policy, "optimizer"):
            self.policy.optimizer.load_state_dict(ckpt["policy_opt"])

        if self.critic is not None and ckpt.get("critic") is not None:
            self.critic.load_state_dict(ckpt["critic"], strict=strict)
            if load_opt and "critic_opt" in ckpt and hasattr(self.critic, "opt"):
                self.critic.opt.load_state_dict(ckpt["critic_opt"])
        return meta

    def step(self, state):
        mask = self.env.get_agent_mask(one_hot=True)
        action, log_prob = self.policy.select_action(state, mask)
        if action in self.env.path:
            return self.LET_step(state)

        _, cost, done = self.env.step(action)
        next_state = build_state_ids_with_time(self.env, self.time_budget)
        return action, next_state, mask, self._to_scalar_log_prob(log_prob), done, float(cost)

    def LET_step(self, state, eps: float = 0.0):
        mask = self.env.get_agent_mask(one_hot=True)
        action = self._teacher_action(eps)
        log_prob = self.policy.get_log_prob(state, mask, action)
        _, cost, done = self.env.step(action)
        next_state = build_state_ids_with_time(self.env, self.time_budget)
        return action, next_state, mask, self._to_scalar_log_prob(log_prob), done, float(cost)

    def eval(self, num_eval: int, epi_size: int, tag: str = "eval", emit: bool = True):
        scores: List[float] = []
        policy_training = self.policy.training
        critic_training = self.critic.training if self.critic is not None else None
        self.policy.eval()
        if self.critic is not None:
            self.critic.eval()
        try:
            with torch.no_grad():
                for _ in range(int(num_eval)):
                    episode_scores = []
                    for _ in range(int(epi_size)):
                        self.env.reset()
                        state = build_state_ids_with_time(self.env, self.time_budget)
                        while True:
                            _action, state, _mask, _log_prob, done, _cost = self.step(state)
                            if done or self.env.cost_time > self.time_budget:
                                episode_scores.append(1.0 if self._episode_success() else 0.0)
                                break
                    scores.append(float(np.mean(episode_scores)) if episode_scores else 0.0)
        finally:
            self.policy.train(policy_training)
            if self.critic is not None and critic_training is not None:
                self.critic.train(critic_training)

        if emit:
            self._log(
                "eval",
                tag=tag,
                od=f"{int(self.env.origin)}->{int(self.env.destination)}",
                budget=float(self.time_budget),
                episodes=int(num_eval),
                epi_size=int(epi_size),
                n=int(len(scores)),
                mean=float(np.mean(scores)) if scores else 0.0,
                std=float(np.std(scores)) if scores else 0.0,
            )
        return scores

    def collect(
        self,
        batch_size: int = 100,
        use_teacher: bool = False,
        epsilon: float = 0.0,
    ) -> List[float]:
        scores: List[float] = []
        for _ in range(int(batch_size)):
            episode = EpisodeBuffer()
            self.env.reset()
            state = build_state_ids_with_time(self.env, self.time_budget)

            while True:
                if use_teacher:
                    action, next_state, mask, log_prob, done, cost = self.LET_step(state, eps=float(epsilon))
                else:
                    action, next_state, mask, log_prob, done, cost = self.step(state)

                self._push_transition(
                    episode=episode,
                    state=state,
                    action=action,
                    next_state=next_state,
                    mask=mask,
                    log_prob=log_prob,
                    cost=cost,
                    done=done,
                )
                state = next_state

                if done or len(self.env.path) > self.env.map_info.n_node or self.env.cost_time > self.time_budget:
                    scores.append(1.0 if self._episode_success() else 0.0)
                    break

            self.buffer.push(
                episode,
                float(self.env.cost_time),
                float(self.time_budget),
                int(self.env.origin),
                int(self.env.destination),
            )
        return scores

    def update(self, batch_size: int = 100, *, destination: int | None = None):
        if self.mode == "off-policy":
            return self._update_off_policy(int(batch_size), destination=destination)
        if self.mode == "on-policy":
            return self._update_on_policy(int(batch_size))
        if self.mode == "let-ac":
            return self._update_let_ac(int(batch_size))
        raise ValueError(f"Unknown mode={self.mode}.")

    def _update_off_policy(
        self,
        batch_size: int,
        *,
        destination: int | None = None,
    ) -> tuple[float, float]:
        del destination
        samples, indices = self.buffer.sample(int(batch_size))
        cur_log_probs = self.policy.get_cur_log_probs(samples)

        critic_loss = 0.0
        if self.critic is not None:
            stats, priorities = self.critic.learn(samples, cur_log_probs=cur_log_probs)
            critic_loss = float(stats.loss)
            self.buffer.update_priorities(indices, priorities)

        policy_loss = self.policy.learn(samples, critic=self.critic, cur_log_probs=cur_log_probs)
        return float(policy_loss), critic_loss

    def _update_on_policy(self, batch_size: int) -> tuple[float, float]:
        samples = self.buffer.sample(int(batch_size))

        critic_loss = 0.0
        if self.critic is not None:
            stats = self.critic.learn(samples)
            critic_loss = float(stats.loss)

        policy_loss = self.policy.learn(samples, critic=self.critic, now_prob=True)
        return float(policy_loss), critic_loss

    def _update_let_ac(self, batch_size: int) -> tuple[float, float]:
        samples = self.buffer.sample(int(batch_size))
        policy_loss = self.policy.learn(samples, critic=None, now_prob=True)
        return float(policy_loss), 0.0

    def warm_start(
        self,
        num_train: int = 100,
        batch_size: int = 100,
        epsilon: float = 0.0,
        collect_episodes: int | None = None,
    ) -> None:
        warm_collect_episodes = int(self.buffer_size if collect_episodes is None else collect_episodes)
        self._log(
            "warm_start",
            phase="start",
            od=f"{int(self.env.origin)}->{int(self.env.destination)}",
            buffer_size=int(self.buffer_size),
            collect_episodes=warm_collect_episodes,
            updates=int(num_train),
            batch_size=int(batch_size),
            epsilon=float(epsilon),
        )

        self.buffer.clear()
        teacher_scores = self.collect(
            batch_size=warm_collect_episodes,
            use_teacher=True,
            epsilon=float(epsilon),
        )

        policy_losses: List[float] = []
        critic_losses: List[float] = []
        for _ in range(int(num_train)):
            policy_loss, critic_loss = self.update(batch_size=int(batch_size))
            policy_losses.append(float(policy_loss))
            critic_losses.append(float(critic_loss))

        self._log(
            "warm_start",
            phase="done",
            teacher_success=float(np.mean(teacher_scores)) if teacher_scores else 0.0,
            p_loss=float(np.mean(policy_losses)) if policy_losses else 0.0,
            c_loss=float(np.mean(critic_losses)) if critic_losses else 0.0,
        )

    def supervised_warm_start(self, num_train: int = 100) -> None:
        self._log(
            "supervised_warm_start",
            phase="start",
            od=f"{int(self.env.origin)}->{int(self.env.destination)}",
            updates=int(num_train),
        )

        optimizer = optim.Adam(self.policy.policy.parameters(), lr=0.01)
        old_position = int(self.env.position)
        old_cost_time = float(self.env.cost_time)
        data_list = []
        label_list = []

        for index in range(int(self.env.map_info.n_node)):
            self.env.position = index + 1
            if self.env.position == self.env.destination:
                continue

            path = self.env.LET_path[index]
            if path is None or len(path) < 2:
                continue

            self.env.cost_time = 0.0
            budget = float(self.env.LET_cost[index]) * random.random()
            state_vector = build_state_ids_with_time(self.env, budget)
            label = torch.as_tensor(int(path[1]) - 1, dtype=torch.long, device=self.device)

            data_list.append(state_vector)
            label_list.append(label)

        self.env.position = old_position
        self.env.cost_time = old_cost_time
        if not data_list:
            self._log("supervised_warm_start", phase="skip", reason="no_training_data")
            return

        state_tensor = torch.as_tensor(np.asarray(data_list), dtype=torch.float32, device=self.device)
        labels = torch.stack(label_list, dim=0).view(-1)

        for _ in range(int(num_train)):
            logits = self.policy.policy(state_tensor)
            loss = F.cross_entropy(logits, labels)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        self._log("supervised_warm_start", phase="done")

    def train(
        self,
        num_train: int,
        collect_batch_size: int = 100,
        update_batch_size: int = 100,
        with_eval: bool = False,
        int_eval: int = 10,
        eval_fn: Callable[[int], float] | None = None,
        early_stop: EarlyStopController | None = None,
        on_best: Callable[[int, float], None] | None = None,
    ):
        raw_interval = int(int_eval)
        if with_eval and raw_interval <= 0:
            raise ValueError("`int_eval` must be positive when `with_eval=True`.")
        log_interval = max(1, raw_interval)
        eval_interval = log_interval
        if eval_fn is not None and not with_eval:
            raise ValueError("`eval_fn` requires `with_eval=True`.")
        if early_stop is not None and early_stop.enabled and not with_eval:
            raise ValueError("Early stop requires `with_eval=True`.")
        if early_stop is not None and early_stop.enabled and eval_fn is None:
            raise ValueError("Early stop requires an explicit `eval_fn`.")

        if int(num_train) <= 0:
            scores = self.collect(batch_size=int(collect_batch_size), use_teacher=False)
            return {
                "pi_score": [],
                "p_losses": [],
                "c_losses": [],
                "eval_metrics": [],
                "score_mean": float(np.mean(scores)) if scores else 0.0,
                "p_loss_mean": 0.0,
                "c_loss_mean": 0.0,
                "best_metric": 0.0,
                "best_step": 0,
                "epochs_ran": 0,
                "stopped_early": False,
            }

        best_score = 0.0
        score_curve: List[float] = []
        policy_losses: List[float] = []
        critic_losses: List[float] = []
        eval_metrics: List[float] = []
        stopped_early = False
        epochs_ran = 0

        for episode_index in range(int(num_train)):
            step_index = episode_index + 1
            scores = self.collect(batch_size=int(collect_batch_size), use_teacher=False)
            policy_loss, critic_loss = self.update(batch_size=int(update_batch_size))

            score_mean = float(np.mean(scores)) if scores else 0.0
            if scores:
                best_score = max(best_score, float(max(scores)))

            score_curve.append(score_mean)
            policy_losses.append(float(policy_loss))
            critic_losses.append(float(critic_loss))
            epochs_ran = step_index

            eval_metric = None
            should_eval = bool(with_eval) and (step_index % eval_interval == 0)
            if should_eval:
                if eval_fn is None:
                    eval_metric = float(mean_score(self.eval(10, 100, tag="train_eval")))
                else:
                    eval_metric = float(eval_fn(step_index))
                eval_metrics.append(eval_metric)

                if early_stop is not None:
                    improved, should_stop = early_stop.update(step_index, eval_metric)
                    if improved and on_best is not None:
                        on_best(step_index, eval_metric)
                    if should_stop:
                        stopped_early = True

            should_log = step_index % log_interval == 0
            if should_log:
                train_payload: Dict[str, Any] = {
                    "step": f"{step_index}/{int(num_train)}",
                    "success": score_mean,
                    "best": best_score,
                    "p_loss": policy_losses[-1],
                    "c_loss": critic_losses[-1],
                }
                if eval_metric is not None:
                    train_payload["eval_metric"] = float(eval_metric)
                if early_stop is not None and early_stop.best_step > 0:
                    train_payload.update(early_stop.status())
                self._log("train", **train_payload)

            if stopped_early:
                self._log(
                    "early_stop",
                    step=f"{step_index}/{int(num_train)}",
                    metric=float(eval_metric) if eval_metric is not None else 0.0,
                    best_metric=float(early_stop.best_metric),
                    best_step=int(early_stop.best_step),
                    patience_used=int(early_stop.stale_steps),
                    patience=int(early_stop.patience),
                )
                break

        result = {
            "pi_score": score_curve,
            "p_losses": policy_losses,
            "c_losses": critic_losses,
            "eval_metrics": eval_metrics,
            "score_mean": float(np.mean(score_curve)) if score_curve else 0.0,
            "p_loss_mean": float(np.mean(policy_losses)) if policy_losses else 0.0,
            "c_loss_mean": float(np.mean(critic_losses)) if critic_losses else 0.0,
            "best_metric": 0.0 if early_stop is None or early_stop.best_step <= 0 else float(early_stop.best_metric),
            "best_step": 0 if early_stop is None else int(early_stop.best_step),
            "epochs_ran": int(epochs_ran),
            "stopped_early": bool(stopped_early),
        }
        if self.clear_buffer_end:
            self.buffer.clear()
        return result
