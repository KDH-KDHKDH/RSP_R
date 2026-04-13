from __future__ import annotations

import csv
from pathlib import Path
from typing import List, Mapping

import numpy as np

from gp4_r.eval.network import Edge, RoutingGraph, ensure_reachable, make_simple_graph


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent


def _repo_path(path_text: str) -> Path:
    candidate = Path(path_text)
    if candidate.is_absolute():
        return candidate
    return (REPO_ROOT / candidate).resolve()


def _parse_tntp_net_file(path: Path) -> tuple[List[Edge], np.ndarray]:
    if not path.is_file():
        raise ValueError(f"missing network file: {path}")
    edges: List[Edge] = []
    edge_id = 0
    with path.open("r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("<") or line.startswith("~"):
                continue
            line = line.replace(";", " ")
            parts = line.split()
            if len(parts) < 6:
                continue
            try:
                src = int(float(parts[0]))
                dst = int(float(parts[1]))
                free_flow_time = float(parts[4])
            except ValueError:
                continue
            mean = max(free_flow_time, 1e-6)
            var = max(0.1 * mean, 1e-6)
            edges.append(Edge(edge_id=edge_id, src=src, dst=dst, mean=mean, var=var))
            edge_id += 1
    if not edges:
        raise ValueError(f"no edges parsed from network file: {path}")
    covariance_matrix = np.diag([edge.var for edge in edges]).astype(float)
    return edges, covariance_matrix


def _parse_canonical_edges_csv(path: Path) -> tuple[List[Edge], np.ndarray]:
    if not path.is_file():
        raise ValueError(f"missing network file: {path}")
    edges: List[Edge] = []
    seen_edge_ids: set[int] = set()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"canonical edges csv missing header: {path}")
        required = {"edge_id", "from", "to", "cost_mean", "cost_var"}
        if not required.issubset(set(reader.fieldnames)):
            raise ValueError(
                f"canonical edges csv missing required columns {sorted(required)}: {path}"
            )
        for row in reader:
            edge_id_raw = int(str(row["edge_id"]))
            if edge_id_raw in seen_edge_ids:
                raise ValueError(f"duplicate edge_id found in canonical edges csv: {edge_id_raw}")
            seen_edge_ids.add(edge_id_raw)
            src = int(str(row["from"]))
            dst = int(str(row["to"]))
            mean = max(float(str(row["cost_mean"])), 1e-6)
            var = max(float(str(row["cost_var"])), 1e-6)
            edges.append(
                Edge(
                    edge_id=edge_id_raw - 1,
                    src=src,
                    dst=dst,
                    mean=mean,
                    var=var,
                )
            )
    if not edges:
        raise ValueError(f"no edges parsed from canonical edges csv: {path}")
    covariance_matrix = np.diag([edge.var for edge in edges]).astype(float)
    return edges, covariance_matrix


def load_graph(config: Mapping[str, object]) -> RoutingGraph:
    map_name = str(config.get("map_name", "sioux")).strip()
    origin = int(config.get("origin", 1))
    destination = int(config.get("destination", 24))

    if map_name == "simple":
        graph = make_simple_graph(origin=origin, destination=destination)
        ensure_reachable(graph)
        return graph

    if map_name not in {"sioux", "chengdu", "anaheim"}:
        raise ValueError(f"unsupported map_name: {map_name}")

    net_path_text = str(config.get("network_path", "")).strip()
    if not net_path_text:
        raise ValueError("sioux scenario missing network_path")
    variance_source = str(config.get("variance_source", "canonical_edge_var")).strip()
    if variance_source != "canonical_edge_var":
        raise ValueError(
            "GP4_R formal runs only support variance_source=canonical_edge_var. "
            f"got {variance_source!r}"
        )
    net_path = _repo_path(net_path_text)
    if net_path.suffix.lower() == ".csv":
        edges, covariance_matrix = _parse_canonical_edges_csv(net_path)
    else:
        edges, covariance_matrix = _parse_tntp_net_file(net_path)
    graph = RoutingGraph(
        origin=origin,
        destination=destination,
        edges=edges,
        graph_name=map_name,
        covariance_matrix=covariance_matrix,
        variance_source=variance_source,
    )
    ensure_reachable(graph)
    return graph
