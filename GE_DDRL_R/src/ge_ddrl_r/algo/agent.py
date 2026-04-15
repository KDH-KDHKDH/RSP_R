from __future__ import annotations

from collections import deque, namedtuple
from dataclasses import dataclass
import random

import numpy as np
import torch
import torch.optim as optim
from torch.nn.utils import clip_grad_norm_

from ge_ddrl_r.algo.embedding import Path2Vec
from ge_ddrl_r.algo.env import RoutingEnv
from ge_ddrl_r.algo.fqf_models import FPN, QVN


@dataclass(frozen=True)
class TrainingHistoryEntry:
    episode: int
    fraction_loss: float
    quantile_loss: float
    average_score: float


class ReplayBuffer:
    def __init__(self, *, buffer_size: int, batch_size: int, seed: int, gamma: float, n_step: int, device: torch.device) -> None:
        self.device = device
        self.memory = deque(maxlen=buffer_size)
        self.batch_size = batch_size
        self.experience = namedtuple("Experience", field_names=["state", "action_vec", "reward", "next_state", "done"])
        self.gamma = gamma
        self.n_step = n_step
        self.seed = random.seed(seed)
        self.n_step_buffer = deque(maxlen=n_step)

    def add(self, state: int, action_vec: torch.Tensor, reward: float, next_state: int, done: int) -> None:
        self.n_step_buffer.append((state, action_vec, reward, next_state, done))
        if len(self.n_step_buffer) == self.n_step:
            self.memory.append(self.experience(*self.calc_multistep_return()))

    def calc_multistep_return(self) -> tuple[int, np.ndarray, float, int, int]:
        total_return = 0.0
        for idx in range(self.n_step):
            total_return += self.gamma ** idx * float(self.n_step_buffer[idx][2])
        action_vec = self.n_step_buffer[0][1].detach().cpu().numpy()
        return (
            int(self.n_step_buffer[0][0]),
            action_vec,
            float(total_return),
            int(self.n_step_buffer[-1][3]),
            int(self.n_step_buffer[-1][4]),
        )

    def sample(self) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
        experiences = random.sample(self.memory, k=self.batch_size)
        states = torch.from_numpy(np.stack([int(e.state) for e in experiences])).int().to(self.device)
        actions_vec = torch.from_numpy(np.vstack([e.action_vec for e in experiences])).float().to(self.device)
        rewards = torch.from_numpy(np.vstack([float(e.reward) for e in experiences])).float().to(self.device)
        next_states = torch.from_numpy(np.stack([int(e.next_state) for e in experiences])).int().to(self.device)
        dones = torch.from_numpy(np.vstack([int(e.done) for e in experiences]).astype(np.uint8)).float().to(self.device)
        return states, actions_vec, rewards, next_states, dones

    def __len__(self) -> int:
        return len(self.memory)


