from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SourceRepository:
    paper_title: str
    doi: str
    url: str
    head_commit: str
    local_directory: str
    baseline_files: tuple[str, ...]


@dataclass(frozen=True)
class ExperimentTarget:
    name: str
    purpose: str
    success_signal: str


@dataclass(frozen=True)
class ReproductionPhase:
    name: str
    objective: str
    primary_outputs: tuple[str, ...]


SOURCE_REPOSITORY = SourceRepository(
    paper_title="CTD: Cascaded Temporal Difference Learning for the Mean-Standard-Deviation Shortest Path Problem",
    doi="10.1109/TITS.2021.3096829",
    url="https://github.com/houxuejie/CTD",
    head_commit="8f1e8df20afc34be9bd80284c366d87fc65f0b9c",
    local_directory="CTD",
    baseline_files=(
        "README.md",
        "most_simple_network_CTD.m",
        "func_epsilon_greedy_action.m",
        "func_next_state.m",
        "func_reward_four_distribution.m",
    ),
)


EXPERIMENT_TARGETS = (
    ExperimentTarget(
        name="toy_correctness",
        purpose="Verify that mean and variance estimates converge on the smallest illustrative network.",
        success_signal="Mean and variance curves match the paper's qualitative trend on the toy network.",
    ),
    ExperimentTarget(
        name="parameter_sensitivity_and_adaptation",
        purpose="Check learning-rate sensitivity and adaptation to changing objectives or travel-time statistics.",
        success_signal="Changed objectives converge much faster than fresh learning and preserve the paper's trend.",
    ),
    ExperimentTarget(
        name="sioux_falls_convergence",
        purpose="Reproduce convergence, running regret, and zeta-dependent routing on Sioux Falls.",
        success_signal="CTD(lambda) converges faster than CTD and the convergence scale is on the same order as the paper.",
    ),
    ExperimentTarget(
        name="real_network_relative_accuracy",
        purpose="Measure relative accuracy on Anaheim, Chicago Sketch, and Barcelona across random OD pairs.",
        success_signal="Average relative accuracy falls below the paper's 5 percent threshold for the reported settings.",
    ),
    ExperimentTarget(
        name="chengdu_large_scale",
        purpose="Benchmark training time, decision time, and convergence episodes on the Chengdu network if the data is available.",
        success_signal="The implementation supports 10 OD pairs, 30 repeats, and the paper's four time-of-day groups.",
    ),
)


REPRODUCTION_PHASES = (
    ReproductionPhase(
        name="phase_0_audit",
        objective="Freeze metadata, repo audit conclusions, and scaffold layout.",
        primary_outputs=("README.md", "project_status.md", "review_standard.md"),
    ),
    ReproductionPhase(
        name="phase_1_toy_python_port",
        objective="Port the toy MATLAB example into a deterministic Python experiment harness.",
        primary_outputs=("toy environment", "toy trainer", "toy metrics"),
    ),
    ReproductionPhase(
        name="phase_2_general_algorithms",
        objective="Implement CMC, CTD, and CTD(lambda) over a reusable directed-graph environment.",
        primary_outputs=("graph environment", "algorithm modules", "batch evaluator"),
    ),
    ReproductionPhase(
        name="phase_3_public_networks",
        objective="Run Sioux Falls and the three public real networks with paper-aligned metrics.",
        primary_outputs=("network loaders", "relative accuracy reports", "regret curves"),
    ),
    ReproductionPhase(
        name="phase_4_chengdu",
        objective="Handle the Chengdu real-data case separately once the data source is verified.",
        primary_outputs=("data availability decision", "chengdu configs", "timing report"),
    ),
)
