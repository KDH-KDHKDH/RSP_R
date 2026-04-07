from __future__ import annotations

from dataclasses import dataclass
import math
import random
from pathlib import Path
from typing import Callable

import numpy as np
import torch
import torch.nn as nn

from ge_ddrl_r.eval.io import Edge, NetworkData
from ge_ddrl_r.algo.upstream_ge import embedding_similarity


EmbeddingLookup = Callable[[int], np.ndarray]


@dataclass(frozen=True)
class PolicyStep:
    from_node: int
    to_node: int
    edge_id: int
    score: float
    expected_value: float
    quantile_p10: float
    quantile_p50: float
    quantile_p90: float


class _TorchQuantileScorer(nn.Module):
    def __init__(self, feature_dim: int, hidden_dim: int, num_quantiles: int, seed: int | None = None) -> None:
        super().__init__()
        if seed is not None:
            torch.manual_seed(seed)
        self.num_quantiles = num_quantiles
        self.net = nn.Sequential(
            nn.Linear(feature_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, num_quantiles),
        )
        with torch.no_grad():
            for module in self.net.modules():
                if isinstance(module, nn.Linear):
                    nn.init.xavier_uniform_(module.weight, gain=0.5)
                    nn.init.zeros_(module.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def _adjacency(network: NetworkData) -> dict[int, list[Edge]]:
    table: dict[int, list[Edge]] = {}
    for edge in network.edges:
        table.setdefault(edge.origin, []).append(edge)
    return table


def _distance_to_destination(network: NetworkData, destination: int) -> dict[int, float]:
    reverse: dict[int, list[Edge]] = {}
    for edge in network.edges:
        reverse.setdefault(edge.destination, []).append(edge)

    import heapq

    dist: dict[int, float] = {destination: 0.0}
    heap: list[tuple[float, int]] = [(0.0, destination)]
    while heap:
        curr, node = heapq.heappop(heap)
        if curr > dist.get(node, math.inf):
            continue
        for edge in reverse.get(node, []):
            candidate = curr + edge.mean_cost
            if candidate < dist.get(edge.origin, math.inf):
                dist[edge.origin] = candidate
                heapq.heappush(heap, (candidate, edge.origin))
    return dist


def _quantile(values: np.ndarray, q: float) -> float:
    if values.size == 0:
        raise ValueError("cannot compute quantile for empty array")
    return float(np.quantile(values, q))


def _build_feature_vector(
    *,
    edge: Edge,
    destination: int,
    embedding_lookup: EmbeddingLookup,
    dist_to_dest: dict[int, float],
    rsp_parameter: float,
) -> np.ndarray:
    remain = dist_to_dest.get(edge.destination)
    if remain is None:
        return np.asarray([], dtype=np.float64)
    from_emb = embedding_lookup(edge.origin)
    to_emb = embedding_lookup(edge.destination)
    dest_emb = embedding_lookup(destination)
    align_next = embedding_similarity(to_emb, dest_emb)
    align_progress = embedding_similarity(from_emb, to_emb)
    base_feature = np.asarray(
        [
            float(edge.mean_cost),
            float(edge.std_cost),
            float(remain),
            float(rsp_parameter),
            float(align_next),
            float(align_progress),
        ],
        dtype=np.float64,
    )
    return np.concatenate([base_feature, from_emb, to_emb, dest_emb], axis=0)


def _edge_value_quantiles_numpy(
    *,
    edge: Edge,
    destination: int,
    embedding_lookup: EmbeddingLookup,
    dist_to_dest: dict[int, float],
    rsp_parameter: float,
    num_quantiles: int,
) -> tuple[np.ndarray, float]:
    if num_quantiles <= 1:
        raise ValueError(f"num_quantiles must be > 1, got {num_quantiles}")
    remain = dist_to_dest.get(edge.destination)
    if remain is None:
        return np.asarray([], dtype=np.float64), float("-inf")
    from_emb = embedding_lookup(edge.origin)
    to_emb = embedding_lookup(edge.destination)
    dest_emb = embedding_lookup(destination)
    align_next = embedding_similarity(to_emb, dest_emb)
    align_progress = embedding_similarity(from_emb, to_emb)

    taus = np.linspace(0.0, 1.0, num_quantiles + 2, dtype=np.float64)[1:-1]
    base = -(edge.mean_cost + remain)
    spread = edge.std_cost * (0.35 + 0.15 * rsp_parameter)
    centered = (taus - 0.5) * 2.0
    quantiles = (
        base
        + 0.05 * align_next
        + 0.02 * align_progress
        - 0.01 * rsp_parameter * edge.std_cost
        + centered * spread
    )
    expected = float(np.mean(quantiles))
    return quantiles.astype(np.float64), expected


def _edge_value_quantiles(
    *,
    scorer_backend: str,
    scorer: _TorchQuantileScorer | None,
    edge: Edge,
    destination: int,
    embedding_lookup: EmbeddingLookup,
    dist_to_dest: dict[int, float],
    rsp_parameter: float,
    num_quantiles: int,
) -> tuple[np.ndarray, float]:
    if scorer_backend == "numpy_shell":
        return _edge_value_quantiles_numpy(
            edge=edge,
            destination=destination,
            embedding_lookup=embedding_lookup,
            dist_to_dest=dist_to_dest,
            rsp_parameter=rsp_parameter,
            num_quantiles=num_quantiles,
        )
    if scorer_backend == "torch_shell":
        if scorer is None:
            raise ValueError("torch_shell scorer is not initialized")
        features = _build_feature_vector(
            edge=edge,
            destination=destination,
            embedding_lookup=embedding_lookup,
            dist_to_dest=dist_to_dest,
            rsp_parameter=rsp_parameter,
        )
        if features.size == 0:
            return np.asarray([], dtype=np.float64), float("-inf")
        with torch.no_grad():
            x = torch.tensor(features, dtype=torch.float32).unsqueeze(0)
            quantiles = scorer(x).squeeze(0).cpu().numpy().astype(np.float64)
        expected = float(np.mean(quantiles))
        return quantiles, expected
    raise ValueError(f"unsupported scorer_backend: {scorer_backend}")


def run_upstream_fqf_shell(
    *,
    network: NetworkData,
    origin: int,
    destination: int,
    embedding_lookup: EmbeddingLookup,
    rsp_parameter: float,
    seed: int,
    num_quantiles: int,
    scorer_backend: str,
    scorer_checkpoint_mode: str,
    scorer_checkpoint_path: str | None,
) -> tuple[list[int], list[Edge], list[PolicyStep], float]:
    if origin == destination:
        raise ValueError(f"origin must differ from destination: {origin}")
    allowed_scorers = {"numpy_shell", "torch_shell"}
    if scorer_backend not in allowed_scorers:
        raise ValueError(f"unsupported scorer_backend: {scorer_backend}")
    allowed_modes = {"off", "load", "save", "load_or_save"}
    if scorer_checkpoint_mode not in allowed_modes:
        raise ValueError(f"unsupported scorer_checkpoint_mode: {scorer_checkpoint_mode}")
    adjacency = _adjacency(network)
    dist_to_dest = _distance_to_destination(network, destination)
    if origin not in dist_to_dest:
        raise ValueError(f"destination unreachable from origin: {origin} -> {destination}")

    rng = random.Random(seed)
    current = origin
    nodes = [origin]
    selected_edges: list[Edge] = []
    decision_trace: list[PolicyStep] = []
    visited: set[int] = {origin}
    max_steps = max(network.edge_count, 1)
    scorer: _TorchQuantileScorer | None = None
    if scorer_backend == "torch_shell":
        sample_node = destination if destination <= network.node_count else origin
        sample_embedding = embedding_lookup(sample_node)
        feature_dim = 6 + sample_embedding.size * 3
        scorer = _TorchQuantileScorer(feature_dim=feature_dim, hidden_dim=32, num_quantiles=num_quantiles, seed=seed)
        if scorer_checkpoint_mode in {"load", "load_or_save"} and scorer_checkpoint_path:
            checkpoint_file = Path(scorer_checkpoint_path)
            if checkpoint_file.is_file():
                payload = torch.load(checkpoint_file, map_location="cpu")
                if not isinstance(payload, dict):
                    raise ValueError(f"invalid torch scorer checkpoint payload: {checkpoint_file.as_posix()}")
                model_state = payload.get("model_state")
                if not isinstance(model_state, dict):
                    raise ValueError(f"checkpoint missing model_state: {checkpoint_file.as_posix()}")
                scorer.load_state_dict(model_state, strict=True)
            elif scorer_checkpoint_mode == "load":
                raise FileNotFoundError(f"torch scorer checkpoint not found: {checkpoint_file.as_posix()}")

    for _ in range(max_steps):
        if current == destination:
            break
        candidates = adjacency.get(current, [])
        if not candidates:
            raise ValueError(f"upstream_fqf_shell dead-end at node={current}")
        scored: list[tuple[float, float, int, Edge, np.ndarray]] = []
        let_fallback: tuple[float, int, Edge] | None = None
        for edge in candidates:
            remain = dist_to_dest.get(edge.destination)
            if remain is not None:
                candidate_cost = edge.mean_cost + remain
                let_item = (candidate_cost, edge.edge_id, edge)
                if let_fallback is None or let_item < let_fallback:
                    let_fallback = let_item
            # avoid explicit cycles during policy rollout
            if edge.destination in visited and edge.destination != destination:
                continue
            quantiles, expected = _edge_value_quantiles(
                scorer_backend=scorer_backend,
                scorer=scorer,
                edge=edge,
                destination=destination,
                embedding_lookup=embedding_lookup,
                dist_to_dest=dist_to_dest,
                rsp_parameter=rsp_parameter,
                num_quantiles=num_quantiles,
            )
            if quantiles.size == 0 or not np.isfinite(expected):
                continue
            # score == expected value in current shell to mimic E[Z] action selection.
            score = expected
            scored.append((score, expected, edge.edge_id, edge, quantiles))
        if not scored:
            if let_fallback is None:
                raise ValueError(f"upstream_fqf_shell no feasible action at node={current}")
            fallback_edge = let_fallback[2]
            fallback_quantiles, fallback_expected = _edge_value_quantiles_numpy(
                edge=fallback_edge,
                destination=destination,
                embedding_lookup=embedding_lookup,
                dist_to_dest=dist_to_dest,
                rsp_parameter=rsp_parameter,
                num_quantiles=num_quantiles,
            )
            if fallback_quantiles.size == 0:
                raise ValueError(f"upstream_fqf_shell fallback quantiles unavailable at node={current}")
            scored.append(
                (
                    float(fallback_expected),
                    float(fallback_expected),
                    fallback_edge.edge_id,
                    fallback_edge,
                    fallback_quantiles,
                )
            )
        scored.sort(key=lambda item: (item[0], -item[2]), reverse=True)
        top_score = scored[0][0]
        ties = [item for item in scored if abs(item[0] - top_score) <= 1e-12]
        choice = rng.choice(ties)
        chosen = choice[3]
        quantiles = choice[4]
        if chosen.destination in visited and chosen.destination != destination:
            safe_fallback: tuple[float, int, Edge] | None = None
            for edge in candidates:
                if edge.destination in visited and edge.destination != destination:
                    continue
                remain = dist_to_dest.get(edge.destination)
                if remain is None:
                    continue
                item = (edge.mean_cost + remain, edge.edge_id, edge)
                if safe_fallback is None or item < safe_fallback:
                    safe_fallback = item
            if safe_fallback is None:
                if let_fallback is None:
                    raise ValueError(f"upstream_fqf_shell cycle detected with no fallback at node={current}")
                chosen = let_fallback[2]
            else:
                chosen = safe_fallback[2]
            quantiles, expected = _edge_value_quantiles_numpy(
                edge=chosen,
                destination=destination,
                embedding_lookup=embedding_lookup,
                dist_to_dest=dist_to_dest,
                rsp_parameter=rsp_parameter,
                num_quantiles=num_quantiles,
            )
            choice = (float(expected), float(expected), chosen.edge_id, chosen, quantiles)

        selected_edges.append(chosen)
        decision_trace.append(
            PolicyStep(
                from_node=chosen.origin,
                to_node=chosen.destination,
                edge_id=chosen.edge_id,
                score=float(choice[0]),
                expected_value=float(choice[1]),
                quantile_p10=_quantile(quantiles, 0.10),
                quantile_p50=_quantile(quantiles, 0.50),
                quantile_p90=_quantile(quantiles, 0.90),
            )
            )
        current = chosen.destination
        nodes.append(current)
        visited.add(current)

    if current != destination:
        raise ValueError(f"upstream_fqf_shell exceeded max steps before destination: {origin}->{destination}")
    planned_mean_time = float(sum(edge.mean_cost for edge in selected_edges))
    if scorer_backend == "torch_shell" and scorer_checkpoint_mode in {"save", "load_or_save"} and scorer_checkpoint_path:
        checkpoint_file = Path(scorer_checkpoint_path)
        checkpoint_file.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "model_state": scorer.state_dict() if scorer is not None else {},
                "meta": {
                    "num_quantiles": num_quantiles,
                    "seed": seed,
                    "feature_note": "base6_plus_from_to_dest_embeddings",
                },
            },
            checkpoint_file,
        )
    return nodes, selected_edges, decision_trace, planned_mean_time
