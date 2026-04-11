# GP3_R Official Artifacts

Reserve this directory for accepted formal results.

- Always write only public sample outputs or results that have already passed acceptance.
- Never write pseudo-results here when Chengdu still lacks complete `mu/cov` statistics.
- Shared `SiouxFalls` benchmark outputs should now live under `benchmarks/siouxfalls_shared_v1/<run_name>/`.
- On the maintained shared path, the formal public primary metric is `empirical_mean_std_objective`.
- `max_relative_gap` remains public on the shared row, while pooled rollout diagnostics stay in `native_metrics` for audit only.
