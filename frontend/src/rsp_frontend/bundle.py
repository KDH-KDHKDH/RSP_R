from __future__ import annotations

import csv
import heapq
import json
import math
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

import networkx as nx
import numpy as np
import torch
import yaml


REPO_ROOT = Path(__file__).resolve().parents[3]
FRONTEND_ROOT = REPO_ROOT / "frontend"
BUNDLE_SCHEMA_VERSION = "frontend_bundle.v1"

for extra_path in (
    REPO_ROOT / "DDP_R" / "src",
    REPO_ROOT / "SEGAC_R",
    REPO_ROOT / "SEGAC_R" / "src",
):
    extra_text = str(extra_path)
    if extra_text not in sys.path:
        sys.path.insert(0, extra_text)

from ddp_r.algo.ddp import fit_policy
from ddp_r.algo.policy import DecisionListPolicy, select_action
from ddp_r.eval.io import load_network_table
from ddp_r.eval.network import Network, build_network
from segac_r.algo.segac_trainer import GeneralizedAC
from segac_r.eval.env import Env
from segac_r.eval.map_info import MapInfo
from utils.models import build_state_ids_with_time


PROJECT_LABELS = {
    "DDP_R": "DDP",
    "CTD_R": "CTD",
    "GP3_R": "GP3",
    "SEGAC_R": "SEGAC",
    "FMA_R": "FMA",
    "GP4_R": "GP4",
    "GE_DDRL_R": "GE-DDRL",
}

PROJECT_TASK_FAMILY = {
    "DDP_R": "CTP",
    "CTD_R": "Mean-Std",
    "GP3_R": "Mean-Std",
    "SEGAC_R": "SOTA",
    "FMA_R": "Bound/Approximation",
    "GP4_R": "SOTA",
    "GE_DDRL_R": "Universal",
}

PROJECT_COLORS = {
    "DDP_R": "#b75c3b",
    "CTD_R": "#2f6e5b",
    "GP3_R": "#2c5f9e",
    "SEGAC_R": "#8c4f9f",
    "FMA_R": "#8f6b2d",
    "GP4_R": "#9b3f55",
    "GE_DDRL_R": "#3f6f8e",
}


@dataclass(frozen=True)
class MapConfig:
    enabled: bool
    sort_order: int
    map_id: str
    label: str
    benchmark_name: str
    benchmark_family: str | None
    run_name: str | None
    network_path: Path
    odlists_path: Path
    meta_path: Path | None
    exposed_ods_refs: tuple[str, ...]
    projects: tuple[str, ...]
    layout: dict[str, Any]


@dataclass
class GraphBundle:
    nodes: list[dict[str, object]]
    edges: list[dict[str, object]]
    edge_lookup: dict[tuple[int, int], int]
    edge_index_lookup: dict[int, dict[str, int]]

def load_map_configs(
    config_root: str | Path | None = None,
    *,
    include_disabled: bool = False,
) -> list[MapConfig]:
    root = _resolve_frontend_path(config_root or FRONTEND_ROOT / "config" / "maps")
    configs: list[MapConfig] = []
    for config_path in sorted(root.glob("*.yaml")):
        raw_payload = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
        if not isinstance(raw_payload, dict):
            raise TypeError(f"map config must be a mapping: {config_path}")
        enabled = bool(raw_payload.get("enabled", True))
        if not enabled and not include_disabled:
            continue
        map_id = str(raw_payload["map_id"])
        projects = tuple(str(project) for project in raw_payload["projects"])
        for project in projects:
            if project not in PROJECT_LABELS:
                raise ValueError(f"unsupported project in {config_path}: {project}")
        layout = dict(raw_payload.get("layout") or {})
        if str(layout.get("type", "auto_seeded")) not in {"auto_seeded", "manual"}:
            raise ValueError(f"unsupported layout.type in {config_path}: {layout.get('type')}")
        exposed_ods_refs = _resolve_exposed_ods_refs(raw_payload, config_path)
        configs.append(
            MapConfig(
                enabled=enabled,
                sort_order=int(raw_payload.get("sort_order", 100)),
                map_id=map_id,
                label=str(raw_payload["label"]),
                benchmark_name=str(raw_payload["benchmark_name"]),
                benchmark_family=_optional_str(raw_payload.get("benchmark_family")),
                run_name=_optional_str(raw_payload.get("run_name")),
                network_path=_resolve_repo_path(raw_payload["network_path"]),
                odlists_path=_resolve_repo_path(raw_payload["odlists_path"]),
                meta_path=_resolve_repo_path(raw_payload["meta_path"]) if raw_payload.get("meta_path") is not None else None,
                exposed_ods_refs=exposed_ods_refs,
                projects=projects,
                layout=layout,
            )
        )
    if not configs:
        raise FileNotFoundError(f"no map configs found under {root}")
    return sorted(configs, key=lambda config: (int(config.sort_order), config.map_id))


def build_bundle(
    *,
    map_ids: Iterable[str] | None = None,
    config_root: str | Path | None = None,
) -> dict[str, object]:
    selected_ids = None if map_ids is None else {str(map_id) for map_id in map_ids}
    map_payloads: list[dict[str, object]] = []
    for config in load_map_configs(config_root):
        if selected_ids is not None and config.map_id not in selected_ids:
            continue
        map_payloads.append(_build_map_payload(config))
    if not map_payloads:
        raise ValueError("no map payloads were built")
    return {
        "schema_version": BUNDLE_SCHEMA_VERSION,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "maps": map_payloads,
    }


def write_bundle(
    output_path: str | Path,
    *,
    map_ids: Iterable[str] | None = None,
    config_root: str | Path | None = None,
) -> dict[str, object]:
    bundle = build_bundle(map_ids=map_ids, config_root=config_root)
    resolved_output = _resolve_frontend_path(output_path)
    resolved_output.parent.mkdir(parents=True, exist_ok=True)
    resolved_output.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    return bundle


