from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parents[1]
PAPER_DIR = REPO_ROOT / "MyPaper"
MPLCONFIGDIR = PAPER_DIR / ".mplconfig"
MPLCONFIGDIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPLCONFIGDIR))

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from matplotlib.patches import FancyArrowPatch


OUTPUT_DIR = PAPER_DIR / "generated_figures"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IEEE_SERIF_FONTS = [
    "Times New Roman",
    "Nimbus Roman",
    "Liberation Serif",
    "DejaVu Serif",
]

NODE_COLOR = "#4C647A"
EDGE_COLOR = "#7A7F87"
GRID_COLOR = "#D0D0D0"
SEED = 42


def load_edge_table_csv(
    path: str | Path,
    *,
    source_col: str = "from",
    target_col: str = "to",
) -> pd.DataFrame:
    df = pd.read_csv(path)
    df[source_col] = df[source_col].astype(int)
    df[target_col] = df[target_col].astype(int)
    return df


def load_node_coordinates_geojson(path: str | Path) -> pd.DataFrame:
    payload = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    rows: list[dict[str, float | int]] = []
    for feature in payload.get("features", []):
        properties = dict(feature.get("properties") or {})
        geometry = feature.get("geometry") or {}
        coords = geometry.get("coordinates") or []
        if len(coords) < 2:
            continue
        node_id = properties.get("id")
        if node_id is None:
            continue
        rows.append(
            {
                "node_id": int(node_id),
                "x": float(properties.get("x", coords[0])),
                "y": float(properties.get("y", coords[1])),
            }
        )
    return pd.DataFrame(rows)


def load_edge_geometry_geojson(path: str | Path) -> pd.DataFrame:
    payload = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    rows: list[dict[str, object]] = []
    for feature in payload.get("features", []):
        properties = dict(feature.get("properties") or {})
        geometry = feature.get("geometry") or {}
        coords = geometry.get("coordinates") or []
        source = properties.get("init_node")
        target = properties.get("term_node")
        if source is None or target is None:
            continue
        if geometry.get("type") == "LineString":
            path_coords = [(float(x), float(y)) for x, y in coords]
        else:
            path_coords = []
        rows.append(
            {
                "from": int(source),
                "to": int(target),
                "geometry": path_coords,
            }
        )
    return pd.DataFrame(rows)


def build_directed_graph(
    nodes_df: pd.DataFrame,
    edges_df: pd.DataFrame,
    *,
    node_id_col: str = "node_id",
    source_col: str = "from",
    target_col: str = "to",
) -> nx.DiGraph:
    graph = nx.DiGraph()
    for node_id in nodes_df[node_id_col].astype(int).tolist():
        graph.add_node(int(node_id))
    for _, row in edges_df.iterrows():
        graph.add_edge(int(row[source_col]), int(row[target_col]))
    return graph


def resolve_positions(
    nodes_df: pd.DataFrame,
    edges_df: pd.DataFrame,
    *,
    node_id_col: str = "node_id",
    source_col: str = "from",
    target_col: str = "to",
    x_col: str | None = "x",
    y_col: str | None = "y",
    seed: int = SEED,
) -> dict[int, tuple[float, float]]:
    if x_col and y_col and x_col in nodes_df.columns and y_col in nodes_df.columns:
        return {
            int(row[node_id_col]): (float(row[x_col]), float(row[y_col]))
            for _, row in nodes_df.iterrows()
        }

    graph = build_directed_graph(
        nodes_df,
        edges_df,
        node_id_col=node_id_col,
        source_col=source_col,
        target_col=target_col,
    )
    layout = nx.spring_layout(graph, seed=seed)
    return {int(node_id): (float(pos[0]), float(pos[1])) for node_id, pos in layout.items()}


def build_edge_paths(
    edges_df: pd.DataFrame,
    positions: dict[int, tuple[float, float]],
    *,
    source_col: str = "from",
    target_col: str = "to",
    geometry_col: str | None = None,
) -> list[list[tuple[float, float]]]:
    paths: list[list[tuple[float, float]]] = []
    for _, row in edges_df.iterrows():
        if geometry_col and geometry_col in edges_df.columns and isinstance(row.get(geometry_col), list) and row.get(geometry_col):
            coords = [(float(x), float(y)) for x, y in row[geometry_col]]
            paths.append(coords)
            continue
        source = int(row[source_col])
        target = int(row[target_col])
        if source in positions and target in positions:
            paths.append([positions[source], positions[target]])
    return paths


