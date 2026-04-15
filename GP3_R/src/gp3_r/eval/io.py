from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
import re
from typing import Mapping, Optional

import numpy as np
from scipy.io import loadmat

from gp3_r.eval.network import NetworkData, build_network


GP3_SOURCE_DATASETS = {
    0: "SiouxFalls",
    1: "Anaheim",
    2: "Barcelona",
    3: "Chicago_Sketch",
}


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
    if dataset_kind == "root_siouxfalls_canonical_edges":
        return _load_root_siouxfalls_dataset(options)
    if dataset_kind == "root_chengdu_canonical_edges":
        return _load_root_chengdu_dataset(options)
    if dataset_kind == "root_anaheim_canonical_edges":
        return _load_root_anaheim_dataset(options)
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


def _load_root_siouxfalls_dataset(options: Mapping[str, object]) -> DatasetSnapshot:
    edges_path = Path(str(options.get("edges_path", ""))).resolve()
    if not edges_path.is_file():
        raise FileNotFoundError("root SiouxFalls edges_path does not exist: %s" % edges_path)
    edge_rows = _load_root_canonical_edge_rows(edges_path=edges_path, dataset_label="root SiouxFalls")
    incidence_matrix = _incidence_from_edge_rows(edge_rows)
    mu = np.asarray([row["Cost"] for row in edge_rows], dtype=float)
    variances = []
    for row in edge_rows:
        if row["Var"] > 0.0:
            variances.append(float(row["Var"]))
        else:
            variances.append(float(row["Sigma"]) ** 2)
    cov = np.diag(np.asarray(variances, dtype=float))
    return DatasetSnapshot(
        name="root_siouxfalls_canonical_edges",
        incidence_matrix=incidence_matrix,
        mu=mu,
        cov=cov,
        exact_fallback_allowed=True,
    )


def _load_root_chengdu_dataset(options: Mapping[str, object]) -> DatasetSnapshot:
    edges_path = Path(str(options.get("edges_path", ""))).resolve()
    if not edges_path.is_file():
        raise FileNotFoundError("root Chengdu edges_path does not exist: %s" % edges_path)
    edge_rows = _load_root_canonical_edge_rows(edges_path=edges_path, dataset_label="root Chengdu")
    incidence_matrix = _incidence_from_edge_rows(edge_rows)
    reference_path = options.get("incidence_mat_path")
    if reference_path is not None:
        reference_incidence = _load_chengdu_incidence_matrix({"incidence_mat_path": reference_path})
        if reference_incidence.shape != incidence_matrix.shape:
            raise ValueError(
                "root Chengdu edge table does not match reference incidence shape: generated=%s reference=%s"
                % (incidence_matrix.shape, reference_incidence.shape)
            )
    mu = np.asarray([row["Cost"] for row in edge_rows], dtype=float)
    variances = np.asarray([float(row["Var"]) for row in edge_rows], dtype=float)
    dataset_name = str(options.get("dataset_name", Path(edges_path).stem))
    return DatasetSnapshot(
        name=dataset_name,
        incidence_matrix=incidence_matrix,
        mu=mu,
        cov=np.diag(variances),
        exact_fallback_allowed=False,
    )


def _load_root_anaheim_dataset(options: Mapping[str, object]) -> DatasetSnapshot:
    edges_path = Path(str(options.get("edges_path", ""))).resolve()
    if not edges_path.is_file():
        raise FileNotFoundError("root Anaheim edges_path does not exist: %s" % edges_path)
    edge_rows = _load_root_canonical_edge_rows(edges_path=edges_path, dataset_label="root Anaheim")
    incidence_matrix = _incidence_from_edge_rows(edge_rows)
    mu = np.asarray([row["Cost"] for row in edge_rows], dtype=float)
    variances = []
    for row in edge_rows:
        if row["Var"] > 0.0:
            variances.append(float(row["Var"]))
        else:
            variances.append(float(row["Sigma"]) ** 2)
    dataset_name = str(options.get("dataset_name", Path(edges_path).stem))
    return DatasetSnapshot(
        name=dataset_name,
        incidence_matrix=incidence_matrix,
        mu=mu,
        cov=np.diag(np.asarray(variances, dtype=float)),
        exact_fallback_allowed=False,
    )


def _load_gp3_source_dataset(options: Mapping[str, object]) -> DatasetSnapshot:
    map_id = _read_map_id(options)
    dataset_name = _read_dataset_name(map_id=map_id, options=options)
    if map_id == 0:
        return _load_sioux_public_dataset()
    raise FileNotFoundError(
        "GP3 source dataset '%s' (map_id=%s) requires Networks.zip assets that are not available in the current workspace"
        % (dataset_name, map_id)
    )


def _load_chengdu_incidence_matrix(options: Mapping[str, object]) -> np.ndarray:
    incidence_mat_path = Path(str(options.get("incidence_mat_path", _baseline_root() / "chengdu_mapA.mat")))
    if not incidence_mat_path.is_file():
        raise FileNotFoundError("Chengdu incidence matrix file does not exist: %s" % incidence_mat_path)
    raw_matrix = loadmat(incidence_mat_path)
    if "A" not in raw_matrix:
        raise KeyError("Chengdu incidence matrix file is missing key 'A': %s" % incidence_mat_path)
    return np.asarray(raw_matrix["A"], dtype=float)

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


def _load_root_canonical_edge_rows(*, edges_path: Path, dataset_label: str) -> list[dict[str, float]]:
    rows = _read_edge_rows_csv(edges_path)
    if not rows:
        raise ValueError("%s edges csv is empty: %s" % (dataset_label, edges_path))
    edge_rows = []
    for row_index, row in enumerate(rows, start=2):
        try:
            start_node = _parse_positive_int(_row_value(row, ("from", "From")))
            end_node = _parse_positive_int(_row_value(row, ("to", "To")))
            mean_cost = _parse_float(_row_value(row, ("cost_mean", "Cost")))
            sigma_value = _optional_row_value(row, ("cost_std", "Sigma", "sigma"))
            var_value = _optional_row_value(row, ("cost_var", "Var", "var"))
            parsed_sigma = 0.0 if sigma_value is None else _parse_float(sigma_value)
            parsed_var = (parsed_sigma ** 2) if var_value is None else _parse_float(var_value)
            edge_rows.append(
                {
                    "From": float(start_node),
                    "To": float(end_node),
                    "Cost": float(mean_cost),
                    "Sigma": float(parsed_sigma),
                    "Var": float(parsed_var),
                }
            )
        except ValueError as exc:
            raise ValueError("invalid %s edge row at line %s in %s" % (dataset_label, row_index, edges_path)) from exc
    return edge_rows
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