def _build_map_payload(config: MapConfig) -> dict[str, object]:
    exposed_ods = _load_combined_od_pairs(config.odlists_path, config.exposed_ods_refs)
    graph_bundle = _build_graph_bundle(config)
    latest_results = _discover_latest_results(config)
    results: list[dict[str, object]] = []
    for project in config.projects:
        result_path = latest_results[project]
        result_root = result_path.parent
        payload = _read_json_mapping(result_path)
        entries = _extract_project_entries(
            project=project,
            result_root=result_root,
            payload=payload,
            graph_bundle=graph_bundle,
            exposed_ods=exposed_ods,
        )
        missing_pairs = [pair for pair in exposed_ods if pair not in entries]
        if missing_pairs:
            missing_labels = ", ".join(f"{origin}->{destination}" for origin, destination in missing_pairs[:5])
            raise ValueError(
                f"{project} is missing explorer rows for {config.map_id} exposed ODs: {missing_labels}"
            )
        for origin, destination in exposed_ods:
            results.append(entries[(origin, destination)])

    meta_payload = {}
    if config.meta_path is not None and config.meta_path.is_file():
        loaded_meta = yaml.safe_load(config.meta_path.read_text(encoding="utf-8")) or {}
        if isinstance(loaded_meta, dict):
            meta_payload = loaded_meta

    return {
        "map_id": config.map_id,
        "label": config.label,
        "benchmark_name": config.benchmark_name,
        "benchmark_family": config.benchmark_family,
        "dataset_family": _dataset_family_from_map(config.map_id),
        "meta": {
            "node_count": len(graph_bundle.nodes),
            "edge_count": len(graph_bundle.edges),
            "source_meta": meta_payload,
        },
        "algorithms": [
            {
                "project": project,
                "label": PROJECT_LABELS[project],
                "task_family": PROJECT_TASK_FAMILY[project],
                "color": PROJECT_COLORS[project],
            }
            for project in config.projects
        ],
        "available_ods": [
            {
                "origin": origin,
                "destination": destination,
                "label": f"{origin}->{destination}",
            }
            for origin, destination in exposed_ods
        ],
        "graph": {
            "nodes": graph_bundle.nodes,
            "edges": graph_bundle.edges,
        },
        "results": results,
    }


def _discover_latest_results(config: MapConfig) -> dict[str, Path]:
    discovered: dict[str, Path] = {}
    for project in config.projects:
        benchmark_root = REPO_ROOT / project / "artifacts" / "official" / "benchmarks" / config.benchmark_name
        if config.run_name is not None:
            preferred_path = benchmark_root / config.run_name / "result.json"
            if not preferred_path.is_file():
                raise FileNotFoundError(
                    f"preferred explorer result missing for project={project} benchmark={config.benchmark_name} run={config.run_name}"
                )
            discovered[project] = preferred_path
            continue
        candidates = sorted(
            benchmark_root.glob("*/result.json"),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )
        if not candidates:
            raise FileNotFoundError(f"no official result found for project={project} benchmark={config.benchmark_name}")
        discovered[project] = candidates[0]
    return discovered


def _build_graph_bundle(config: MapConfig) -> GraphBundle:
    with config.network_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        edges: list[dict[str, object]] = []
        node_ids: set[int] = set()
        edge_lookup: dict[tuple[int, int], int] = {}
        edge_index_lookup: dict[int, dict[str, int]] = {}
        for row in reader:
            edge_id = int(row["edge_id"])
            origin = int(row["from"])
            destination = int(row["to"])
            edges.append(
                {
                    "edge_id": edge_id,
                    "from": origin,
                    "to": destination,
                    "length": _optional_float(row.get("length")),
                    "cost_mean": _optional_float(row.get("cost_mean")),
                    "cost_std": _optional_float(row.get("cost_std")),
                }
            )
            node_ids.add(origin)
            node_ids.add(destination)
            edge_lookup[(origin, destination)] = edge_id
            edge_index_lookup[edge_id] = {"from": origin, "to": destination}

    positions = _build_layout(
        layout_config=config.layout,
        nodes=sorted(node_ids),
        edges=edges,
    )
    nodes = [
        {
            "id": node_id,
            "x": positions[node_id][0],
            "y": positions[node_id][1],
        }
        for node_id in sorted(node_ids)
    ]
    return GraphBundle(
        nodes=nodes,
        edges=edges,
        edge_lookup=edge_lookup,
        edge_index_lookup=edge_index_lookup,
    )


def _build_layout(
    *,
    layout_config: dict[str, Any],
    nodes: list[int],
    edges: list[dict[str, object]],
) -> dict[int, tuple[float, float]]:
    layout_type = str(layout_config.get("type", "auto_seeded"))
    if layout_type == "manual":
        layout_path = layout_config.get("path")
        if layout_path is None:
            raise ValueError("manual layout requires layout.path")
        raw_layout = _read_json_mapping(_resolve_frontend_path(layout_path))
        positions = {
            int(node_id): (float(coords["x"]), float(coords["y"]))
            for node_id, coords in raw_layout.items()
            if isinstance(coords, dict) and "x" in coords and "y" in coords
        }
        missing_nodes = [node_id for node_id in nodes if node_id not in positions]
        if missing_nodes:
            raise ValueError(f"manual layout is missing node positions: {missing_nodes[:5]}")
        return positions

    graph = nx.Graph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from((int(edge["from"]), int(edge["to"])) for edge in edges)
    seed = int(layout_config.get("seed", 17))
    iterations = int(layout_config.get("iterations", 200))
    raw_positions = nx.spring_layout(graph, seed=seed, iterations=iterations)
    return _normalize_positions(raw_positions, nodes)


def _normalize_positions(
    raw_positions: dict[int, np.ndarray],
    nodes: list[int],
) -> dict[int, tuple[float, float]]:
    xs = [float(raw_positions[node_id][0]) for node_id in nodes]
    ys = [float(raw_positions[node_id][1]) for node_id in nodes]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    def normalize(value: float, lower: float, upper: float) -> float:
        if math.isclose(lower, upper):
            return 0.5
        return 0.08 + 0.84 * ((value - lower) / (upper - lower))

    positions: dict[int, tuple[float, float]] = {}
    for node_id in nodes:
        x_value = normalize(float(raw_positions[node_id][0]), min_x, max_x)
        y_value = 1.0 - normalize(float(raw_positions[node_id][1]), min_y, max_y)
        positions[node_id] = (round(x_value, 6), round(y_value, 6))
    return positions