def draw_network_connectivity(
    ax: plt.Axes,
    nodes_df: pd.DataFrame,
    edges_df: pd.DataFrame,
    *,
    title: str,
    node_id_col: str = "node_id",
    source_col: str = "from",
    target_col: str = "to",
    x_col: str | None = "x",
    y_col: str | None = "y",
    geometry_col: str | None = None,
    label_nodes: bool = False,
    node_size: float = 10.0,
    node_color: str = NODE_COLOR,
    edge_color: str = EDGE_COLOR,
    edge_width: float = 0.45,
    edge_alpha: float = 0.75,
    arrow_size: float = 4.0,
    label_fontsize: float = 5.5,
) -> None:
    positions = resolve_positions(
        nodes_df,
        edges_df,
        node_id_col=node_id_col,
        source_col=source_col,
        target_col=target_col,
        x_col=x_col,
        y_col=y_col,
    )
    edge_paths = build_edge_paths(
        edges_df,
        positions,
        source_col=source_col,
        target_col=target_col,
        geometry_col=geometry_col,
    )

    xs: list[float] = []
    ys: list[float] = []
    for coords in edge_paths:
        xs.extend([x for x, _ in coords])
        ys.extend([y for _, y in coords])

    for coords in edge_paths:
        x_values = [x for x, _ in coords]
        y_values = [y for _, y in coords]
        ax.plot(
            x_values,
            y_values,
            color=edge_color,
            linewidth=edge_width,
            alpha=edge_alpha,
            solid_capstyle="round",
            zorder=1,
        )
        if len(coords) >= 2:
            arrow = FancyArrowPatch(
                coords[-2],
                coords[-1],
                arrowstyle="-|>",
                mutation_scale=arrow_size,
                color=edge_color,
                linewidth=edge_width,
                alpha=edge_alpha,
                shrinkA=0.0,
                shrinkB=0.0,
                zorder=2,
            )
            ax.add_patch(arrow)

    node_x = [positions[int(node_id)][0] for node_id in nodes_df[node_id_col].astype(int).tolist()]
    node_y = [positions[int(node_id)][1] for node_id in nodes_df[node_id_col].astype(int).tolist()]
    ax.scatter(
        node_x,
        node_y,
        s=node_size,
        c=node_color,
        edgecolors="black",
        linewidths=0.25,
        zorder=3,
    )

    if label_nodes:
        offset = (max(ys) - min(ys)) * 0.008 if ys else 0.01
        for node_id, (x_pos, y_pos) in positions.items():
            ax.text(
                x_pos,
                y_pos + offset,
                str(node_id),
                fontsize=label_fontsize,
                ha="center",
                va="bottom",
                color="black",
                zorder=4,
            )

    if xs and ys:
        x_margin = (max(xs) - min(xs)) * 0.04
        y_margin = (max(ys) - min(ys)) * 0.04
        ax.set_xlim(min(xs) - x_margin, max(xs) + x_margin)
        ax.set_ylim(min(ys) - y_margin, max(ys) + y_margin)

    ax.set_aspect("equal", adjustable="box")
    ax.set_title(title, pad=10)
    ax.set_facecolor("white")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)


