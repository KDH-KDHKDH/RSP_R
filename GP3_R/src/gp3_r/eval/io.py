from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
import re
from typing import Mapping, Optional
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import numpy as np
from scipy.io import loadmat

from gp3_r.eval.network import NetworkData, build_network


GP3_SOURCE_DATASETS = {
    0: "SiouxFalls",
    1: "Anaheim",
    2: "Barcelona",
    3: "Chicago_Sketch",
    4: "Weekend_Offpeak",
    5: "Weekend_Peak",
    6: "Weekday_Offpeak",
    7: "Weekday_Peak",
}
SPREADSHEET_NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


@dataclass(frozen=True)
class DatasetSnapshot:
    name: str
    incidence_matrix: np.ndarray
    mu: np.ndarray
    cov: np.ndarray
    exact_fallback_allowed: bool


def load_source_snapshot(dataset_kind: str, dataset_options: Optional[Mapping[str, object]] = None) -> DatasetSnapshot:
    options = dict(dataset_options or {})
    if dataset_kind == "simple_parallel":
        edge_count = int(options.get("edge_count", 50))
        return _load_simple_parallel_dataset(edge_count=edge_count)
    if dataset_kind == "sioux_public":
        return _load_sioux_public_dataset()
    if dataset_kind == "gp3_source_dataset":
        return _load_gp3_source_dataset(options)
    raise ValueError("unsupported dataset kind: %s" % dataset_kind)


def load_network(dataset_kind: str, dataset_options: Optional[Mapping[str, object]], origin: int, destination: int, scenario_name: str) -> NetworkData:
    snapshot = load_source_snapshot(dataset_kind=dataset_kind, dataset_options=dataset_options)
    return build_network(
        name=scenario_name,
        incidence_matrix=snapshot.incidence_matrix,
        mu=snapshot.mu,
        cov=snapshot.cov,
        origin_node=origin,
        destination_node=destination,
        exact_fallback_allowed=snapshot.exact_fallback_allowed,
    )


def _load_simple_parallel_dataset(edge_count: int) -> DatasetSnapshot:
    if edge_count <= 0:
        raise ValueError("edge_count must be positive")
    incidence_matrix = np.zeros((2, edge_count), dtype=float)
    incidence_matrix[0, :] = 1.0
    incidence_matrix[1, :] = -1.0
    mu = np.arange(1, edge_count + 1, dtype=float)
    std_vector = np.asarray([100.0 / float(index) for index in range(1, edge_count + 1)], dtype=float)
    cov = np.diag(std_vector ** 2)
    return DatasetSnapshot(
        name="simple_parallel",
        incidence_matrix=incidence_matrix,
        mu=mu,
        cov=cov,
        exact_fallback_allowed=True,
    )


def _load_sioux_public_dataset() -> DatasetSnapshot:
    baseline_root = _baseline_root()
    matlab_text = (baseline_root / "func_sioux_Amap.m").read_text(encoding="utf-8")
    start_nodes = _parse_matlab_vector(matlab_text, "start_node")
    end_nodes = _parse_matlab_vector(matlab_text, "end_node")
    mu = np.asarray(loadmat(baseline_root / "mu.mat")["mu"], dtype=float).reshape(-1)
    cov = np.asarray(loadmat(baseline_root / "covSigma.mat")["covSigma"], dtype=float)
    incidence_matrix = _incidence_from_start_end_nodes(start_nodes, end_nodes)
    return DatasetSnapshot(
        name="sioux_public",
        incidence_matrix=incidence_matrix,
        mu=mu,
        cov=cov,
        exact_fallback_allowed=True,
    )


def _load_gp3_source_dataset(options: Mapping[str, object]) -> DatasetSnapshot:
    map_id = _read_map_id(options)
    dataset_name = _read_dataset_name(map_id=map_id, options=options)
    if map_id == 0:
        return _load_sioux_public_dataset()
    if map_id in {4, 5, 6, 7}:
        return _load_gp3_chengdu_dataset(map_id=map_id, dataset_name=dataset_name, options=options)
    raise FileNotFoundError(
        "GP3 source dataset '%s' (map_id=%s) requires Networks.zip assets that are not available in the current workspace"
        % (dataset_name, map_id)
    )