def _load_od_pairs(odlists_path: Path, ref_name: str) -> list[tuple[int, int]]:
    payload = yaml.safe_load(odlists_path.read_text(encoding="utf-8")) or {}
    if not isinstance(payload, dict):
        raise TypeError(f"odlists payload must be a mapping: {odlists_path}")
    od_lists = payload.get("od_lists")
    if not isinstance(od_lists, dict):
        raise ValueError(f"od_lists mapping missing in {odlists_path}")
    raw_pairs = od_lists.get(ref_name)
    if not isinstance(raw_pairs, list) or not raw_pairs:
        raise ValueError(f"od reference {ref_name} missing or empty in {odlists_path}")
    pairs: list[tuple[int, int]] = []
    for raw_pair in raw_pairs:
        if not isinstance(raw_pair, list) or len(raw_pair) != 2:
            raise ValueError(f"invalid OD pair in {odlists_path}: {raw_pair!r}")
        pairs.append((int(raw_pair[0]), int(raw_pair[1])))
    return pairs


def _load_combined_od_pairs(odlists_path: Path, ref_names: tuple[str, ...]) -> list[tuple[int, int]]:
    ordered_pairs: list[tuple[int, int]] = []
    seen: set[tuple[int, int]] = set()
    for ref_name in ref_names:
        for pair in _load_od_pairs(odlists_path, ref_name):
            if pair in seen:
                continue
            seen.add(pair)
            ordered_pairs.append(pair)
    return ordered_pairs


def _extract_project_entries(
    *,
    project: str,
    result_root: Path,
    payload: dict[str, Any],
    graph_bundle: GraphBundle,
    exposed_ods: list[tuple[int, int]],
) -> dict[tuple[int, int], dict[str, object]]:
    if project == "DDP_R":
        return _extract_ddp_entries(payload=payload, graph_bundle=graph_bundle, exposed_ods=exposed_ods, result_root=result_root)
    if project == "CTD_R":
        return _extract_ctd_entries(result_root=result_root, graph_bundle=graph_bundle, exposed_ods=exposed_ods)
    if project == "GP3_R":
        return _extract_gp3_entries(payload=payload, graph_bundle=graph_bundle, exposed_ods=exposed_ods, result_root=result_root)
    if project == "SEGAC_R":
        return _extract_segac_entries(payload=payload, result_root=result_root, graph_bundle=graph_bundle, exposed_ods=exposed_ods)
    if project == "FMA_R":
        return _extract_fma_entries(payload=payload, graph_bundle=graph_bundle, exposed_ods=exposed_ods, result_root=result_root)
    if project == "GP4_R":
        return _extract_gp4_entries(result_root=result_root, graph_bundle=graph_bundle, exposed_ods=exposed_ods)
    if project == "GE_DDRL_R":
        return _extract_ge_ddrl_entries(payload=payload, graph_bundle=graph_bundle, exposed_ods=exposed_ods, result_root=result_root)
    raise ValueError(f"unsupported project adapter: {project}")


def _extract_ddp_entries(
    *,
    payload: dict[str, Any],
    graph_bundle: GraphBundle,
    exposed_ods: list[tuple[int, int]],
    result_root: Path,
) -> dict[tuple[int, int], dict[str, object]]:
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError(f"DDP batch result missing records: {result_root}")
    record_lookup = {
        (int(record["origin"]), int(record["destination"])): record
        for record in records
        if isinstance(record, dict)
    }
    network_path = _resolve_repo_path(payload["network"])
    ddp_settings = dict(payload.get("ddp") or {})
    network_cache: dict[Path, Network] = {}
    policy_cache: dict[tuple[str, float, int, tuple[float, float, int, int, float, float]], DecisionListPolicy] = {}
    entries: dict[tuple[int, int], dict[str, object]] = {}
    for origin, destination in exposed_ods:
        record = record_lookup.get((origin, destination))
        if record is None:
            continue
        path_nodes, path_note = _derive_ddp_path(
            network_path=network_path,
            origin=origin,
            destination=destination,
            zeta=float(payload["zeta"]),
            ddp_settings=ddp_settings,
            network_cache=network_cache,
            policy_cache=policy_cache,
        )
        entries[(origin, destination)] = _make_entry(
            project="DDP_R",
            origin=origin,
            destination=destination,
            path_nodes=path_nodes,
            path_edge_ids=_edge_ids_from_nodes(path_nodes, graph_bundle.edge_lookup),
            path_source="derived_ddp_nominal_policy",
            path_note=path_note,
            primary_metric_name=str(record.get("metric_name", "empirical_mean_std_objective")),
            primary_metric_value=record.get("metric_value"),
            stats={
                "empirical_mean": record.get("empirical_mean"),
                "empirical_std": record.get("empirical_std"),
                "empirical_sota_at_T": record.get("empirical_sota_at_T"),
                "competitive_ratio": record.get("competitive_ratio"),
                "failure_rate": record.get("failure_rate"),
                "time_budget": record.get("time_budget"),
                "let_cost": record.get("let_cost"),
            },
            timing=dict(record.get("timing") or {}),
            status=str(record.get("status", payload.get("status", "completed"))),
            run_name=str(payload.get("run_name")),
            result_path=result_root / "result.json",
        )
    return entries


