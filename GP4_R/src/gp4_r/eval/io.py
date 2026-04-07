from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Mapping, Tuple

from gp4_r.eval.network import Edge, RoutingGraph, ensure_reachable, make_simple_graph


PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = PROJECT_ROOT.parent



def _repo_path(path_text: str) -> Path:
    candidate = Path(path_text)
    if candidate.is_absolute():
        return candidate
    return (REPO_ROOT / candidate).resolve()



def _parse_tntp_net_file(path: Path, *, variance_source: str) -> List[Edge]:
    if not path.is_file():
        raise ValueError(f"missing network file: {path}")
    variance_from_csv: Dict[Tuple[int, int], float] = {}
    if variance_source == "segac_csv_var":
        variance_from_csv = _load_variance_from_csv(
            _repo_path("GP4_R/data/sioux_network.csv"),
        )
    edges: List[Edge] = []
    edge_id = 0
    with path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("<") or line.startswith("~"):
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
            if variance_source == "segac_csv_var":
                if (src, dst) not in variance_from_csv:
                    raise ValueError(
                        f"variance missing in GP4_R/data/sioux_network.csv for edge ({src}, {dst})"
                    )
                var = max(float(variance_from_csv[(src, dst)]), 1e-6)
            elif variance_source == "tntp_surrogate":
                var = max(0.1 * mean, 1e-6)
            else:
                raise ValueError(f"unsupported variance_source: {variance_source}")
            edges.append(Edge(edge_id=edge_id, src=src, dst=dst, mean=mean, var=var))
            edge_id += 1
    if not edges:
        raise ValueError(f"no edges parsed from network file: {path}")
    return edges


def _parse_canonical_edges_csv(path: Path, *, variance_source: str) -> List[Edge]:
    if not path.is_file():
        raise ValueError(f"missing network file: {path}")
    variance_from_csv: Dict[Tuple[int, int], float] = {}
    if variance_source == "segac_csv_var":
        variance_from_csv = _load_variance_from_csv(
            _repo_path("GP4_R/data/sioux_network.csv"),
        )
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
            if variance_source == "canonical_edge_var":
                var = max(float(str(row["cost_var"])), 1e-6)
            elif variance_source == "segac_csv_var":
                if (src, dst) not in variance_from_csv:
                    raise ValueError(
                        f"variance missing in GP4_R/data/sioux_network.csv for edge ({src}, {dst})"
                    )
                var = max(float(variance_from_csv[(src, dst)]), 1e-6)
            elif variance_source == "tntp_surrogate":
                var = max(0.1 * mean, 1e-6)
            else:
                raise ValueError(f"unsupported variance_source: {variance_source}")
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
    return edges


def _load_variance_from_csv(path: Path) -> Dict[Tuple[int, int], float]:
    if not path.is_file():
        raise ValueError(f"missing sioux variance csv file: {path}")
    mapping: Dict[Tuple[int, int], float] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"sioux variance csv missing header: {path}")
        field_name_mapping = {str(name).strip().lstrip("\ufeff"): str(name) for name in reader.fieldnames}
        required = {"From", "To", "Var"}
        if not required.issubset(set(field_name_mapping.keys())):
            raise ValueError(f"sioux variance csv missing required columns {sorted(required)}: {path}")
        for row in reader:
            src = int(float(str(row[field_name_mapping["From"]])))
            dst = int(float(str(row[field_name_mapping["To"]])))
            variance = float(str(row[field_name_mapping["Var"]]))
            key = (src, dst)
            if key in mapping:
                raise ValueError(
                    f"duplicate variance row found for edge ({src}, {dst}) in {path}"
                )
            mapping[key] = variance
    if not mapping:
        raise ValueError(f"sioux variance csv has no valid rows: {path}")
    return mapping



def load_graph(config: Mapping[str, object]) -> RoutingGraph:
    map_name = str(config.get("map_name", "simple"))
    origin = int(config.get("origin", 1))
    destination = int(config.get("destination", 3))

    if map_name == "simple":
        graph = make_simple_graph(origin=origin, destination=destination)
        ensure_reachable(graph)
        return graph

    if map_name == "sioux":
        net_path_text = str(config.get("network_path", "")).strip()
        if not net_path_text:
            raise ValueError("sioux scenario missing network_path")
        variance_source = str(config.get("variance_source", "tntp_surrogate")).strip()
        if variance_source not in {"canonical_edge_var", "segac_csv_var", "tntp_surrogate"}:
            raise ValueError(
                f"unsupported variance_source for sioux: {variance_source}. "
                "expected one of {canonical_edge_var, segac_csv_var, tntp_surrogate}"
            )
        net_path = _repo_path(net_path_text)
        if net_path.suffix.lower() == ".csv":
            edges = _parse_canonical_edges_csv(net_path, variance_source=variance_source)
        else:
            edges = _parse_tntp_net_file(net_path, variance_source=variance_source)
        graph = RoutingGraph(
            origin=origin,
            destination=destination,
            edges=edges,
            graph_name="sioux",
            variance_source=variance_source,
        )
        ensure_reachable(graph)
        return graph

    raise ValueError(f"unsupported map_name: {map_name}")
