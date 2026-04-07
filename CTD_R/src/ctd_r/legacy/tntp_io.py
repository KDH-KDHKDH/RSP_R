from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import random
import re


@dataclass(frozen=True)
class TntpEdge:
    init_node: int
    term_node: int
    capacity: float
    length: float
    free_flow_time: float


@dataclass(frozen=True)
class TntpNetwork:
    node_count: int
    link_count: int
    zone_count: int
    edges: tuple[TntpEdge, ...]
    source_path: Path


@dataclass(frozen=True)
class TntpTrips:
    zone_count: int
    total_od_flow: float
    demand: dict[int, dict[int, float]]
    source_path: Path


def load_tntp_network(network_path: Path) -> TntpNetwork:
    resolved_path = network_path.resolve()
    node_count = 0
    link_count = 0
    zone_count = 0
    edges: list[TntpEdge] = []
    in_data_section = False

    for raw_line in resolved_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("<NUMBER OF ZONES>"):
            zone_count = int(line.split(">")[1].strip())
            continue
        if line.startswith("<NUMBER OF NODES>"):
            node_count = int(line.split(">")[1].strip())
            continue
        if line.startswith("<NUMBER OF LINKS>"):
            link_count = int(line.split(">")[1].strip())
            continue
        if line.startswith("<END OF METADATA>"):
            in_data_section = True
            continue
        if not in_data_section or line.startswith("~"):
            continue
        tokens = [token for token in line.replace(";", "").split() if token]
        if len(tokens) < 5:
            continue
        edges.append(
            TntpEdge(
                init_node=int(tokens[0]),
                term_node=int(tokens[1]),
                capacity=float(tokens[2]),
                length=float(tokens[3]),
                free_flow_time=float(tokens[4]),
            )
        )

    if len(edges) != link_count:
        raise ValueError(f"expected {link_count} links, found {len(edges)} in {resolved_path}")
    return TntpNetwork(
        node_count=node_count,
        link_count=link_count,
        zone_count=zone_count,
        edges=tuple(edges),
        source_path=resolved_path,
    )


def load_tntp_trips(trips_path: Path) -> TntpTrips:
    resolved_path = trips_path.resolve()
    zone_count = 0
    total_od_flow = 0.0
    demand: dict[int, dict[int, float]] = {}
    current_origin: int | None = None

    for raw_line in resolved_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("<NUMBER OF ZONES>"):
            zone_count = int(line.split(">")[1].strip())
            continue
        if line.startswith("<TOTAL OD FLOW>"):
            total_od_flow = float(line.split(">")[1].strip())
            continue
        if line.startswith("Origin"):
            current_origin = int(line.split()[1])
            demand[current_origin] = {}
            continue
        if current_origin is None or line.startswith("<"):
            continue
        for destination_token, flow_token in re.findall(r"(\d+)\s*:\s*([0-9.]+)", line):
            demand[current_origin][int(destination_token)] = float(flow_token)

    return TntpTrips(
        zone_count=zone_count,
        total_od_flow=total_od_flow,
        demand=demand,
        source_path=resolved_path,
    )


def generate_sigma_values(network: TntpNetwork, nu: float, seed: int) -> tuple[float, ...]:
    if nu <= 0.0:
        raise ValueError(f"nu must be positive, got {nu}")
    rng = random.Random(seed)
    return tuple(rng.uniform(0.0, nu) * edge.free_flow_time for edge in network.edges)