def save_figure(fig: plt.Figure, output_stem: str | Path) -> dict[str, Path]:
    stem = Path(output_stem)
    if not stem.is_absolute():
        stem = OUTPUT_DIR / stem
    stem.parent.mkdir(parents=True, exist_ok=True)
    png_path = stem.with_suffix(".png")
    pdf_path = stem.with_suffix(".pdf")
    fig.savefig(png_path, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    print(f"Saved: {png_path}")
    print(f"Saved: {pdf_path}")
    return {"png": png_path, "pdf": pdf_path}


def plot_network_connectivity(
    nodes_df: pd.DataFrame,
    edges_df: pd.DataFrame,
    *,
    title: str,
    output_stem: str | Path,
    node_id_col: str = "node_id",
    source_col: str = "from",
    target_col: str = "to",
    x_col: str | None = "x",
    y_col: str | None = "y",
    geometry_col: str | None = None,
    label_nodes: bool = False,
    figsize: tuple[float, float] = (7.2, 5.4),
    node_size: float = 10.0,
    edge_width: float = 0.45,
    arrow_size: float = 4.0,
    label_fontsize: float = 5.5,
) -> dict[str, Path]:
    with plt.rc_context(
        {
            "font.family": "serif",
            "font.serif": IEEE_SERIF_FONTS,
            "axes.edgecolor": "black",
            "axes.linewidth": 0.8,
            "axes.titlesize": 12,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "savefig.dpi": 300,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    ):
        fig, ax = plt.subplots(figsize=figsize)
        draw_network_connectivity(
            ax,
            nodes_df,
            edges_df,
            title=title,
            node_id_col=node_id_col,
            source_col=source_col,
            target_col=target_col,
            x_col=x_col,
            y_col=y_col,
            geometry_col=geometry_col,
            label_nodes=label_nodes,
            node_size=node_size,
            edge_width=edge_width,
            arrow_size=arrow_size,
            label_fontsize=label_fontsize,
        )
        return save_figure(fig, output_stem)


def plot_network_connectivity_comparison(
    panel_specs: Iterable[dict[str, object]],
    *,
    output_stem: str | Path,
    figsize: tuple[float, float] = (13.6, 5.8),
) -> dict[str, Path]:
    specs = list(panel_specs)
    with plt.rc_context(
        {
            "font.family": "serif",
            "font.serif": IEEE_SERIF_FONTS,
            "axes.edgecolor": "black",
            "axes.linewidth": 0.8,
            "axes.titlesize": 12,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "savefig.dpi": 300,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    ):
        fig, axes = plt.subplots(1, len(specs), figsize=figsize)
        if len(specs) == 1:
            axes = [axes]
        for ax, spec in zip(axes, specs):
            draw_network_connectivity(
                ax,
                spec["nodes_df"],
                spec["edges_df"],
                title=str(spec["title"]),
                node_id_col=str(spec.get("node_id_col", "node_id")),
                source_col=str(spec.get("source_col", "from")),
                target_col=str(spec.get("target_col", "to")),
                x_col=spec.get("x_col", "x"),
                y_col=spec.get("y_col", "y"),
                geometry_col=spec.get("geometry_col"),
                label_nodes=bool(spec.get("label_nodes", False)),
                node_size=float(spec.get("node_size", 10.0)),
                edge_width=float(spec.get("edge_width", 0.45)),
                arrow_size=float(spec.get("arrow_size", 4.0)),
                label_fontsize=float(spec.get("label_fontsize", 5.5)),
            )
        fig.tight_layout()
        return save_figure(fig, output_stem)


def build_siouxfalls_inputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    nodes_df = load_node_coordinates_geojson(
        REPO_ROOT / "CTD_R" / "data" / "TransportationNetworks" / "SiouxFalls" / "SiouxFallsCoordinates.geojson"
    )
    edges_df = load_edge_table_csv(REPO_ROOT / "data" / "datasets" / "siouxfalls" / "edges.csv")
    return nodes_df, edges_df


def build_anaheim_inputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    nodes_df = load_node_coordinates_geojson(
        REPO_ROOT / "CTD_R" / "data" / "TransportationNetworks" / "Anaheim" / "anaheim_nodes.geojson"
    )
    edge_geometry_df = load_edge_geometry_geojson(
        REPO_ROOT / "CTD_R" / "data" / "TransportationNetworks" / "Anaheim" / "anaheim.geojson"
    )
    edge_table_df = load_edge_table_csv(REPO_ROOT / "data" / "datasets" / "anaheim" / "edges.csv")
    edges_df = edge_table_df.merge(
        edge_geometry_df,
        on=["from", "to"],
        how="left",
        validate="one_to_one",
    )
    return nodes_df, edges_df


def generate_default_connectivity_figures() -> dict[str, dict[str, Path]]:
    sioux_nodes, sioux_edges = build_siouxfalls_inputs()
    anaheim_nodes, anaheim_edges = build_anaheim_inputs()

    outputs: dict[str, dict[str, Path]] = {}
    outputs["siouxfalls"] = plot_network_connectivity(
        sioux_nodes,
        sioux_edges,
        title="SiouxFalls Network Connectivity",
        output_stem="siouxfalls_connectivity",
        label_nodes=True,
        figsize=(7.0, 5.2),
        node_size=26.0,
        edge_width=0.7,
        arrow_size=7.0,
        label_fontsize=6.0,
    )
    outputs["anaheim"] = plot_network_connectivity(
        anaheim_nodes,
        anaheim_edges,
        title="Anaheim Network Connectivity",
        output_stem="anaheim_connectivity",
        geometry_col="geometry",
        label_nodes=False,
        figsize=(7.4, 5.6),
        node_size=8.0,
        edge_width=0.35,
        arrow_size=3.5,
    )
    outputs["comparison"] = plot_network_connectivity_comparison(
        [
            {
                "nodes_df": sioux_nodes,
                "edges_df": sioux_edges,
                "title": "SiouxFalls Network Connectivity",
                "label_nodes": True,
                "node_size": 20.0,
                "edge_width": 0.65,
                "arrow_size": 6.0,
                "label_fontsize": 5.2,
            },
            {
                "nodes_df": anaheim_nodes,
                "edges_df": anaheim_edges,
                "title": "Anaheim Network Connectivity",
                "geometry_col": "geometry",
                "label_nodes": False,
                "node_size": 6.0,
                "edge_width": 0.32,
                "arrow_size": 3.0,
            },
        ],
        output_stem="network_connectivity_comparison",
    )
    return outputs


def main() -> None:
    outputs = generate_default_connectivity_figures()
    for name, paths in outputs.items():
        print(name, paths)


if __name__ == "__main__":
    main()