def _derive_ddp_path(
    *,
    network_path: Path,
    origin: int,
    destination: int,
    zeta: float,
    ddp_settings: dict[str, Any],
    network_cache: dict[Path, Network],
    policy_cache: dict[tuple[str, float, int, tuple[float, float, int, int, float, float]], DecisionListPolicy],
) -> tuple[list[int], str]:
    if network_path not in network_cache:
        network_cache[network_path] = build_network(load_network_table(network_path))
    network = network_cache[network_path]
    ddp_signature = (
        float(ddp_settings.get("delta_z", 0.01)),
        float(ddp_settings.get("delta_pi", 1.0)),
        int(ddp_settings.get("max_policy_iterations", 100)),
        int(ddp_settings.get("max_value_iterations", 500)),
        float(ddp_settings.get("no_action_penalty_q", 100.0)),
        float(ddp_settings.get("no_action_penalty_j", 100.0)),
    )
    cache_key = (str(network_path), float(zeta), int(destination), ddp_signature)
    if cache_key not in policy_cache:
        evaluation = fit_policy(
            network=network,
            destination=destination - 1,
            zeta=zeta,
            delta_z=ddp_signature[0],
            delta_pi=ddp_signature[1],
            max_policy_iterations=ddp_signature[2],
            max_value_iterations=ddp_signature[3],
            no_action_penalty_q=ddp_signature[4],
            no_action_penalty_j=ddp_signature[5],
        )
        policy_cache[cache_key] = evaluation.policy
    policy = policy_cache[cache_key]
    path_zero_based, reached_destination = _trace_ddp_nominal_path(network, policy, origin - 1, destination - 1)
    if reached_destination:
        return [node_index + 1 for node_index in path_zero_based], "official DDP result rebuilt as a deterministic nominal decision-list path"
    fallback_path = _shortest_mean_path(network, origin - 1, destination - 1)
    return [node_index + 1 for node_index in fallback_path], "DDP nominal policy trace stalled; explorer fell back to the mean-cost shortest path to keep one display path"


def _trace_ddp_nominal_path(
    network: Network,
    policy: DecisionListPolicy,
    origin_index: int,
    destination_index: int,
) -> tuple[list[int], bool]:
    current_state = int(origin_index)
    visit_counts = np.zeros(network.node_count, dtype=int)
    path = [current_state]
    for _ in range(max(network.node_count * 2, 1)):
        if current_state == destination_index:
            return path, True
        observed_row = np.where(network.mean_matrix[current_state] > 0.0, 1.0, 0.0)
        try:
            next_state = select_action(
                policy=policy,
                current_state=current_state,
                observed_traversal_row=observed_row,
                visit_count=int(visit_counts[current_state]),
                forbidden_states=set(path),
            )
        except RuntimeError:
            return path, False
        visit_counts[current_state] += 1
        current_state = int(next_state)
        path.append(current_state)
    return path, current_state == destination_index


def _shortest_mean_path(network: Network, origin_index: int, destination_index: int) -> list[int]:
    distances = [float("inf")] * network.node_count
    previous: dict[int, int] = {}
    distances[origin_index] = 0.0
    frontier: list[tuple[float, int]] = [(0.0, origin_index)]
    while frontier:
        current_distance, current_node = heapq.heappop(frontier)
        if current_distance > distances[current_node]:
            continue
        if current_node == destination_index:
            break
        for next_node in network.outgoing_nodes[current_node]:
            next_distance = current_distance + float(network.mean_matrix[current_node, next_node])
            if next_distance < distances[next_node]:
                distances[next_node] = next_distance
                previous[next_node] = current_node
                heapq.heappush(frontier, (next_distance, next_node))
    if destination_index not in previous and destination_index != origin_index:
        raise ValueError(f"destination is unreachable: {origin_index + 1}->{destination_index + 1}")
    cursor = destination_index
    reversed_path = [cursor]
    while cursor != origin_index:
        cursor = previous[cursor]
        reversed_path.append(cursor)
    return list(reversed(reversed_path))


def _extract_ctd_entries(
    *,
    result_root: Path,
    graph_bundle: GraphBundle,
    exposed_ods: list[tuple[int, int]],
) -> dict[tuple[int, int], dict[str, object]]:
    exposed_set = set(exposed_ods)
    entries: dict[tuple[int, int], dict[str, object]] = {}
    for child_path in sorted((result_root / "rows").glob("*/result.json")):
        payload = _read_json_mapping(child_path)
        origin = int(payload["origin"])
        destination = int(payload["destination"])
        pair = (origin, destination)
        if pair not in exposed_set:
            continue
        benchmark_rows = payload.get("benchmark_rows") or []
        benchmark_row = benchmark_rows[0] if benchmark_rows else {}
        comparison_eval = dict(payload.get("comparison_eval") or {})
        path_nodes = _coerce_int_list(
            comparison_eval.get("policy_path_node_path")
            or _nested_mapping(payload, "final_path_from_mean_q").get("node_path")
            or _nested_mapping(payload, "let_path").get("node_path")
        )
        path_edge_ids = _coerce_int_list(
            comparison_eval.get("policy_path_edge_ids")
            or _nested_mapping(payload, "final_path_from_mean_q").get("edge_ids")
            or _nested_mapping(payload, "let_path").get("edge_ids")
        )
        entries[pair] = _make_entry(
            project="CTD_R",
            origin=origin,
            destination=destination,
            path_nodes=path_nodes,
            path_edge_ids=path_edge_ids or _edge_ids_from_nodes(path_nodes, graph_bundle.edge_lookup),
            path_source="official_ctd_child_result",
            path_note=str(
                comparison_eval.get("policy_path_source")
                or _nested_mapping(payload, "final_path_selection_audit").get("chosen_source")
                or "policy_consistent_selection"
            ),
            primary_metric_name=str(benchmark_row.get("primary_metric_name", "empirical_mean_std_objective")),
            primary_metric_value=benchmark_row.get("primary_metric_value"),
            stats={
                "empirical_mean": benchmark_row.get("empirical_mean"),
                "empirical_std": benchmark_row.get("empirical_std"),
                "empirical_sota_at_T": benchmark_row.get("empirical_sota_at_T"),
                "success_rate": comparison_eval.get("metric_value"),
                "time_budget": comparison_eval.get("time_budget"),
                "reference_path_success_rate": comparison_eval.get("reference_path_success_rate"),
                "let_path_success_rate": comparison_eval.get("let_path_success_rate"),
            },
            timing=dict(payload.get("timing") or {}),
            status=str(payload.get("status", "completed")),
            run_name=str(payload.get("run_name")),
            result_path=child_path,
        )
    return entries


