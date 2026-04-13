from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
import math
import random


@dataclass(frozen=True)
class Edge:
    edge_id: int
    origin: int
    destination: int
    mean_cost: float
    std_cost: float


@dataclass(frozen=True)
class NetworkData:
    network_path: str
    node_count: int
    edge_count: int
    edges: tuple[Edge, ...]


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent
POSITIVE_SAMPLE_MAX_ATTEMPTS = 1024


def _resolve_network_path(path_like: str) -> Path:
    path = Path(path_like)
    if path.is_absolute():
        return path
    candidate_project = PROJECT_ROOT / path
    candidate_repo = REPO_ROOT / path
    if candidate_project.exists():
        return candidate_project.resolve()
    if candidate_repo.exists():
        return candidate_repo.resolve()
    return candidate_repo.resolve()


def _safe_int(value: str, *, field: str) -> int:
    try:
        parsed = int(float(value))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid integer for {field}: {value}") from exc
    return parsed


def _safe_float(value: str, *, field: str) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid float for {field}: {value}") from exc
    if not math.isfinite(parsed):
        raise ValueError(f"non-finite float for {field}: {value}")
    return parsed


def _parse_root_canonical_csv(path: Path) -> NetworkData:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        required_columns = {"edge_id", "from", "to", "cost_mean", "cost_std", "cost_var"}
        header = set(reader.fieldnames or [])
        missing = sorted(required_columns - header)
        if missing:
            raise ValueError(f"canonical csv missing required columns: {missing}")

        edges: list[Edge] = []
        edge_ids: set[int] = set()
        max_node = 0
        for row in reader:
            if not row:
                continue
            edge_id = _safe_int(row.get("edge_id", ""), field="edge_id")
            origin = _safe_int(row.get("from", ""), field="origin")
            destination = _safe_int(row.get("to", ""), field="destination")
            mean_cost = _safe_float(row.get("cost_mean", ""), field="mean_cost")
            std_cost = _safe_float(row.get("cost_std", ""), field="cost_std")
            cost_var = _safe_float(row.get("cost_var", ""), field="cost_var")
            if edge_id in edge_ids:
                raise ValueError(f"duplicate edge_id detected: {edge_id}")
            if origin <= 0 or destination <= 0:
                raise ValueError(f"node ids must be positive, got ({origin}, {destination})")
            if mean_cost <= 0:
                raise ValueError(f"mean_cost must be > 0, got {mean_cost}")
            if std_cost <= 0:
                raise ValueError(f"cost_std must be > 0 for edge {edge_id}, got {std_cost}")
            if cost_var <= 0:
                raise ValueError(f"cost_var must be > 0 for edge {edge_id}, got {cost_var}")
            edges.append(
                Edge(
                    edge_id=edge_id,
                    origin=origin,
                    destination=destination,
                    mean_cost=mean_cost,
                    std_cost=std_cost,
                )
            )
            edge_ids.add(edge_id)
            max_node = max(max_node, origin, destination)

    if not edges:
        raise ValueError("canonical csv contains no edges")
    return NetworkData(
        network_path=path.as_posix(),
        node_count=max_node,
        edge_count=len(edges),
        edges=tuple(edges),
    )


def load_network_data(
    *,
    network_path: str,
    dataset_mode: str,
    rsp_parameter: float,
) -> NetworkData:
    if rsp_parameter <= 0:
        raise ValueError(f"rsp_parameter must be > 0, got {rsp_parameter}")
    resolved = _resolve_network_path(network_path)
    if not resolved.is_file():
        raise FileNotFoundError(f"network file not found: {resolved.as_posix()}")
    suffix = resolved.suffix.lower()
    if dataset_mode == "root_siouxfalls_canonical_edges":
        if suffix != ".csv":
            raise ValueError(f"unsupported network file format for {dataset_mode}: {suffix}")
        return _parse_root_canonical_csv(resolved)
    if dataset_mode == "root_chengdu_canonical_edges":
        if suffix != ".csv":
            raise ValueError(f"unsupported network file format for {dataset_mode}: {suffix}")
        return _parse_root_canonical_csv(resolved)
    if dataset_mode == "root_anaheim_canonical_edges":
        if suffix != ".csv":
            raise ValueError(f"unsupported network file format for {dataset_mode}: {suffix}")
        return _parse_root_canonical_csv(resolved)
    raise ValueError(f"unsupported dataset_mode: {dataset_mode}")


def sample_total_travel_time(
    *,
    path_edges: Iterable[Edge],
    seed: int,
    sample_count: int,
) -> list[float]:
    if sample_count <= 0:
        raise ValueError(f"sample_count must be > 0, got {sample_count}")
    rng = random.Random(seed)
    results: list[float] = []
    edges = list(path_edges)
    if not edges:
        return results
    for _ in range(sample_count):
        total = 0.0
        for edge in edges:
            # Fail loud for degenerate variance.
            if edge.std_cost <= 0:
                raise ValueError(f"invalid std_cost for edge {edge.edge_id}: {edge.std_cost}")
            draw = -1.0
            attempts = 0
            while draw <= 0:
                draw = rng.gauss(edge.mean_cost, edge.std_cost)
                attempts += 1
                if attempts >= POSITIVE_SAMPLE_MAX_ATTEMPTS and draw <= 0:
                    raise ValueError(
                        "failed to draw positive travel time after "
                        f"{POSITIVE_SAMPLE_MAX_ATTEMPTS} attempts for edge {edge.edge_id}"
                    )
            total += draw
        results.append(total)
    return results
