# Official Artifacts

`DDP_R/artifacts/official/` stores only currently accepted formal run outputs.

- Always require every formal result to include at least `schema_version` and `algorithm`.
- Shared benchmark outputs now live under `benchmarks/<benchmark_name>/<run_name>/`.
- `benchmarks/siouxfalls_shared_v1/sioux_shared_smoke/`: maintained single shared-Sioux smoke output
- `benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_batch/`: maintained shared batch benchmark output with `result.json`, `result.csv`, `benchmark_report.json`, and `logs/`
- `benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_matrix/`: maintained shared matrix output root
- On the maintained shared batch path, the formal public primary metric is `empirical_mean_std_objective`; pooled all-rollout diagnostics remain audit-only inside `native_metrics`
- `chengdu_smoke.json`: retained transitional single-OD smoke result
- `chengdu_batch.json` / `chengdu_batch.csv`: retained transitional single-scenario batch outputs
- `chengdu_matrix/`: retained transitional matrix outputs for four scenarios and three `zeta` values
- `logs/`: runtime logs that correspond to the formal outputs
