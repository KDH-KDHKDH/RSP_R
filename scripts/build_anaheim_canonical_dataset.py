from __future__ import annotations

import csv
import math
import re
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import yaml


REPO_ROOT = Path(__file__).resolve().parents[1]
DATASET_ROOT = REPO_ROOT / "data" / "datasets" / "anaheim"
TNTP_NET_PATH = REPO_ROOT / "CTD_R" / "data" / "TransportationNetworks" / "Anaheim" / "Anaheim_net.tntp"
TNTP_TRIPS_PATH = REPO_ROOT / "CTD_R" / "data" / "TransportationNetworks" / "Anaheim" / "Anaheim_trips.tntp"
DDP_EDGE_XLSX_PATH = REPO_ROOT / "DDP" / "experiment" / "Anaheim-kappa=0.1-P=0.5.xlsx"
FMA_NETWORK_CSV_PATH = REPO_ROOT / "FMA_R" / "Networks" / "Anaheim" / "Anaheim_network.csv"

XLSX_NS = {
    "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


@dataclass(frozen=True)
class TntpEdge:
    from_node: int
    to_node: int
    capacity: float
    length: float
    free_flow_time: float


@dataclass(frozen=True)
class DdpEdge:
    cost_mean: float
    cost_std: float
    traversal_probability: float


def _xlsx_rows(path: Path) -> list[list[str]]:
    with ZipFile(path) as workbook:
        shared_strings = _load_shared_strings(workbook)
        worksheet_path = _resolve_first_sheet_path(workbook)
        root = ET.fromstring(workbook.read(worksheet_path))

    rows: list[list[str]] = []
    sheet_data = root.find("s:sheetData", XLSX_NS)
    if sheet_data is None:
        raise ValueError(f"xlsx sheet has no sheetData: {path}")
    for row_element in sheet_data.findall("s:row", XLSX_NS):
        parsed: dict[int, str] = {}
        max_index = -1
        for cell_element in row_element.findall("s:c", XLSX_NS):
            ref = cell_element.attrib.get("r", "")
            column_index = _column_index_from_ref(ref)
            parsed[column_index] = _parse_cell_value(cell_element, shared_strings)
            max_index = max(max_index, column_index)
        if max_index < 0:
            continue
        rows.append([parsed.get(index, "") for index in range(max_index + 1)])
    return rows


def _resolve_first_sheet_path(workbook: ZipFile) -> str:
    workbook_root = ET.fromstring(workbook.read("xl/workbook.xml"))
    rel_root = ET.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
    rel_map = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rel_root}
    first_sheet = workbook_root.find("s:sheets", XLSX_NS).find("s:sheet", XLSX_NS)
    relationship_id = first_sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
    return "xl/" + rel_map[relationship_id]


def _load_shared_strings(workbook: ZipFile) -> list[str]:
    shared_strings_path = "xl/sharedStrings.xml"
    if shared_strings_path not in workbook.namelist():
        return []
    root = ET.fromstring(workbook.read(shared_strings_path))
    strings: list[str] = []
    for item in root.findall("s:si", XLSX_NS):
        fragments = [node.text or "" for node in item.findall(".//s:t", XLSX_NS)]
        strings.append("".join(fragments))
    return strings


def _column_index_from_ref(cell_ref: str) -> int:
    letters = "".join(character for character in cell_ref if character.isalpha())
    if not letters:
        raise ValueError(f"invalid cell reference: {cell_ref}")
    column_index = 0
    for character in letters:
        column_index = column_index * 26 + (ord(character.upper()) - ord("A") + 1)
    return column_index - 1


def _parse_cell_value(cell_element: ET.Element, shared_strings: list[str]) -> str:
    cell_type = cell_element.attrib.get("t")
    value_node = cell_element.find("s:v", XLSX_NS)
    if cell_type == "inlineStr":
        text_node = cell_element.find(".//s:t", XLSX_NS)
        return "" if text_node is None or text_node.text is None else text_node.text
    if value_node is None or value_node.text is None:
        return ""
    raw_value = value_node.text
    if cell_type == "s":
        return shared_strings[int(raw_value)]
    return raw_value