def _load_gp3_chengdu_dataset(map_id: int, dataset_name: str, options: Mapping[str, object]) -> DatasetSnapshot:
    approximate_snapshot = _load_chengdu_approximate_snapshot(options)
    if approximate_snapshot is not None:
        incidence_matrix, mu_vector, cov_matrix = approximate_snapshot
    else:
        incidence_matrix = _load_chengdu_incidence_matrix(options)
        mu_vector = _load_chengdu_mu(options)
        cov_matrix = _load_chengdu_covariance(options)

    if mu_vector is None or cov_matrix is None:
        missing_items = []
        if mu_vector is None:
            missing_items.append("Chengdu mean travel-time statistics")
        if cov_matrix is None:
            missing_items.append("Chengdu full covariance matrix")
        graph_summary = "graph_shape=(%s, %s)" % (incidence_matrix.shape[0], incidence_matrix.shape[1])
        raise FileNotFoundError(
            "GP3 Chengdu dataset '%s' (map_id=%s) cannot run because %s is missing; %s; expected one of {mu_mat_path + cov_mat_path} or {network_csv_path + cov_path}"
            % (dataset_name, map_id, " and ".join(missing_items), graph_summary)
        )

    return DatasetSnapshot(
        name=dataset_name,
        incidence_matrix=incidence_matrix,
        mu=mu_vector,
        cov=cov_matrix,
        exact_fallback_allowed=False,
    )


