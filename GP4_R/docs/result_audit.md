# GP4_R Result Audit

Current rating: `Upstream Alignment In Progress`.

Current batch includes a minimal phase1 single-run GP4-style decision loop on the simple network.
It does not claim full equation-level parity with upstream `GP4.py`.
Current batch now adds an upstream-style PLM backbone interface and a Sioux public smoke run.
Current batch uses an explicit variance source contract:

- `simple`: fixed toy variance (`variance_source = simple_fixed`)
- `sioux`: default `variance_source = canonical_edge_var`, reading tracked `cost_var` from `data/datasets/siouxfalls/edges.csv`
- `sioux` optional surrogate: `variance_source = segac_csv_var`, reading `Var` from `GP4_R/data/sioux_network.csv`
- fallback is available as `variance_source = tntp_surrogate` (`var = 0.1 * mean`)

Known gaps:

- GP posterior update pipeline over reduced graph is not yet implemented.
- Eq. (6)-style value computation is approximated with a simplified proactive expectation.
- Full upstream PLM optimization loop is not yet implemented (currently surrogate interface).
- Current PLM backbone is explicitly a surrogate interface (`plm_surrogate_backbone`), not full upstream PLM optimization.
- ILP/OS-MIP/DOT/Pruning wrappers are not implemented yet.
- Public network benchmark outputs are available only as smoke-level, not audited benchmark suite.

Current guarantees:

- folder and entrypoint contracts are in place
- upstream mapping baseline is explicit
- single-run now emits non-placeholder probability and decision fields on simple network
- public `single / batch / matrix` smoke paths are runnable
- default Sioux smoke path now runs from tracked root canonical data without requiring ignored local data assets
- repository-level comparison mapping is in place for the current `gp4 track`
- tests protect scaffold, config boundaries, phase1 single-run contract, and Sioux smoke path