def _extract_gp3_entries(
    *,
    payload: dict[str, Any],
    graph_bundle: GraphBundle,
    exposed_ods: list[tuple[int, int]],
    result_root: Path,
) -> dict[tuple[int, int], dict[str, object]]:
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError(f"GP3 batch result missing records: {result_root}")
    record_lookup = {
        (int(record["origin"]), int(record["destination"])): record
        for record in records
        if isinstance(record, dict)
    }
    entries: dict[tuple[int, int], dict[str, object]] = {}
    for origin, destination in exposed_ods:
        record = record_lookup.get((origin, destination))
        if record is None:
            continue
        path_nodes = _coerce_int_list(record.get("path_node_sequence"))
        path_edge_ids = _coerce_int_list(record.get("path_edge_indices"))
        entries[(origin, destination)] = _make_entry(
            project="GP3_R",
            origin=origin,
            destination=destination,
            path_nodes=path_nodes,
            path_edge_ids=path_edge_ids or _edge_ids_from_nodes(path_nodes, graph_bundle.edge_lookup),
            path_source="official_gp3_record",
            path_note="exact planner path from the official GP3 batch record",
            primary_metric_name=str(record.get("metric_name", "empirical_mean_std_objective")),
            primary_metric_value=record.get("metric_value"),
            stats={
                "empirical_mean": record.get("empirical_mean"),
                "empirical_std": record.get("empirical_std"),
                "empirical_sota_at_T": record.get("empirical_sota_at_T"),
                "competitive_ratio": record.get("competitive_ratio"),
                "relative_gap": record.get("relative_gap"),
                "objective_value": record.get("objective_value"),
                "let_cost": record.get("let_cost"),
            },
            timing=dict(record.get("timing") or {}),
            status=str(record.get("status", payload.get("status", "completed"))),
            run_name=str(payload.get("run_name")),
            result_path=result_root / "result.json",
        )
    return entries


def _extract_segac_entries(
    *,
    payload: dict[str, Any],
    result_root: Path,
    graph_bundle: GraphBundle,
    exposed_ods: list[tuple[int, int]],
) -> dict[tuple[int, int], dict[str, object]]:
    exposed_set = set(exposed_ods)
    entries: dict[tuple[int, int], dict[str, object]] = {}
    map_cache: dict[Path, MapInfo] = {}
    for child_path in sorted((result_root / "rows").glob("*/result.json")):
        child_payload = _read_json_mapping(child_path)
        origin = int(child_payload["origin"])
        destination = int(child_payload["destination"])
        pair = (origin, destination)
        if pair not in exposed_set:
            continue
        try:
            path_nodes, path_note = _derive_segac_path(payload=child_payload, map_cache=map_cache)
            path_source = "derived_segac_checkpoint_rollout"
        except Exception:
            network_path = _resolve_repo_path(child_payload["network"])
            if network_path not in map_cache:
                map_cache[network_path] = MapInfo(str(network_path), is_multi=True)
            map_info = map_cache[network_path]
            path_nodes = [int(node_id) for node_id in map_info.get_let_path(origin, destination)]
            path_note = "row checkpoint is incompatible with the current SEGAC policy loader; explorer falls back to the LET surrogate path for display only"
            path_source = "surrogate_segac_let_path"
        entries[pair] = _make_entry(
            project="SEGAC_R",
            origin=origin,
            destination=destination,
            path_nodes=path_nodes,
            path_edge_ids=_edge_ids_from_nodes(path_nodes, graph_bundle.edge_lookup),
            path_source=path_source,
            path_note=path_note,
            primary_metric_name="mean_score",
            primary_metric_value=child_payload.get("mean_score"),
            stats={
                "std_score": child_payload.get("std_score"),
                "train_mean_score": child_payload.get("train_mean_score"),
                "best_metric": child_payload.get("best_metric"),
                "budget": child_payload.get("budget"),
                "t_let": child_payload.get("t_let"),
            },
            timing=dict(child_payload.get("timing") or {}),
            status=str(child_payload.get("status", "completed")),
            run_name=str(child_payload.get("run_name")),
            result_path=child_path,
        )
    root_record_lookup: dict[tuple[int, int], dict[str, Any]] = {}
    for key_name in ("train_eval_records", "eval_records", "records"):
        raw_records = payload.get(key_name)
        if not isinstance(raw_records, list):
            continue
        for raw_record in raw_records:
            if not isinstance(raw_record, dict):
                continue
            pair = _parse_od_label(raw_record.get("od"))
            if pair is None:
                continue
            root_record_lookup[pair] = dict(raw_record)

    fallback_checkpoint = _optional_str(payload.get("checkpoint_path")) or _optional_str(payload.get("best_checkpoint_path"))
    if fallback_checkpoint is None:
        return entries

    network_path = _resolve_repo_path(payload["network"])
    policy_mode = str(payload.get("policy_mode", "off-policy"))
    budget_alpha = float(payload.get("budget_alpha", 1.05))
    for origin, destination in exposed_ods:
        pair = (origin, destination)
        if pair in entries:
            continue
        root_record = root_record_lookup.get(pair)
        if root_record is None:
            continue
        try:
            path_nodes, path_note, time_budget, t_let = _derive_segac_path_from_checkpoint(
                network_path=network_path,
                origin=origin,
                destination=destination,
                policy_mode=policy_mode,
                checkpoint_path=fallback_checkpoint,
                budget_alpha=budget_alpha,
                map_cache=map_cache,
            )
            path_source = "derived_segac_root_checkpoint"
        except Exception:
            if network_path not in map_cache:
                map_cache[network_path] = MapInfo(str(network_path), is_multi=True)
            map_info = map_cache[network_path]
            t_let = float(map_info.get_let_time(origin, destination))
            time_budget = float(budget_alpha * t_let)
            path_nodes = [int(node_id) for node_id in map_info.get_let_path(origin, destination)]
            path_note = "row checkpoint missing and root shared checkpoint is incompatible with the current SEGAC policy; explorer falls back to the LET surrogate path for display only"
            path_source = "surrogate_segac_let_path"
        entries[pair] = _make_entry(
            project="SEGAC_R",
            origin=origin,
            destination=destination,
            path_nodes=path_nodes,
            path_edge_ids=_edge_ids_from_nodes(path_nodes, graph_bundle.edge_lookup),
            path_source=path_source,
            path_note=path_note,
            primary_metric_name="mean_score",
            primary_metric_value=root_record.get("mean_score"),
            stats={
                "budget": time_budget,
                "t_let": t_let,
            },
            timing=dict(payload.get("timing") or {}),
            status=str(payload.get("status", "completed")),
            run_name=str(payload.get("run_name")),
            result_path=result_root / "result.json",
        )
    return entries


