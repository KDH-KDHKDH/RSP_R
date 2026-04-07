PAPER_INVENTORY = {
    "title": "Navigation with Time Limits in Transportation Networks: A Fourth Moment Approach",
    "baseline_repo": "FMA",
    "replication_repo": "FMA_R",
    "current_rating": "Partial Reproduction",
    "legacy_files": [
        "legacy/main.py",
        "legacy/calculator.py",
        "legacy/estimator.py",
        "legacy/GPI.py",
    ],
    "migrated_modules": [
        "src/fma_r/eval/io.py",
        "src/fma_r/eval/network.py",
        "src/fma_r/eval/metrics.py",
        "src/fma_r/algo/policy.py",
        "src/fma_r/algo/fma.py",
    ],
    "baseline_modules": [
        "fma.py",
        "prakash.py",
        "cao.py",
        "evaluation.py",
    ],
}