class DQNAgent:
    def __init__(
        self,
        *,
        input_size: int,
        layer_size: int,
        n_step: int,
        batch_size: int,
        buffer_size: int,
        learning_rate: float,
        tau: float,
        gamma: float,
        device: torch.device,
        embedding_model: Path2Vec,
        seed: int,
        num_quantiles: int,
    ) -> None:
        self.input_size = input_size
        self.seed = random.seed(seed)
        self.device = device
        self.tau = tau
        self.gamma = gamma
        self.batch_size = batch_size
        self.n_step = n_step
        self.entropy_coeff = 0.001
        self.num_quantiles = num_quantiles
        self.embedding_model = embedding_model

        self.qnetwork_local = QVN(input_size=input_size, output_size=1, layer_size=layer_size, seed=seed, device=str(device), N=num_quantiles).to(device)
        self.qnetwork_target = QVN(input_size=input_size, output_size=1, layer_size=layer_size, seed=seed, device=str(device), N=num_quantiles).to(device)
        self.optimizer = optim.Adam(self.qnetwork_local.parameters(), lr=learning_rate)
        self.fpn = FPN(layer_size=layer_size, seed=seed, num_tau=num_quantiles, device=str(device)).to(device)
        self.frac_optimizer = optim.RMSprop(self.fpn.parameters(), lr=learning_rate * 0.000001, alpha=0.95, eps=0.00001)
        self.memory = ReplayBuffer(
            buffer_size=buffer_size,
            batch_size=batch_size,
            seed=seed,
            gamma=gamma,
            n_step=n_step,
            device=device,
        )

    def action_encoder(self, env: RoutingEnv, action: tuple[int, int]) -> torch.Tensor:
        x = np.hstack(
            (
                self.embedding_model.get(int(action[0]) + 1),
                self.embedding_model.get(int(action[1]) + 1),
                self.embedding_model.get(env.termination),
            )
        )
        return torch.from_numpy(np.asarray(x, dtype=np.float32).reshape(-1)).float()

    def action_encoder_batch(self, env: RoutingEnv, actions: list[tuple[int, int]]) -> torch.Tensor:
        if not actions:
            raise ValueError("actions must be non-empty")
        rows = [
            np.asarray(
                np.hstack(
                    (
                        self.embedding_model.get(int(action[0]) + 1),
                        self.embedding_model.get(int(action[1]) + 1),
                        self.embedding_model.get(env.termination),
                    )
                ),
                dtype=np.float32,
            ).reshape(-1)
            for action in actions
        ]
        return torch.from_numpy(np.vstack(rows)).to(self.device)

    def step(self, env: RoutingEnv, state: int, action: tuple[int, int], reward: float, next_state: int, done: int) -> tuple[float | None, float | None]:
        action_vec = self.action_encoder(env, action)
        self.memory.add(state, action_vec, reward, next_state, done)
        if len(self.memory) > self.batch_size:
            experiences = self.memory.sample()
            frac_loss, loss = self.learn(env, experiences)
            return frac_loss, loss
        return None, None

    def calc_fraction_loss(self, full_quantiles: torch.Tensor, tau_quantiles: torch.Tensor, taus: torch.Tensor) -> torch.Tensor:
        gradients1 = tau_quantiles - full_quantiles[:, :-1]
        gradients2 = tau_quantiles - full_quantiles[:, 1:]
        flag_1 = tau_quantiles > torch.cat([full_quantiles[:, :1], tau_quantiles[:, :-1]], dim=1)
        flag_2 = tau_quantiles < torch.cat([tau_quantiles[:, 1:], full_quantiles[:, -1:]], dim=1)
        gradients = (
            torch.where(flag_1, gradients1, -gradients1) + torch.where(flag_2, gradients2, -gradients2)
        ).view(self.batch_size, tau_quantiles.shape[1])
        return (gradients * taus[:, 1:-1]).sum(dim=1).mean()

    def calculate_huber_loss(self, td_errors: torch.Tensor, kappa: float = 1.0) -> torch.Tensor:
        return torch.where(td_errors.abs() <= kappa, 0.5 * td_errors.pow(2), kappa * (td_errors.abs() - 0.5 * kappa))

    def _invalid_action_bundle(self) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
        neg_inf = torch.tensor([[-float("inf")]], dtype=torch.float32, device=self.device)
        fqf = torch.full((1, self.num_quantiles, 1), -float("inf"), dtype=torch.float32, device=self.device)
        taus_mid = torch.zeros((1, self.num_quantiles, 1), dtype=torch.float32, device=self.device)
        taus = torch.zeros((1, self.num_quantiles + 1, 1), dtype=torch.float32, device=self.device)
        return neg_inf, fqf, fqf.clone(), taus, taus_mid

    def get_optimal_action(
        self,
        env: RoutingEnv,
        state: int,
        *,
        is_plan: bool = False,
    ) -> tuple[tuple[int, int], float, torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
        if env.RSP_type != "LET":
            raise ValueError(f"unsupported rsp_type for DQNAgent: {env.RSP_type}")
        actions = env.get_actions(state)
        if not actions:
            raise ValueError(f"state has no outgoing actions: {state}")

        self.qnetwork_local.eval()
        action_values: list[tuple[float, tuple[int, int], torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]] = []
        with torch.no_grad():
            valid_actions = [action for action in actions if env.LET_plan[int(action[1])]]
            invalid_actions = [action for action in actions if not env.LET_plan[int(action[1])]]
            for action in invalid_actions:
                action_value, f_target, f_local, taus, taus_mid = self._invalid_action_bundle()
                action_values.append((float(action_value.item()), action, f_target, f_local, taus, taus_mid))

            if valid_actions:
                action_vec_batch = self.action_encoder_batch(env, valid_actions)
                features = self.qnetwork_local.forward(action_vec_batch)
                taus, taus_mid, _ = self.fpn(features)
                f_local = self.qnetwork_local.get_quantiles(action_vec_batch, taus_mid, features)
                f_sorted, _ = torch.sort(f_local, dim=1, descending=True)
                f_target = self.qnetwork_target.get_quantiles(action_vec_batch, taus_mid, features)
                action_value = ((taus[:, 1:].unsqueeze(-1) - taus[:, :-1].unsqueeze(-1)) * f_sorted).sum(1)
                for index, action in enumerate(valid_actions):
                    action_values.append(
                        (
                            float(action_value[index].item()),
                            action,
                            f_target[index : index + 1],
                            f_local[index : index + 1],
                            taus[index : index + 1],
                            taus_mid[index : index + 1],
                        )
                    )
        self.qnetwork_local.train()

        action_values.sort(key=lambda item: item[0], reverse=True)
        selected_score, selected_action, f_target, f_local, taus, taus_mid = action_values[0]
        if is_plan and int(selected_action[1]) + 1 in env.walk:
            fallback = env.get_dijkstra_action(state)
            selected_action = fallback
            selected_score = 0.0
        return selected_action, float(selected_score), f_target, f_local, taus, taus_mid

    def act(self, env: RoutingEnv, state: int, eps: float = 0.0) -> tuple[int, int]:
        actions = env.get_actions(state)
        if not actions:
            raise ValueError(f"state has no outgoing actions: {state}")
        if random.random() > eps:
            action, _, _, _, _, _ = self.get_optimal_action(env, state)
        else:
            action = actions[np.random.choice(len(actions))]
        while not env.LET_plan[int(action[1])]:
            action = actions[np.random.choice(len(actions))]
        return action

    def learn(self, env: RoutingEnv, experiences: tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]) -> tuple[float, float]:
        _, actions_vec, rewards, next_states, dones = experiences
        features = self.qnetwork_local.forward(actions_vec)
        taus, taus_mid, entropy = self.fpn(features.detach())
        expected_quantiles = self.qnetwork_local.get_quantiles(actions_vec, taus_mid, features)

        with torch.no_grad():
            tau_quantiles = self.qnetwork_local.get_quantiles(actions_vec, taus[:, 1:-1], features.detach())
        frac_loss = self.calc_fraction_loss(expected_quantiles.detach(), tau_quantiles, taus)
        frac_loss = frac_loss + self.entropy_coeff * entropy.mean()

        with torch.no_grad():
            next_quantiles = None
            for idx in range(len(next_states)):
                if not dones[idx]:
                    _, _, target_quantiles, _, _, _ = self.get_optimal_action(env, int(next_states[idx].cpu().item()))
                else:
                    target_quantiles = torch.zeros(1, self.num_quantiles, 1).to(self.device)
                next_quantiles = target_quantiles if next_quantiles is None else torch.cat((next_quantiles, target_quantiles))
            q_targets_next = next_quantiles.expand(self.batch_size, self.num_quantiles, 1).transpose(1, 2)
            q_targets = rewards.unsqueeze(-1) + (self.gamma ** self.n_step * q_targets_next * (1.0 - dones.unsqueeze(-1)))

        td_error = q_targets - expected_quantiles
        huber_loss = self.calculate_huber_loss(td_error, 1.0)
        quantile_loss = abs(taus_mid.unsqueeze(-1) - (td_error.detach() < 0).float()) * huber_loss
        loss = quantile_loss.sum(dim=1).mean(dim=1).mean()

        self.frac_optimizer.zero_grad()
        frac_loss.backward(retain_graph=True)
        self.frac_optimizer.step()

        self.optimizer.zero_grad()
        loss.backward()
        clip_grad_norm_(self.qnetwork_local.parameters(), 1.0)
        self.optimizer.step()

        self.soft_update(self.qnetwork_local, self.qnetwork_target)
        return float(frac_loss.detach().cpu().item()), float(loss.detach().cpu().item())

    def soft_update(self, local_model: torch.nn.Module, target_model: torch.nn.Module) -> None:
        for target_param, local_param in zip(target_model.parameters(), local_model.parameters()):
            target_param.data.copy_(self.tau * local_param.data + (1.0 - self.tau) * target_param.data)

    def all_train(
        self,
        *,
        env: RoutingEnv,
        episodes: int,
        origins: tuple[int, ...],
        epsilon_episodes: int,
        min_epsilon: float,
        progress_callback=None,
    ) -> list[TrainingHistoryEntry]:
        if not origins:
            raise ValueError("origins must be non-empty")
        scores: list[float] = []
        scores_window: deque[float] = deque(maxlen=100)
        history: list[TrainingHistoryEntry] = []
        eps = 1.0
        i_episode = 1
        origin_index = 0
        current_origin = int(origins[origin_index])
        state = env.reset(state=current_origin)
        score = 0.0

        while i_episode <= episodes:
            action = self.act(env=env, state=state, eps=eps)
            next_state, reward, done = env.step(action)
            frac_loss, loss = self.step(env, state, action, reward, next_state, done)
            state = next_state
            score += reward

            if i_episode < epsilon_episodes:
                eps = max(1.0 - (i_episode * (1.0 / max(epsilon_episodes, 1))), min_epsilon)
            else:
                eps = min_epsilon

            if done:
                scores_window.append(score)
                scores.append(score)
                if frac_loss is not None and loss is not None:
                    history.append(
                        TrainingHistoryEntry(
                            episode=i_episode,
                            fraction_loss=float(frac_loss),
                            quantile_loss=float(loss),
                            average_score=float(np.mean(scores_window)),
                        )
                    )
                if progress_callback is not None:
                    progress_callback(
                        {
                            "episode": int(i_episode),
                            "origin": current_origin,
                            "score": float(score),
                            "average_score": float(np.mean(scores_window)),
                            "epsilon": float(eps),
                            "fraction_loss": None if frac_loss is None else float(frac_loss),
                            "quantile_loss": None if loss is None else float(loss),
                            "replay_size": len(self.memory),
                        }
                    )
                if i_episode % 100 == 0:
                    self.embedding_model.soft_update(tau=0.01)
                i_episode += 1
                origin_index = (origin_index + 1) % len(origins)
                current_origin = int(origins[origin_index])
                state = env.reset(state=current_origin)
                score = 0.0
        return history

    def full_path(self, *, env: RoutingEnv, origin: int) -> tuple[float, list[int], list[float]]:
        env.reset(state=origin)
        state = origin
        decision_scores: list[float] = []
        done = 0
        while not done:
            action, score, _, _, _, _ = self.get_optimal_action(env, state, is_plan=True)
            state, _, done = env.step(action)
            decision_scores.append(float(score))
            if len(env.walk) > env.state_size:
                raise ValueError(f"policy rollout exceeded state_size for origin={origin}")
        return float(env.total_reward), list(env.walk), decision_scores
