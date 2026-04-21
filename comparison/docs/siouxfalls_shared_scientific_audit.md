# SiouxFalls Shared Scientific Audit

Use this note as the compact evidence matrix for the maintained `siouxfalls_shared_v1` surface.

## Evidence Matrix

| Project | Paper Truth | Original Repo Truth | Reproduction Truth | Scientific Placement | This Round |
| --- | --- | --- | --- | --- | --- |
| `CTD_R` | Mean-Std RSP with policy learning and post-train rollout evaluation | `CTD/` stays a TD-learning style reliable shortest path sample | Shared batch row uses `empirical_mean_std_objective` plus split primary and supplementary success contracts | `strict_mean_std_rsp` | Keep placement; keep `episodes_ran` as a public training-budget diagnostic |
| `GP3_R` | Gaussian Process mean-std reliable shortest path with `a_priori_path` output | `GP3/func_GP3.m` computes a relative gap from upper and lower bounds | Shared batch row uses `empirical_mean_std_objective` and a planning-gap companion metric | `strict_mean_std_rsp` | Rename public gap fields to `relative_gap / max_relative_gap` |
| `SEGAC_R` | SOTA sample-efficient generalized actor-critic with paper-level destination generalization claim | `SEGAC/` is actor-critic style policy optimization | Shared batch row uses `empirical_sota_at_T` and policy-network output, but the maintained batch path is now an outer aggregate over upstream-style single-OD runs while still keeping paper-versus-reproduction unseen-destination semantics explicit | `shared_on_time_view` | Keep placement; keep policy-learning timing and contract labels explicit |
| `GP4_R` | Gaussian-process proactive SOTA dynamic policy | `GP4/` outputs a dynamic routing policy and evaluates on-time probability | Shared batch row uses `empirical_sota_at_T` and `backbone_sample_count` | `shared_on_time_view` | Keep placement and public backbone budget field |
| `GE_DDRL_R` | Universal distribution-model RSP with destination generalization | `GE_DDRL/` trains a policy from graph embedding plus distributional RL | Shared batch row uses `empirical_sota_at_T`, keeps `task_family = Universal`, and exposes unseen-destination capability | `shared_on_time_view` plus capability portrait emphasis | Keep the shared on-time view placement but highlight Universal semantics separately |
| `FMA_R` | Fourth-moment lower-bound method for SOTA | `FMA/` evaluates lower bound and empirical on-time probability for a path or policy | Shared batch row keeps `sota_lower_bound` as the primary metric | `observation_only` | Keep out of strict SOTA leaderboard |
| `DDP_R` | Mean-Std CTP with decision-list dynamic policy | `DDP/` defines mean-std CTP and decision-list policy under traversability uncertainty | Shared batch row keeps `task_family = CTP` and `competitive_ratio` | `observation_only` | Keep out of strict Mean-Std RSP leaderboard |

## Layering Rule

- `strict_mean_std_rsp`: only `CTD_R` and `GP3_R`
- `shared_on_time_view`: `SEGAC_R`, `GP4_R`, and `GE_DDRL_R`
- `observation_only`: `FMA_R` and `DDP_R`
- `capability_portrait_group = siouxfalls_shared_v1_all_projects`: all seven projects