def _derive_segac_path(
    *,
    payload: dict[str, Any],
    map_cache: dict[Path, MapInfo],
) -> tuple[list[int], str]:
    network_path = _resolve_repo_path(payload["network"])
    if network_path not in map_cache:
        map_cache[network_path] = MapInfo(str(network_path), is_multi=True)
    map_info = map_cache[network_path]
    origin = int(payload["origin"])
    destination = int(payload["destination"])
    policy_mode = str(payload.get("policy_mode", "off-policy"))
    time_budget = float(payload["budget"])
    checkpoint_path = str(payload["checkpoint_path"])
    env = Env(map_info=map_info, origin=origin, destination=destination, max_steps=max(map_info.n_node * 2, 1))
    trainer = GeneralizedAC(
        env=env,
        time_budget=time_budget,
        buffer_size=1,
        lr=1e-2,
        mode=policy_mode,
        with_critic=True,
        device="cpu",
        loss_type="mse",
        use_episode_budget=False,
    )
    trainer.load(checkpoint_path, load_opt=False)
    trainer.policy.eval()
    env.reset()
    state = build_state_ids_with_time(env, time_budget)
    fallback_used = False
    with torch.no_grad():
        for _ in range(max(map_info.n_node * 2, 1)):
            if env.position == env.destination or env.cost_time > time_budget:
                break
            mask = env.get_agent_mask(one_hot=True)
            dist = trainer.policy._distribution(state, mask)
            action = int(torch.argmax(dist.logits, dim=-1).item()) + 1
            if action in env.path:
                action = trainer._teacher_action(0.0)
                fallback_used = True
            mean_cost = float(env.map_info.get_edge_weight([env.position, action]))
            env._move_to(action)
            env.step_cnt += 1
            env.cost_time += mean_cost
            env.path.append(env.position)
            env._update_done()
            state = build_state_ids_with_time(env, time_budget)
        if env.position != env.destination:
            tail = env.map_info.get_let_path(env.position, env.destination)
            if tail and len(tail) > 1:
                env.path.extend(int(node) for node in tail[1:])
                fallback_used = True
    if fallback_used:
        return list(env.path), "official SEGAC checkpoint traced with deterministic argmax policy and LET fallback on loops"
    return list(env.path), "official SEGAC checkpoint traced with deterministic argmax policy"


def _derive_segac_path_from_checkpoint(
    *,
    network_path: Path,
    origin: int,
    destination: int,
    policy_mode: str,
    checkpoint_path: str,
    budget_alpha: float,
    map_cache: dict[Path, MapInfo],
) -> tuple[list[int], str, float, float]:
    if network_path not in map_cache:
        map_cache[network_path] = MapInfo(str(network_path), is_multi=True)
    map_info = map_cache[network_path]
    t_let = float(map_info.get_let_time(origin, destination))
    time_budget = float(budget_alpha * t_let)
    env = Env(map_info=map_info, origin=origin, destination=destination, max_steps=max(map_info.n_node * 2, 1))
    trainer = GeneralizedAC(
        env=env,
        time_budget=time_budget,
        buffer_size=1,
        lr=1e-2,
        mode=policy_mode,
        with_critic=True,
        device="cpu",
        loss_type="mse",
        use_episode_budget=False,
    )
    trainer.load(checkpoint_path, load_opt=False)
    trainer.policy.eval()
    env.reset()
    state = build_state_ids_with_time(env, time_budget)
    fallback_used = False
    with torch.no_grad():
        for _ in range(max(map_info.n_node * 2, 1)):
            if env.position == env.destination or env.cost_time > time_budget:
                break
            mask = env.get_agent_mask(one_hot=True)
            dist = trainer.policy._distribution(state, mask)
            action = int(torch.argmax(dist.logits, dim=-1).item()) + 1
            if action in env.path:
                action = trainer._teacher_action(0.0)
                fallback_used = True
            mean_cost = float(env.map_info.get_edge_weight([env.position, action]))
            env._move_to(action)
            env.step_cnt += 1
            env.cost_time += mean_cost
            env.path.append(env.position)
            env._update_done()
            state = build_state_ids_with_time(env, time_budget)
        if env.position != env.destination:
            tail = env.map_info.get_let_path(env.position, env.destination)
            if tail and len(tail) > 1:
                env.path.extend(int(node) for node in tail[1:])
                fallback_used = True
    if fallback_used:
        return (
            list(env.path),
            "row checkpoint missing; explorer traced the root SEGAC batch checkpoint and added LET fallback where needed",
            time_budget,
            t_let,
        )
    return list(env.path), "row checkpoint missing; explorer traced the root SEGAC batch checkpoint", time_budget, t_let


