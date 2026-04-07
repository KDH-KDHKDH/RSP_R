from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
import math
import random
import hashlib
import zipfile
import xml.etree.ElementTree as ET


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
UPSTREAM_SIGMA_KAPPA = 0.4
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


def _deterministic_sigma_ratio(edge_id: int, *, kappa: float) -> float:
    raw = f"ge_ddrl_sigma:{edge_id}".encode("utf-8")
    digest = hashlib.sha256(raw).digest()
    unit = int.from_bytes(digest[:8], byteorder="big") / float(2**64 - 1)
    return float(unit * kappa)


def _parse_shared_strings(xml_payload: bytes) -> list[str]:
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    root = ET.fromstring(xml_payload)
    values: list[str] = []
    for si in root.findall("a:si", ns):
        text = "".join((node.text or "") for node in si.iterfind(".//a:t", ns))
        values.append(text)
    return values


def _cell_text(cell: ET.Element, ns: dict[str, str], shared: list[str]) -> str:
    raw = cell.find("a:v", ns)
    if raw is None or raw.text is None:
        return ""
    if cell.attrib.get("t") == "s":
        idx = int(raw.text)
        if idx < 0 or idx >= len(shared):
            raise ValueError(f"sharedStrings index out of range: {idx}")
        return shared[idx]
    return raw.text


def _row_values(
    row: ET.Element,
    ns: dict[str, str],
    shared: list[str],
) -> dict[str, str]:
    values: dict[str, str] = {}
    for cell in row.findall("a:c", ns):
        cell_ref = str(cell.attrib.get("r", ""))
        if not cell_ref:
            continue
        col = "".join(ch for ch in cell_ref if ch.isalpha())
        if not col:
            continue
        values[col] = _cell_text(cell, ns, shared).strip()
    return values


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


def _parse_sioux_from_xlsx(path: Path, *, rsp_parameter: float) -> NetworkData:
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        required_names = {"xl/worksheets/sheet1.xml", "xl/sharedStrings.xml"}
        missing = sorted(required_names - names)
        if missing:
            raise ValueError(f"xlsx missing required entries: {missing}")
        shared = _parse_shared_strings(archive.read("xl/sharedStrings.xml"))
        worksheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))

    sheet_data = worksheet.find("a:sheetData", ns)
    if sheet_data is None:
        raise ValueError("xlsx worksheet missing sheetData")
    rows = sheet_data.findall("a:row", ns)
    if len(rows) < 2:
        raise ValueError("xlsx worksheet has no data rows")

    header = _row_values(rows[0], ns, shared)
    expected = {"A": "From", "B": "To", "D": "Cost"}
    for col, title in expected.items():
        if header.get(col) != title:
            raise ValueError(f"xlsx header mismatch at {col}: expected {title}, got {header.get(col, '')}")

    edges: list[Edge] = []
    edge_ids: set[int] = set()
    max_node = 0
    for row in rows[1:]:
        values = _row_values(row, ns, shared)
        if not values:
            continue
        edge_id = _safe_int(values.get("E", ""), field="edge_id")
        origin = _safe_int(values.get("A", ""), field="origin")
        destination = _safe_int(values.get("B", ""), field="destination")
        mean_cost = _safe_float(values.get("D", ""), field="mean_cost")
        if edge_id in edge_ids:
            raise ValueError(f"duplicate edge_id detected: {edge_id}")
        if origin <= 0 or destination <= 0:
            raise ValueError(f"node ids must be positive, got ({origin}, {destination})")
        if mean_cost <= 0:
            raise ValueError(f"mean_cost must be > 0, got {mean_cost}")

        # Upstream builds one fixed sigma field per network with kai=0.4.
        # Keep a deterministic surrogate so runs stay reproducible across machines.
        std_cost = max(
            mean_cost * _deterministic_sigma_ratio(edge_id, kappa=UPSTREAM_SIGMA_KAPPA),
            1e-6,
        )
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
        raise ValueError("xlsx contains no edges")
    return NetworkData(
        network_path=path.as_posix(),
        node_count=max_node,
        edge_count=len(edges),
        edges=tuple(edges),
    )


def _parse_sioux_from_canonical_csv(path: Path, *, rsp_parameter: float) -> NetworkData:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        required_columns = {"edge_id", "from", "to", "cost_mean"}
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
            if edge_id in edge_ids:
                raise ValueError(f"duplicate edge_id detected: {edge_id}")
            if origin <= 0 or destination <= 0:
                raise ValueError(f"node ids must be positive, got ({origin}, {destination})")
            if mean_cost <= 0:
                raise ValueError(f"mean_cost must be > 0, got {mean_cost}")

            std_cost = max(
                mean_cost * _deterministic_sigma_ratio(edge_id, kappa=UPSTREAM_SIGMA_KAPPA),
                1e-6,
            )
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
    resolved = _resolve_network_path(network_path)
    if not resolved.is_file():
        raise FileNotFoundError(f"network file not found: {resolved.as_posix()}")
    suffix = resolved.suffix.lower()
    if dataset_mode == "root_siouxfalls_canonical_edges":
        if suffix != ".csv":
            raise ValueError(f"unsupported network file format for {dataset_mode}: {suffix}")
        return _parse_sioux_from_canonical_csv(resolved, rsp_parameter=rsp_parameter)
    if dataset_mode == "ge_ddrl_upstream_xlsx":
        if suffix != ".xlsx":
            raise ValueError(f"unsupported network file format for {dataset_mode}: {suffix}")
        return _parse_sioux_from_xlsx(resolved, rsp_parameter=rsp_parameter)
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
