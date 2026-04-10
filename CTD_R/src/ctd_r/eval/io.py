from __future__ import annotations

import csv
import math
import random
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TntpEdge:
    init_node: int
    term_node: int
    capacity: float
    length: float
    free_flow_time: float
    std_cost: float | None = None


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
    if resolved_path.suffix.lower() == ".csv":
        return _load_canonical_network_csv(resolved_path)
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
                std_cost=None,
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
    if resolved_path.suffix.lower() == ".csv":
        return _load_canonical_demand_csv(resolved_path)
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


def _load_canonical_network_csv(network_path: Path) -> TntpNetwork:
    edges: list[TntpEdge] = []
    node_ids: set[int] = set()
    with network_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"canonical network csv missing header: {network_path}")
        required = {"from", "to", "capacity", "length", "cost_mean"}
        if not required.issubset(set(reader.fieldnames)):
            raise ValueError(f"canonical network csv missing required columns {sorted(required)}: {network_path}")
        for row in reader:
            init_node = int(str(row["from"]))
            term_node = int(str(row["to"]))
            mean_cost = float(str(row["cost_mean"]))
            cost_std_raw = row.get("cost_std")
            cost_var_raw = row.get("cost_var")
            if cost_std_raw not in {None, ""}:
                std_cost = float(str(cost_std_raw))
            elif cost_var_raw not in {None, ""}:
                variance_value = float(str(cost_var_raw))
                if variance_value < 0.0:
                    raise ValueError(f"canonical network csv cost_var must be non-negative: {network_path}")
                std_cost = math.sqrt(variance_value)
            else:
                raise ValueError(f"canonical network csv requires cost_std or cost_var: {network_path}")
            if std_cost <= 0.0:
                raise ValueError(f"canonical network csv cost_std must be > 0: {network_path}")
            node_ids.add(init_node)
            node_ids.add(term_node)
            edges.append(
                TntpEdge(
                    init_node=init_node,
                    term_node=term_node,
                    capacity=float(str(row["capacity"])),
                    length=float(str(row["length"])),
                    free_flow_time=mean_cost,
                    std_cost=std_cost,
                )
            )
    if not edges:
        raise ValueError(f"canonical network csv has no edges: {network_path}")
    node_count = max(node_ids)
    return TntpNetwork(
        node_count=node_count,
        link_count=len(edges),
        zone_count=node_count,
        edges=tuple(edges),
        source_path=network_path,
    )


def _load_canonical_demand_csv(trips_path: Path) -> TntpTrips:
    demand: dict[int, dict[int, float]] = {}
    zone_ids: set[int] = set()
    total_od_flow = 0.0
    with trips_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"canonical demand csv missing header: {trips_path}")
        required = {"origin", "destination", "demand"}
        if not required.issubset(set(reader.fieldnames)):
            raise ValueError(f"canonical demand csv missing required columns {sorted(required)}: {trips_path}")
        for row in reader:
            origin = int(str(row["origin"]))
            destination = int(str(row["destination"]))
            demand_value = float(str(row["demand"]))
            demand.setdefault(origin, {})
            if destination in demand[origin]:
                raise ValueError(
                    f"duplicate demand row found for OD pair ({origin}, {destination}) in {trips_path}"
                )
            demand[origin][destination] = demand_value
            zone_ids.add(origin)
            zone_ids.add(destination)
            total_od_flow += demand_value
    if not demand:
        raise ValueError(f"canonical demand csv has no rows: {trips_path}")
    return TntpTrips(
        zone_count=max(zone_ids),
        total_od_flow=total_od_flow,
        demand=demand,
        source_path=trips_path,
    )


def generate_sigma_values(network: TntpNetwork, nu: float, seed: int) -> tuple[float, ...]:
    if nu <= 0.0:
        raise ValueError(f"nu must be positive, got {nu}")
    rng = random.Random(seed)
    return tuple(rng.uniform(0.0, nu) * edge.free_flow_time for edge in network.edges)


def load_canonical_sigma_values(network: TntpNetwork) -> tuple[float, ...]:
    sigma_values: list[float] = []
    for edge in network.edges:
        if edge.std_cost is None:
            raise ValueError("canonical sigma values require embedded std_cost on every edge")
        if edge.std_cost <= 0.0:
            raise ValueError(f"canonical std_cost must be > 0, got {edge.std_cost}")
        sigma_values.append(edge.std_cost)
    return tuple(sigma_values)