def _extract_fma_entries(
    *,
    payload: dict[str, Any],
    graph_bundle: GraphBundle,
    exposed_ods: list[tuple[int, int]],
    result_root: Path,
) -> dict[tuple[int, int], dict[str, object]]:
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError(f"FMA batch result missing records: {result_root}")
    record_lookup = {
        (int(record["origin"]), int(record["destination"])): record
        for record in records
        if isinstance(record, dict)
    }
    entries: dict[tuple[int, int], dict[str, object]] = {}
    for origin, destination in exposed_ods:
        record = record_lookup.get((origin, destination))
        if record is None:
            continue
        path_nodes = _coerce_int_list(record.get("reproduction_node_path") or record.get("baseline_node_path"))
        entries[(origin, destination)] = _make_entry(
            project="FMA_R",
            origin=origin,
            destination=destination,
            path_nodes=path_nodes,
            path_edge_ids=_edge_ids_from_nodes(path_nodes, graph_bundle.edge_lookup),
            path_source="official_fma_record",
            path_note="reproduced RFMA path from the official comparison record",
            primary_metric_name=str(record.get("metric_name", "sota_lower_bound")),
            primary_metric_value=record.get("metric_value"),
            stats={
                "baseline_metric_value": record.get("baseline_metric_value"),
                "prob_true_diff": record.get("prob_true_diff"),
                "g_delay_bound_diff": record.get("g_delay_bound_diff"),
                "on_time_lower_diff": record.get("on_time_lower_diff"),
            },
            timing={
                "offline_time_s": record.get("offline_time_s"),
                "decision_time_s": record.get("decision_time_s"),
                "total_time_s": record.get("total_time_s"),
            },
            status=str(record.get("status", payload.get("status", "completed"))),
            run_name=str(payload.get("run_name")),
            result_path=result_root / "result.json",
        )
    return entries


def _extract_gp4_entries(
    *,
    result_root: Path,
    graph_bundle: GraphBundle,
    exposed_ods: list[tuple[int, int]],
) -> dict[tuple[int, int], dict[str, object]]:
    exposed_set = set(exposed_ods)
    entries: dict[tuple[int, int], dict[str, object]] = {}
    for child_path in sorted((result_root / "children").glob("*/result.json")):
        payload = _read_json_mapping(child_path)
        origin = int(payload["origin"])
        destination = int(payload["destination"])
        pair = (origin, destination)
        if pair not in exposed_set:
            continue
        path_edge_ids = _normalize_edge_id_sequence(
            _coerce_int_list(payload.get("selected_path_edge_ids")),
            graph_bundle.edge_index_lookup,
        )
        path_nodes = _path_nodes_from_edge_ids(path_edge_ids, graph_bundle.edge_index_lookup)
        entries[pair] = _make_entry(
            project="GP4_R",
            origin=origin,
            destination=destination,
            path_nodes=path_nodes,
            path_edge_ids=path_edge_ids,
            path_source="official_gp4_child_result",
            path_note="representative GP4 path from the official child result",
            primary_metric_name=str(payload.get("primary_metric_name", payload.get("metric_name", "empirical_sota_at_T"))),
            primary_metric_value=payload.get("primary_metric_value", payload.get("metric_value")),
            stats={
                "empirical_mean": payload.get("empirical_mean"),
                "empirical_std": payload.get("empirical_std"),
                "empirical_t_alpha": payload.get("empirical_t_alpha"),
                "empirical_sota_at_T": payload.get("empirical_sota_at_T"),
                "decision_value": payload.get("decision_value"),
                "time_budget": payload.get("time_budget"),
                "baseline_path_mean": payload.get("baseline_path_mean"),
                "baseline_path_var": payload.get("baseline_path_var"),
            },
            timing=dict(payload.get("timing") or {}),
            status=str(payload.get("status", "completed")),
            run_name=str(payload.get("run_name")),
            result_path=child_path,
        )
    return entries


def _extract_ge_ddrl_entries(
    *,
    payload: dict[str, Any],
    graph_bundle: GraphBundle,
    exposed_ods: list[tuple[int, int]],
    result_root: Path,
) -> dict[tuple[int, int], dict[str, object]]:
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError(f"GE-DDRL batch result missing records: {result_root}")
    record_lookup = {
        (int(record["origin"]), int(record["destination"])): record
        for record in records
        if isinstance(record, dict)
    }
    benchmark_rows = payload.get("benchmark_rows") or []
    benchmark_row = benchmark_rows[0] if benchmark_rows else {}
    shared_timing = dict(payload.get("timing") or {})
    entries: dict[tuple[int, int], dict[str, object]] = {}
    for origin, destination in exposed_ods:
        record = record_lookup.get((origin, destination))
        if record is None:
            path_nodes = _shortest_path_from_graph_bundle(graph_bundle, origin, destination)
            entries[(origin, destination)] = _make_entry(
                project="GE_DDRL_R",
                origin=origin,
                destination=destination,
                path_nodes=path_nodes,
                path_edge_ids=_edge_ids_from_nodes(path_nodes, graph_bundle.edge_lookup),
                path_source="fallback_shortest_path",
                path_note="fallback shortest path",
                primary_metric_name=str(benchmark_row.get("primary_metric_name", "success_rate")),
                primary_metric_value=benchmark_row.get("primary_metric_value"),
                stats={},
                timing=shared_timing,
                status=str(payload.get("status", "completed")),
                run_name=str(payload.get("run_name")),
                result_path=result_root / "result.json",
            )
            continue
        path_nodes = _coerce_int_list(record.get("selected_path_nodes"))
        path_edge_ids = _coerce_int_list(record.get("selected_edge_ids")) or _edge_ids_from_nodes(path_nodes, graph_bundle.edge_lookup)
        record_split = _optional_str(record.get("record_split"))
        path_note = "official GE-DDRL path from the maintained training-core result"
        if record_split is not None:
            path_note = f"{path_note} ({record_split} split)"
        entries[(origin, destination)] = _make_entry(
            project="GE_DDRL_R",
            origin=origin,
            destination=destination,
            path_nodes=path_nodes,
            path_edge_ids=path_edge_ids,
            path_source="official_ge_ddrl_record",
            path_note=path_note,
            primary_metric_name="success_rate",
            primary_metric_value=record.get("success_rate"),
            stats={
                "empirical_mean_time": record.get("empirical_mean_time"),
                "empirical_std_time": record.get("empirical_std_time"),
                "empirical_t_alpha": record.get("empirical_t_alpha"),
                "success_rate": record.get("success_rate"),
                "time_budget": record.get("time_budget"),
                "planned_mean_time": record.get("planned_mean_time"),
                "sample_count": record.get("sample_count"),
                "aggregate_primary_metric_name": benchmark_row.get("primary_metric_name"),
                "aggregate_primary_metric_value": benchmark_row.get("primary_metric_value"),
            },
            timing=shared_timing,
            status=str(payload.get("status", "completed")),
            run_name=str(payload.get("run_name")),
            result_path=result_root / "result.json",
        )
    return entries


