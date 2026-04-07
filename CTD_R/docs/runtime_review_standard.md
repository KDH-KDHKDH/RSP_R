# CTD_R Runtime Review Standard

- Always write logs to both terminal and file for graph-backed runs.
- Always keep log naming deterministic with `{csv}_{mode}_{ts}.log`.
- Always require explicit `resume.checkpoint_dir` when resume is enabled.
- Always default `early_stop.enabled` to `false`.
- Never hide runtime failures behind silent fallback behavior.
