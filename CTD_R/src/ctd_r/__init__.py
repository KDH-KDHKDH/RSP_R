"""CTD_R package metadata and template entrypoints."""

from .algo import SUPPORTED_ALGORITHMS, run_algorithm_suite, write_json_summary
from .app.config import load_batch_run_config, load_matrix_run_config, load_single_run_config
from .app.experiment import run_batch, run_matrix
from .app.runner import run_single
from .app.runlog import CheckpointConfig, EarlyStopConfig, OutputConfig, ResumeConfig
from .eval import (
    DirectedGraph,
    Edge,
    PathMetrics,
    ToyNetwork,
    build_graph,
    default_toy_network,
    enumerate_path_metrics,
    generate_sigma_values,
    greedy_policy_path,
    load_tntp_network,
    load_tntp_trips,
    shortest_path_by_edge_cost,
)
from .paper_inventory import EXPERIMENT_TARGETS, REPRODUCTION_PHASES, SOURCE_REPOSITORY

__all__ = [
    "CheckpointConfig",
    "DirectedGraph",
    "Edge",
    "EarlyStopConfig",
    "EXPERIMENT_TARGETS",
    "OutputConfig",
    "PathMetrics",
    "REPRODUCTION_PHASES",
    "ResumeConfig",
    "SOURCE_REPOSITORY",
    "SUPPORTED_ALGORITHMS",
    "ToyNetwork",
    "__version__",
    "build_graph",
    "default_toy_network",
    "enumerate_path_metrics",
    "generate_sigma_values",
    "greedy_policy_path",
    "load_batch_run_config",
    "load_matrix_run_config",
    "load_single_run_config",
    "load_tntp_network",
    "load_tntp_trips",
    "run_algorithm_suite",
    "run_batch",
    "run_matrix",
    "run_single",
    "shortest_path_by_edge_cost",
    "write_json_summary",
]

__version__ = "0.2.0"