def _parse_tntp_network(path: Path) -> tuple[dict[tuple[int, int], TntpEdge], dict[str, float]]:
    node_count = 0
    zone_count = 0
    link_count = 0
    in_data_section = False
    edges: dict[tuple[int, int], TntpEdge] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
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
        if not in_data_section or line.startswith("<") or line.startswith("~"):
            continue
        parts = [token for token in line.replace(";", "").split() if token]
        if len(parts) < 5:
            continue
        from_node = int(parts[0])
        to_node = int(parts[1])
        edges[(from_node, to_node)] = TntpEdge(
            from_node=from_node,
            to_node=to_node,
            capacity=float(parts[2]),
            length=float(parts[3]),
            free_flow_time=float(parts[4]),
        )
    if len(edges) != link_count:
        raise ValueError(f"unexpected Anaheim link count: parsed={len(edges)} expected={link_count}")
    return edges, {
        "node_count": float(node_count),
        "zone_count": float(zone_count),
        "link_count": float(link_count),
    }


def _parse_ddp_edge_sheet(path: Path) -> dict[tuple[int, int], DdpEdge]:
    rows = _xlsx_rows(path)
    if not rows:
        raise ValueError(f"empty xlsx sheet: {path}")
    header = rows[0]
    index = {name: idx for idx, name in enumerate(header) if name}
    required = {"From", "To", "Cost", "Sigma", "Prob"}
    missing = sorted(required - set(index))
    if missing:
        raise ValueError(f"ddp edge sheet missing columns {missing}: {path}")
    edges: dict[tuple[int, int], DdpEdge] = {}
    for row in rows[1:]:
        if not row or not row[index["From"]]:
            continue
        from_node = int(float(row[index["From"]]))
        to_node = int(float(row[index["To"]]))
        cost_mean = float(row[index["Cost"]])
        cost_std = float(row[index["Sigma"]])
        traversal_probability = float(row[index["Prob"]])
        edges[(from_node, to_node)] = DdpEdge(
            cost_mean=cost_mean,
            cost_std=cost_std,
            traversal_probability=traversal_probability,
        )
    if not edges:
        raise ValueError(f"ddp edge sheet contains no rows: {path}")
    return edges


def _parse_fma_costs(path: Path) -> dict[tuple[int, int], float]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = {
            (int(row["From"]), int(row["To"])): float(row["Cost"])
            for row in reader
        }
    if not rows:
        raise ValueError(f"fma Anaheim network is empty: {path}")
    return rows


def _parse_tntp_trips(path: Path) -> tuple[list[dict[str, float]], dict[str, float]]:
    zone_count = 0
    total_od_flow = 0.0
    current_origin: int | None = None
    demand_rows: list[dict[str, float]] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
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
            continue
        if current_origin is None or line.startswith("<"):
            continue
        for destination_token, demand_token in re.findall(r"(\d+)\s*:\s*([0-9.]+)", line):
            demand_rows.append(
                {
                    "origin": int(current_origin),
                    "destination": int(destination_token),
                    "demand": float(demand_token),
                }
            )
    if not demand_rows:
        raise ValueError(f"Anaheim trips file contains no demand rows: {path}")
    return demand_rows, {
        "zone_count": float(zone_count),
        "total_od_flow": float(total_od_flow),
        "non_zero_od_count": float(len(demand_rows)),
    }


def _select_top_od_pairs(
    ranked_pairs: list[tuple[int, int, float]],
    *,
    limit: int,
    excluded_destinations: set[int] | None = None,
) -> list[list[int]]:
    selected: list[list[int]] = []
    excluded_destinations = set() if excluded_destinations is None else set(excluded_destinations)
    for origin, destination, _demand in ranked_pairs:
        if destination in excluded_destinations:
            continue
        pair = [int(origin), int(destination)]
        if pair in selected:
            continue
        selected.append(pair)
        if len(selected) >= limit:
            break
    if len(selected) != limit:
        raise ValueError(
            "failed to select enough Anaheim OD pairs: "
            f"need={limit} got={len(selected)} "
            f"excluded_destinations={sorted(excluded_destinations)}"
        )
    return selected