def _load_chengdu_approximate_snapshot(options: Mapping[str, object]) -> Optional[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    network_xlsx_path = options.get("network_xlsx_path")
    network_csv_path = options.get("network_csv_path")
    covariance_strategy = str(options.get("covariance_strategy", "")).strip()
    if network_xlsx_path is None and network_csv_path is None:
        return None

    if network_xlsx_path is not None:
        rows = _read_xlsx_rows(Path(str(network_xlsx_path)))
        edge_rows = _parse_chengdu_edge_rows(rows=rows, source_path=Path(str(network_xlsx_path)))
    else:
        csv_path = Path(str(network_csv_path))
        edge_rows = _parse_chengdu_edge_rows(rows=_read_edge_rows_csv(csv_path), source_path=csv_path)

    incidence_matrix = _incidence_from_edge_rows(edge_rows)
    reference_incidence = _load_optional_chengdu_reference_incidence(options)
    if reference_incidence is not None and reference_incidence.shape != incidence_matrix.shape:
        raise ValueError(
            "Chengdu edge table does not match reference incidence shape: generated=%s reference=%s"
            % (incidence_matrix.shape, reference_incidence.shape)
        )

    mu_vector = np.asarray([row["Cost"] for row in edge_rows], dtype=float)
    if covariance_strategy == "diagonal_from_sigma":
        cov_matrix = np.diag(np.asarray([row["Sigma"] ** 2 for row in edge_rows], dtype=float))
    elif covariance_strategy == "diagonal_from_var":
        cov_matrix = np.diag(np.asarray([row["Var"] for row in edge_rows], dtype=float))
    else:
        raise ValueError("unsupported Chengdu covariance_strategy: %s" % covariance_strategy)
    return incidence_matrix, mu_vector, cov_matrix


def _load_chengdu_incidence_matrix(options: Mapping[str, object]) -> np.ndarray:
    incidence_mat_path = Path(str(options.get("incidence_mat_path", _baseline_root() / "chengdu_mapA.mat")))
    if not incidence_mat_path.is_file():
        raise FileNotFoundError("Chengdu incidence matrix file does not exist: %s" % incidence_mat_path)
    raw_matrix = loadmat(incidence_mat_path)
    if "A" not in raw_matrix:
        raise KeyError("Chengdu incidence matrix file is missing key 'A': %s" % incidence_mat_path)
    return np.asarray(raw_matrix["A"], dtype=float)


def _load_chengdu_mu(options: Mapping[str, object]) -> Optional[np.ndarray]:
    mu_mat_path = options.get("mu_mat_path")
    if mu_mat_path is not None:
        mu_file = Path(str(mu_mat_path))
        if not mu_file.is_file():
            raise FileNotFoundError("Chengdu mu_mat_path does not exist: %s" % mu_file)
        raw_mu = loadmat(mu_file)
        if "mu" not in raw_mu:
            raise KeyError("Chengdu mu_mat_path is missing key 'mu': %s" % mu_file)
        return np.asarray(raw_mu["mu"], dtype=float).reshape(-1)

    network_csv_path = options.get("network_csv_path")
    if network_csv_path is None:
        return None
    csv_path = Path(str(network_csv_path))
    if not csv_path.is_file():
        raise FileNotFoundError("Chengdu network_csv_path does not exist: %s" % csv_path)
    rows = _read_edge_rows_csv(csv_path)
    if not rows:
        raise ValueError("Chengdu network_csv_path is empty: %s" % csv_path)
    if "Cost" not in rows[0]:
        raise KeyError("Chengdu network_csv_path must contain a 'Cost' column: %s" % csv_path)
    return np.asarray([float(row["Cost"]) for row in rows], dtype=float)


def _load_chengdu_covariance(options: Mapping[str, object]) -> Optional[np.ndarray]:
    cov_mat_path = options.get("cov_mat_path")
    if cov_mat_path is not None:
        cov_file = Path(str(cov_mat_path))
        if not cov_file.is_file():
            raise FileNotFoundError("Chengdu cov_mat_path does not exist: %s" % cov_file)
        raw_cov = loadmat(cov_file)
        if "covSigma" not in raw_cov:
            raise KeyError("Chengdu cov_mat_path is missing key 'covSigma': %s" % cov_file)
    return np.asarray(raw_cov["covSigma"], dtype=float)

    cov_path = options.get("cov_path")
    if cov_path is None:
        return None
    cov_file = Path(str(cov_path))
    if not cov_file.is_file():
        raise FileNotFoundError("Chengdu cov_path does not exist: %s" % cov_file)
    if cov_file.suffix.lower() != ".npy":
        raise ValueError("Chengdu cov_path must point to a .npy full covariance matrix: %s" % cov_file)
    return np.asarray(np.load(cov_file), dtype=float)


def _read_map_id(options: Mapping[str, object]) -> int:
    if options.get("map_id") is None:
        raise KeyError("gp3_source_dataset requires dataset.map_id")
    map_id = int(options["map_id"])
    if map_id not in GP3_SOURCE_DATASETS:
        raise ValueError("unsupported GP3 source map_id: %s" % map_id)
    return map_id


def _read_dataset_name(map_id: int, options: Mapping[str, object]) -> str:
    if options.get("dataset_name") is None:
        return GP3_SOURCE_DATASETS[map_id]
    dataset_name = str(options["dataset_name"])
    expected_name = GP3_SOURCE_DATASETS[map_id]
    if dataset_name != expected_name:
        raise ValueError("dataset_name does not match map_id=%s: expected %s, got %s" % (map_id, expected_name, dataset_name))
    return dataset_name


def _read_edge_rows_csv(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return [dict(row) for row in reader]


def _load_optional_chengdu_reference_incidence(options: Mapping[str, object]) -> Optional[np.ndarray]:
    if options.get("incidence_mat_path") is None:
        return None
    return _load_chengdu_incidence_matrix(options)


def _parse_chengdu_edge_rows(rows: list[object], source_path: Path) -> list[dict[str, float]]:
    parsed_rows: list[dict[str, float]] = []
    for row_index, row in enumerate(rows, start=1):
        if isinstance(row, dict):
            raw_row = row
        else:
            if len(row) < 4:
                continue
            raw_row = {str(index): value for index, value in enumerate(row)}
        normalized = {str(key).strip(): value for key, value in raw_row.items()}
        try:
            start_node = _parse_positive_int(_row_value(normalized, ("From", "0")))
            end_node = _parse_positive_int(_row_value(normalized, ("To", "1")))
            cost = _parse_float(_row_value(normalized, ("Cost", "3")))
        except ValueError:
            if row_index == 1:
                continue
            raise ValueError("invalid Chengdu edge row at line %s in %s" % (row_index, source_path)) from None

        parsed_row = {"From": float(start_node), "To": float(end_node), "Cost": float(cost)}
        sigma_value = _optional_row_value(normalized, ("Sigma", "sigma", "4"))
        var_value = _optional_row_value(normalized, ("Var", "var", "4"))
        if sigma_value is not None:
            parsed_row["Sigma"] = _parse_float(sigma_value)
        if var_value is not None:
            parsed_row["Var"] = _parse_float(var_value)
        parsed_rows.append(parsed_row)

    if not parsed_rows:
        raise ValueError("Chengdu edge table contains no usable rows: %s" % source_path)
    return parsed_rows


def _row_value(row: Mapping[str, object], candidates: tuple[str, ...]) -> object:
    for candidate in candidates:
        if candidate in row and row[candidate] not in {None, ""}:
            return row[candidate]
    raise ValueError("missing required row value from candidates %s" % (candidates,))


def _optional_row_value(row: Mapping[str, object], candidates: tuple[str, ...]) -> Optional[object]:
    for candidate in candidates:
        if candidate in row and row[candidate] not in {None, ""}:
            return row[candidate]
    return None


def _parse_positive_int(value: object) -> int:
    parsed_value = int(float(str(value).strip()))
    if parsed_value <= 0:
        raise ValueError("node id must be positive")
    return parsed_value


def _parse_float(value: object) -> float:
    return float(str(value).strip())


def _incidence_from_edge_rows(edge_rows: list[dict[str, float]]) -> np.ndarray:
    node_count = max(int(max(row["From"], row["To"])) for row in edge_rows)
    incidence_matrix = np.zeros((node_count, len(edge_rows)), dtype=float)
    for edge_id, row in enumerate(edge_rows):
        start_node = int(row["From"])
        end_node = int(row["To"])
        incidence_matrix[start_node - 1, edge_id] = 1.0
        incidence_matrix[end_node - 1, edge_id] = -1.0
    return incidence_matrix


def _read_xlsx_rows(path: Path) -> list[list[object | None]]:
    if not path.is_file():
        raise FileNotFoundError("xlsx file does not exist: %s" % path)
    with ZipFile(path) as workbook:
        shared_strings = _load_shared_strings(workbook)
        sheet_name = _resolve_first_sheet_name(workbook)
        root = ET.fromstring(workbook.read(sheet_name))

    sheet_data = root.find("s:sheetData", SPREADSHEET_NS)
    if sheet_data is None:
        raise ValueError("xlsx sheet has no sheetData: %s" % path)

    rows: list[list[object | None]] = []
    for row_element in sheet_data.findall("s:row", SPREADSHEET_NS):
        parsed_row: dict[int, object | None] = {}
        max_column_index = -1
        for cell_element in row_element.findall("s:c", SPREADSHEET_NS):
            cell_ref = cell_element.attrib.get("r", "")
            column_index = _column_index_from_ref(cell_ref)
            parsed_row[column_index] = _parse_cell_value(cell_element, shared_strings)
            max_column_index = max(max_column_index, column_index)
        if max_column_index < 0:
            continue
        row_values: list[object | None] = [None] * (max_column_index + 1)
        for column_index, value in parsed_row.items():
            row_values[column_index] = value
        rows.append(row_values)
    return rows


def _resolve_first_sheet_name(workbook: ZipFile) -> str:
    worksheet_names = sorted(name for name in workbook.namelist() if name.startswith("xl/worksheets/sheet"))
    if not worksheet_names:
        raise ValueError("xlsx workbook does not contain worksheet files")
    return worksheet_names[0]


def _load_shared_strings(workbook: ZipFile) -> list[str]:
    shared_strings_path = "xl/sharedStrings.xml"
    if shared_strings_path not in workbook.namelist():
        return []
    root = ET.fromstring(workbook.read(shared_strings_path))
    strings: list[str] = []
    for item in root.findall("s:si", SPREADSHEET_NS):
        fragments = [node.text or "" for node in item.findall(".//s:t", SPREADSHEET_NS)]
        strings.append("".join(fragments))
    return strings


def _column_index_from_ref(cell_ref: str) -> int:
    letters = "".join(character for character in cell_ref if character.isalpha())
    if not letters:
        raise ValueError("invalid cell reference: %s" % cell_ref)
    column_index = 0
    for character in letters:
        column_index = column_index * 26 + (ord(character.upper()) - ord("A") + 1)
    return column_index - 1


def _parse_cell_value(cell_element: ET.Element, shared_strings: list[str]) -> object | None:
    cell_type = cell_element.attrib.get("t")
    value_node = cell_element.find("s:v", SPREADSHEET_NS)
    if cell_type == "inlineStr":
        text_node = cell_element.find(".//s:t", SPREADSHEET_NS)
        return text_node.text if text_node is not None else ""
    if value_node is None or value_node.text is None:
        return None
    raw_value = value_node.text
    if cell_type == "s":
        return shared_strings[int(raw_value)]
    if cell_type == "b":
        return raw_value == "1"
    try:
        numeric_value = float(raw_value)
    except ValueError:
        return raw_value
    if numeric_value.is_integer():
        return int(numeric_value)
    return numeric_value


def _incidence_from_start_end_nodes(start_nodes: list[int], end_nodes: list[int]) -> np.ndarray:
    node_count = max(max(start_nodes), max(end_nodes))
    incidence_matrix = np.zeros((node_count, len(start_nodes)), dtype=float)
    for edge_id, (start_node, end_node) in enumerate(zip(start_nodes, end_nodes)):
        incidence_matrix[start_node - 1, edge_id] = 1.0
        incidence_matrix[end_node - 1, edge_id] = -1.0
    return incidence_matrix


def _parse_matlab_vector(source_text: str, variable_name: str) -> list[int]:
    pattern = r"%s=\[(.*?)\];" % re.escape(variable_name)
    match = re.search(pattern, source_text, flags=re.S)
    if match is None:
        raise ValueError("failed to parse MATLAB vector: %s" % variable_name)
    return [int(token) for token in re.findall(r"\d+", match.group(1))]


def _baseline_root() -> Path:
    return Path(__file__).resolve().parents[4] / "GP3"
