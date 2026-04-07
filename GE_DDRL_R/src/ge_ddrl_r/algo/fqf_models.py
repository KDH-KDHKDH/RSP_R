from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn


def weight_init(layers: list[nn.Linear]) -> None:
    for layer in layers:
        nn.init.kaiming_normal_(layer.weight, nonlinearity="relu")


def weight_init_xavier(layers: list[nn.Linear]) -> None:
    for layer in layers:
        nn.init.xavier_uniform_(layer.weight, gain=0.01)


class FPN(nn.Module):
    def __init__(self, layer_size: int, seed: int, num_tau: int = 32, device: str = "cpu") -> None:
        super().__init__()
        torch.manual_seed(seed)
        self.num_tau = num_tau
        self.device = device
        self.ff = nn.Linear(layer_size, num_tau)
        self.softmax = nn.LogSoftmax(dim=1)
        weight_init_xavier([self.ff])

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        q = self.softmax(self.ff(x))
        q_probs = q.exp()
        taus = torch.cumsum(q_probs, dim=1)
        taus = torch.cat((torch.zeros((q.shape[0], 1)).to(self.device), taus), dim=1)
        taus_mid = (taus[:, :-1] + taus[:, 1:]).detach() / 2.0
        entropy = -(q * q_probs).sum(dim=-1, keepdim=True)
        return taus, taus_mid, entropy


class QVN(nn.Module):
    def __init__(self, input_size: int, output_size: int, layer_size: int, seed: int, N: int = 32, device: str = "cpu") -> None:
        super().__init__()
        torch.manual_seed(seed)
        self.input_size = input_size
        self.output_size = output_size
        self.N = N
        self.n_cos = N * 2
        self.layer_size = layer_size
        self.device = device
        self.pis = torch.FloatTensor([np.pi * i for i in range(1, self.n_cos + 1)]).view(1, 1, self.n_cos).to(device)
        self.head = nn.Linear(input_size, layer_size)
        self.cos_embedding = nn.Linear(self.n_cos, layer_size)
        self.ff_1 = nn.Linear(layer_size, layer_size)
        self.ff_2 = nn.Linear(layer_size, output_size)
        weight_init([self.head, self.ff_1])

    def calc_cos(self, taus: torch.Tensor) -> torch.Tensor:
        batch_size = taus.shape[0]
        n_tau = taus.shape[1]
        cos = torch.cos(taus.unsqueeze(-1) * self.pis)
        assert cos.shape == (batch_size, n_tau, self.n_cos)
        return cos

    def forward(self, input_tensor: torch.Tensor) -> torch.Tensor:
        return torch.relu(self.head(input_tensor))

    def get_quantiles(self, input_tensor: torch.Tensor, taus: torch.Tensor, embedding: torch.Tensor | None = None) -> torch.Tensor:
        x = self.forward(input_tensor) if embedding is None else embedding
        batch_size = x.shape[0]
        num_tau = taus.shape[1]
        cos = self.calc_cos(taus).view(batch_size * num_tau, self.n_cos)
        cos_x = torch.relu(self.cos_embedding(cos)).view(batch_size, num_tau, self.layer_size)
        x = (x.unsqueeze(1) * cos_x).view(batch_size * num_tau, self.layer_size)
        x = torch.relu(self.ff_1(x))
        out = self.ff_2(x)
        return out.view(batch_size, num_tau, 1)