def _replace_pair(od_pairs: list[list[int]], source_pair: list[int], target_pair: list[int]) -> list[list[int]]:
    updated = [list(pair) for pair in od_pairs]
    try:
        source_index = updated.index(source_pair)
    except ValueError as exc:
        raise ValueError(f"source Anaheim OD pair not found for replacement: {source_pair}") from exc
    if target_pair in updated:
        raise ValueError(f"replacement Anaheim OD pair already exists in target set: {target_pair}")
    updated[source_index] = list(target_pair)
    return updated


def build_dataset() -> None:
    DATASET_ROOT.mkdir(parents=True, exist_ok=True)

    tntp_edges, net_meta = _parse_tntp_network(TNTP_NET_PATH)
    ddp_edges = _parse_ddp_edge_sheet(DDP_EDGE_XLSX_PATH)
    fma_costs = _parse_fma_costs(FMA_NETWORK_CSV_PATH)
    demand_rows, trips_meta = _parse_tntp_trips(TNTP_TRIPS_PATH)

    if set(tntp_edges) != set(ddp_edges):
        raise ValueError("TNTP topology and DDP Anaheim edge sheet do not share the same edge keys")
    if set(tntp_edges) != set(fma_costs):
        raise ValueError("TNTP topology and FMA Anaheim network do not share the same edge keys")

    edges_csv_path = DATASET_ROOT / "edges.csv"
    with edges_csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "edge_id",
                "from",
                "to",
                "length",
                "free_flow_time",
                "cost_mean",
                "cost_var",
                "cost_std",
                "capacity",
                "traversal_probability",
            ]
        )
        for edge_id, edge_key in enumerate(sorted(tntp_edges.keys()), start=1):
            tntp_edge = tntp_edges[edge_key]
            ddp_edge = ddp_edges[edge_key]
            fma_cost = fma_costs[edge_key]
            if not math.isclose(ddp_edge.cost_mean, fma_cost, rel_tol=0.0, abs_tol=1e-9):
                raise ValueError(
                    f"Anaheim mean cost mismatch between DDP and FMA at edge {edge_key}: {ddp_edge.cost_mean} vs {fma_cost}"
                )
            writer.writerow(
                [
                    edge_id,
                    tntp_edge.from_node,
                    tntp_edge.to_node,
                    f"{tntp_edge.length:.6f}",
                    f"{tntp_edge.free_flow_time:.9f}",
                    f"{ddp_edge.cost_mean:.12f}",
                    f"{ddp_edge.cost_std ** 2:.12f}",
                    f"{ddp_edge.cost_std:.12f}",
                    f"{tntp_edge.capacity:.6f}",
                    f"{ddp_edge.traversal_probability:.6f}",
                ]
            )

    demand_csv_path = DATASET_ROOT / "demand.csv"
    with demand_csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["origin", "destination", "demand"])
        for row in demand_rows:
            writer.writerow([row["origin"], row["destination"], f"{row['demand']:.6f}"])

    positive_pairs = [
        (int(row["origin"]), int(row["destination"]), float(row["demand"]))
        for row in demand_rows
        if float(row["demand"]) > 0.0
    ]
    lexicographic_pairs = sorted({(origin, destination) for origin, destination, _ in positive_pairs})
    pairs_by_destination: dict[int, list[list[int]]] = {}
    for origin, destination in lexicographic_pairs:
        pairs_by_destination.setdefault(destination, []).append([origin, destination])

    shared_smoke = [[4, 2]]
    shared_train_50 = pairs_by_destination[30][:37] + pairs_by_destination[38][:13]
    shared_eval_50 = pairs_by_destination[18][:37] + pairs_by_destination[29][:13]

    if len(shared_train_50) != 50:
        raise ValueError(f"Anaheim canonical train contract expects 50 pairs, got {len(shared_train_50)}")
    if len(shared_eval_50) != 50:
        raise ValueError(f"Anaheim canonical eval contract expects 50 pairs, got {len(shared_eval_50)}")

    odlists_payload = {
        "schema_version": "odlists.v1",
        "dataset": "anaheim",
        "od_lists": {
            "shared_smoke": shared_smoke,
            "shared_train_50": shared_train_50,
            "shared_eval_50": shared_eval_50,
            "all_positive": [[origin, destination] for origin, destination in lexicographic_pairs],
        },
    }
    (DATASET_ROOT / "odlists.yaml").write_text(
        yaml.safe_dump(odlists_payload, sort_keys=False),
        encoding="utf-8",
    )

    meta_payload = {
        "dataset": "anaheim",
        "schema_version": "dataset_meta.v1",
        "benchmark_tier": "expansion",
        "status": "canonical_ready",
        "canonical_files": {
            "edges_csv": "edges.csv",
            "odlists_yaml": "odlists.yaml",
            "demand_csv": "demand.csv",
        },
        "canonical_semantics": {
            "node_id_base": 1,
            "edge_count": int(net_meta["link_count"]),
            "node_count": int(net_meta["node_count"]),
            "zone_count": int(trips_meta["zone_count"]),
            "non_zero_od_count": int(trips_meta["non_zero_od_count"]),
            "total_od_flow": float(trips_meta["total_od_flow"]),
            "shared_train_50_count": len(shared_train_50),
            "shared_eval_50_count": len(shared_eval_50),
            "shared_train_primary_destination": 30,
            "shared_train_secondary_destination": 38,
            "shared_eval_primary_destination": 18,
            "shared_eval_secondary_destination": 29,
            "free_flow_time_source": "tntp_public_network",
            "cost_mean_source": "ddp_public_cost_column_aligned_with_fma_and_ge_ddrl",
            "cost_var_source": "ddp_public_sigma_squared",
            "traversal_probability_source": "ddp_public_prob_column",
        },
        "source_lineage": [
            "CTD_R/data/TransportationNetworks/Anaheim/Anaheim_net.tntp",
            "CTD_R/data/TransportationNetworks/Anaheim/Anaheim_trips.tntp",
            "DDP/experiment/Anaheim-kappa=0.1-P=0.5.xlsx",
            "DDP/experiment/Anaheim_OD_pair.xlsx",
            "DDP/experiment/Anaheim_OD.xlsx",
            "SEGAC_R/maps/Anaheim_network.csv",
            "SEGAC_R/maps/Anaheim_OD.xlsx",
            "FMA_R/Networks/Anaheim/Anaheim_network.csv",
            "GE_DDRL/Maps/Anaheim/Anaheim_network.xlsx",
        ],
        "migration_notes": [
            "Canonical Anaheim root data now keeps one flat runtime surface with edges.csv, demand.csv, odlists.yaml, and meta.yaml.",
            "Topology, length, capacity, free_flow_time, and full public demand are derived from the public TNTP Anaheim assets.",
            "Canonical cost_mean is aligned to the public DDP/FMA/GE_DDRL Anaheim cost surface, while canonical cost_std and traversal_probability come from the maintained DDP public edge sheet.",
            "Maintained runtime projects should read canonical cost_mean, cost_var, cost_std, and traversal_probability directly from data/datasets/anaheim/edges.csv instead of rebuilding Anaheim edge semantics locally.",
            "Maintained Anaheim OD organization now follows one near-all-to-one 50+50 contract.",
            "shared_train_50 is anchored on destination 30 with a small spillover block on 38.",
            "shared_eval_50 is anchored on destination 18 with a small spillover block on 29.",
            "Generalization-capable methods should use shared_train_50 for training and shared_eval_50 for evaluation.",
            "Methods without destination generalization should use shared_eval_50 for both training and evaluation.",
            "Anaheim remains an expansion-tier benchmark family in the current repository phase; the current goal is stable root-data access and smoke-path compatibility, not immediate comparison admission.",
        ],
    }
    (DATASET_ROOT / "meta.yaml").write_text(
        yaml.safe_dump(meta_payload, sort_keys=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    build_dataset()
