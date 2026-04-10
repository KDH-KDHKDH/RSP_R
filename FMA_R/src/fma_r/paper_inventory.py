PAPER_INVENTORY = {
    "title": "Navigation with Time Limits in Transportation Networks: A Fourth Moment Approach",
    "baseline_repo": "FMA",
    "replication_repo": "FMA_R",
    "current_rating": "Partial Reproduction",
    "migrated_modules": [
        "src/fma_r/eval/io.py",
        "src/fma_r/eval/network.py",
        "src/fma_r/eval/metrics.py",
        "src/fma_r/algo/policy.py",
        "src/fma_r/algo/fma.py",
    ],
    "maintained_runs": [
        "configs/runs/sioux_shared_smoke.yaml",
        "configs/runs/sioux_shared_benchmark_batch.yaml",
        "configs/runs/sioux_shared_benchmark_matrix.yaml",
    ],
    "baseline_modules": [
        "fma.py",
        "prakash.py",
        "cao.py",
        "evaluation.py",
    ],
}