def _make_entry(
    *,
    project: str,
    origin: int,
    destination: int,
    path_nodes: list[int],
    path_edge_ids: list[int],
    path_source: str,
    path_note: str,
    primary_metric_name: str,
    primary_metric_value: object,
    stats: dict[str, object],
    timing: dict[str, Any],
    status: str,
    run_name: str,
    result_path: Path,
) -> dict[str, object]:
    return {
        "project": project,
        "algorithm_id": project,
        "algorithm_label": PROJECT_LABELS[project],
        "task_family": PROJECT_TASK_FAMILY[project],
        "color": PROJECT_COLORS[project],
        "origin": int(origin),
        "destination": int(destination),
        "od": f"{int(origin)}->{int(destination)}",
        "path_nodes": [int(node_id) for node_id in path_nodes],
        "path_edge_ids": [int(edge_id) for edge_id in path_edge_ids],
        "path_source": path_source,
        "path_note": path_note,
        "primary_metric_name": primary_metric_name,
        "primary_metric_value": _optional_float(primary_metric_value),
        "stats": {
            key: value
            for key, value in {
                name: _optional_float(raw_value) if isinstance(raw_value, (str, int, float)) or raw_value is None else raw_value
                for name, raw_value in stats.items()
            }.items()
            if value is not None
        },
        "timing": {
            key: _optional_float(value)
            for key, value in timing.items()
            if _optional_float(value) is not None
        },
        "status": status,
        "run_name": run_name,
        "result_path": str(result_path),
    }


def _edge_ids_from_nodes(path_nodes: list[int], edge_lookup: dict[tuple[int, int], int]) -> list[int]:
    if not path_nodes or len(path_nodes) < 2:
        return []
    edge_ids: list[int] = []
    for start_node, end_node in zip(path_nodes, path_nodes[1:]):
        edge_id = edge_lookup.get((int(start_node), int(end_node)))
        if edge_id is None:
            raise ValueError(f"missing edge for path segment {start_node}->{end_node}")
        edge_ids.append(edge_id)
    return edge_ids


def _path_nodes_from_edge_ids(
    edge_ids: list[int],
    edge_index_lookup: dict[int, dict[str, int]],
) -> list[int]:
    if not edge_ids:
        return []
    nodes: list[int] = []
    for edge_id in edge_ids:
        edge = edge_index_lookup.get(int(edge_id))
        if edge is None:
            raise ValueError(f"unknown edge id in path: {edge_id}")
        if not nodes:
            nodes.append(int(edge["from"]))
        elif nodes[-1] != int(edge["from"]):
            nodes.append(int(edge["from"]))
        nodes.append(int(edge["to"]))
    return nodes


def _shortest_path_from_graph_bundle(
    graph_bundle: GraphBundle,
    origin: int,
    destination: int,
) -> list[int]:
    graph = nx.DiGraph()
    for edge in graph_bundle.edges:
        graph.add_edge(
            int(edge["from"]),
            int(edge["to"]),
            weight=float(edge.get("cost_mean") or 1.0),
        )
    return [int(node_id) for node_id in nx.shortest_path(graph, source=int(origin), target=int(destination), weight="weight")]


def _normalize_edge_id_sequence(
    edge_ids: list[int],
    edge_index_lookup: dict[int, dict[str, int]],
) -> list[int]:
    normalized: list[int] = []
    for edge_id in edge_ids:
        int_edge_id = int(edge_id)
        if int_edge_id in edge_index_lookup:
            normalized.append(int_edge_id)
            continue
        shifted_edge_id = int_edge_id + 1
        if shifted_edge_id in edge_index_lookup:
            normalized.append(shifted_edge_id)
            continue
        raise ValueError(f"unknown edge id in path: {edge_id}")
    return normalized


def _resolve_repo_path(raw_path: str | Path) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate.resolve()
    return (REPO_ROOT / candidate).resolve()


def _resolve_frontend_path(raw_path: str | Path) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate.resolve()
    return (FRONTEND_ROOT / candidate).resolve() if not str(candidate).startswith("frontend/") else (REPO_ROOT / candidate).resolve()


def _read_json_mapping(path: str | Path) -> dict[str, Any]:
    resolved_path = Path(path).resolve()
    payload = json.loads(resolved_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"json payload must be a mapping: {resolved_path}")
    return payload


def _optional_float(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)
    try:
        stripped = str(value).strip()
        if not stripped:
            return None
        return float(stripped)
    except (TypeError, ValueError):
        return None


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _coerce_int_list(value: object) -> list[int]:
    if not isinstance(value, list):
        return []
    return [int(item) for item in value]


def _nested_mapping(payload: dict[str, Any], key: str) -> dict[str, Any]:
    value = payload.get(key)
    if isinstance(value, dict):
        return value
    return {}


def _dataset_family_from_map(map_id: str) -> str:
    return str(map_id)


def _parse_od_label(raw_value: object) -> tuple[int, int] | None:
    text = _optional_str(raw_value)
    if text is None or "->" not in text:
        return None
    left, right = text.split("->", maxsplit=1)
    return int(left), int(right)


def _resolve_exposed_ods_refs(raw_payload: dict[str, Any], config_path: Path) -> tuple[str, ...]:
    raw_refs = raw_payload.get("exposed_ods_refs")
    if isinstance(raw_refs, list) and raw_refs:
        refs = tuple(str(item) for item in raw_refs)
        return refs
    raw_ref = raw_payload.get("exposed_ods_ref")
    if raw_ref is not None:
        return (str(raw_ref),)
    raise ValueError(f"map config must provide exposed_ods_ref or exposed_ods_refs: {config_path}")
