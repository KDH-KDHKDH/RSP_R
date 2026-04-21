# Paper Notes

This file is the canonical paper-reading cache for the repository.
Use it instead of reopening the PDFs for routine audit, benchmark writing, and thesis drafting.

## Purpose

- Cache the reading outcome of the seven maintained paper PDFs under `.paper/`.
- Cache the benchmark-writing cues extracted from `MyPaper/docs/SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf`.
- Merge those PDF notes with the seven supplementary Markdown explanations unpacked from `MyPaper/docs/Paper.zip`.
- Keep one repository-level reference so `guide.md`, `MyPaper/`, and later result reviews do not drift into repeated ad hoc PDF rereading.

## Source Inventory

Primary paper PDFs:

- `DDP`: `.paper/4-T-VT-DDP.pdf`
- `CTD`: `.paper/4_T-ITS-CTD.pdf`
- `GP3`: `.paper/5_T-ITS-GP3-ASTAR-spotlight.pdf`
- `FMA`: `.paper/3_T-ITS-FMA.pdf`
- `GP4`: `.paper/11-GP4-T-VT-preprint.pdf`
- `SEGAC`: `.paper/12T_ITS_SEGAC_final.pdf`
- `GE_DDRL`: `.paper/10-T-ITS_GE-DDRL.pdf`

Benchmark-organization reference PDF:

- `SEVAC`: `MyPaper/docs/SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf`

Supplementary extracted Markdown notes:

- Directory: `MyPaper/docs/paper_zip_extracted/`
- Source archive: `MyPaper/docs/Paper.zip`
- Extracted note files:
  - `DDP解析-F84CH6G9.md`
  - `FMA-架构-TWA3VBRS.md`
  - `GE-DDRL-解析-3N2S5MPV.md`
  - `GP3论文解析-CVTFTR7J.md`
  - `GP4-论文解析-R9DVHBZX.md`
  - `SEGAC-阅读笔记-8W3HIIJ4.md`
  - `深度论文解析报告：CTD-级联时序差分学习-TW23PH9Q.md`

Source quality note:

- The extracted `CTD` Markdown note currently only contains an error placeholder and is not usable as a reliable secondary source.
- For `CTD`, this cache therefore relies mainly on the original PDF plus repository-side implementation evidence.

Thesis-side extracted full text:

- `MyPaper/机器人可靠导航算法实现与测试_正文提取.md`
- Role:
  - thesis-side merged narrative over the seven maintained papers and the current repository implementation
  - useful as a high-level synthesis source after the original paper PDFs and project-side result contracts have already been checked
  - not a replacement for the original papers, but a strong secondary source for keeping the repository's paper-facing story internally consistent

## Thesis Writing Guidance From SEVAC

The `SEVAC` paper is useful here not because it is one of the seven maintained replication targets, but because its experiment chapter provides a clear benchmark-first writing pattern that fits the thesis better than an execution-log pattern.

Key takeaways:

- Put canonical transportation benchmarks in the core experiment chapter.
- Separate simple sanity examples from canonical network benchmarks.
- Compare against clearly named baseline families instead of mixing every method into one scalar rank.
- Report both effectiveness and efficiency:
  - main task metric
  - execution or inference latency
  - ablation
  - scalability
- Keep real-world or city-scale deployments as an extension layer after the canonical benchmark section.
- Report repeated-run statistics instead of a single lucky run when the method is stochastic.

Concrete cues extracted from `SEVAC`:

- Canonical benchmark networks include `SFN / Sioux Falls`, `Friedrichshain`, `Anaheim`, and `Winnipeg`.
- The paper first validates on a simple illustrative network, then runs canonical-network benchmarks, then runs ablation and scalability studies, and finally shows physical-robot deployment.
- The benchmark section compares against both `SOTA` baselines and `CTP` baselines, rather than pretending they are the same task.
- The paper explicitly reports:
  - final task performance
  - efficiency or runtime
  - ablation of submodules
  - scalability behavior

Thesis-use interpretation:

- The thesis should keep `SiouxFalls` and `Anaheim` as the two main benchmark surfaces in the正文 main results chapter.
- `Chengdu` should be written after those two main benchmark surfaces as a supplementary benchmark surface for the subset of algorithms whose public paths are sufficiently credible.
- `supplementary audit` in this repository plays a role analogous to ablation or capability discussion in benchmark papers: it is important, but it does not replace the main benchmark chapter.

## Thesis-Side Unified Synthesis

The extracted full text `MyPaper/机器人可靠导航算法实现与测试_正文提取.md` is useful because it already compresses the repository's intended thesis narrative into one internally consistent structure. It should be treated as a secondary synthesis source for later paper-writing alignment, benchmark explanation, and public-facing summary text.

Key synthesis points:

- The thesis should be framed as a unified organization, implementation analysis, and benchmark design study over seven representative reliable-navigation methods, rather than as one new algorithm paper.
- The seven methods should be grouped into five task families:
  - `Mean-Std (CTP)`
  - `Mean-Std`
  - `SOTA`
  - `SOTA (Bound)`
  - `Universal`
- The thesis should not force a single mixed winner table across those families.
- The benchmark story should remain:
  - `SiouxFalls` = stable baseline surface
  - `Anaheim` = scale-expansion main surface
  - `Chengdu` = supplementary evidence only

Thesis chapter logic extracted from the full text:

- Chapter 2 should explain method semantics first:
  - optimization target
  - input prior
  - output form
  - task-family placement
- Chapter 3 should explain why the seven methods can enter one shared implementation framework without pretending they are the same algorithm.
- Chapter 4 should explain benchmark design and result interpretation in this order:
  - benchmark goals and comparison principles
  - grouping and dataset roles
  - unified protocol and metric definitions
  - overview tables
  - task-family analysis
  - cross-dataset comparison
- Chapter 5 should conclude with:
  - overall findings
  - algorithm-level judgments
  - explicit scope limits
  - future work

Implementation-side synthesis extracted from the full text:

- The repository should be read as a five-layer system:
  - data and scenario layer
  - algorithm implementation layer
  - unified run and config layer
  - evaluation and comparison layer
  - output and thesis-support layer
- Uniformity belongs mainly to:
  - shared data semantics
  - run entry contracts
  - result contracts
  - benchmark organization
- Method differences must remain explicit in:
  - uncertainty modeling
  - decision form
  - output type
  - primary metric semantics

Benchmark interpretation rules reinforced by the extracted full text:

- `SiouxFalls` should prove that the seven methods can coexist under one stable formal comparison surface.
- `Anaheim` should reveal how scale expansion changes time structure, stability, and method behavior.
- Cross-dataset discussion should focus on structural changes in cost and stability, not on naive absolute-score carryover.
- Public-facing result views should emphasize:
  - the primary metric
  - the task family
  - timing structure
  rather than surfacing every project-native diagnostic field at once.

Per-method thesis-side phrasing strengthened by the extracted full text:

- `GP3_R`: planning-style `Mean-Std` method; strongest when statistical prior is good and one high-quality static path is needed.
- `CTD_R`: learning-style `Mean-Std` method; should be read together with training cost and stability, especially on larger graphs.
- `DDP_R`: dynamic `CTP` method; must keep edge-revealed topology uncertainty explicit in interpretation.
- `FMA_R`: bound-oriented `SOTA` row; lower-bound semantics must not be flattened into empirical success-rate semantics.
- `GP4_R`: proactive `SOTA` dynamic-policy method; online adaptation and decision-time cost are part of the story.
- `SEGAC_R`: learning-style `SOTA` policy method; training budget and generalization evidence remain part of the interpretation boundary.
- `GE_DDRL_R`: `Universal` distribution-model row; should be interpreted as a multi-objective readout framework rather than a single-metric SOTA replacement.

## Shared Interpretation Rules

- `SiouxFalls` is the current default shared benchmark family and the most stable cross-project evidence surface.
- `Anaheim` is the medium-scale thesis main benchmark, not an appendix-only validation layer.
- `Chengdu` is a supplementary benchmark surface for selected algorithms; it is not the thesis-side coequal third main benchmark.
- `single_slot` Chengdu is a sanity surface only. It is valid for dataflow checks, runtime smoke checks, and basic algorithm-effect confirmation.
- Chengdu tuning and scientific comparison should prefer a shared small multi-OD surface such as `weekday_peak + shared_eval_tuned5`.
- For methods without destination generalization, the main public Chengdu comparison should evaluate on the same OD list used for tuning.
- For methods that claim destination generalization, any disjoint unseen-destination result should remain supplementary audit unless the reproduction evidence is already stable and explicit.
- `FMA_R` primary metric is a lower bound, not an empirical success rate. It must not be ranked as if it were the same metric as `SEGAC_R`, `GP4_R`, or `GE_DDRL_R`.
- `DDP_R`, `GP3_R`, and `CTD_R` are mean-std-style or related planning rows. Their primary metrics are not directly comparable to SOTA success-rate rows.

## DDP

- Paper: `.paper/4-T-VT-DDP.pdf`
- Supplementary note: `MyPaper/docs/paper_zip_extracted/DDP解析-F84CH6G9.md`
- Task family: `Mean-Std CTP`
- Output type: dynamic policy / decision list
- Primary paper metrics:
  - mean-std objective
  - `competitive ratio`
- Method keywords:
  - decision-list policy
  - dual dynamic programming
  - generalized policy iteration
- Paper benchmark cues:
  - realistic networks include `Friedrichshain`, `Anaheim`, `Barcelona`
  - also includes a large `Chengdu` use case
- Thesis and reproduction interpretation:
  - Keep `DDP_R` as the admitted `CTP` row, not a plain `Mean-Std RSP` row.
  - In `SiouxFalls` and `Anaheim`, keep it visible in overview and observation-style comparison rather than forcing it into strict mean-std ranking.
  - In `Chengdu`, use it only as supplementary evidence over shared public adapters; do not present it as if it were the same task as SOTA policy learners.

## CTD

- Paper: `.paper/4_T-ITS-CTD.pdf`
- Supplementary note status: extracted Markdown note is unusable; rely on PDF + repository implementation
- Task family: `Mean-Std`
- Output type: policy network
- Primary paper metrics:
  - empirical mean-std objective
  - convergence behavior
  - training and decision time
- Method keywords:
  - cascaded temporal difference
  - simultaneous mean and variance estimation
  - generalized policy iteration
- Paper benchmark cues:
  - canonical transportation networks include `Sioux Falls`, `Anaheim`, `Barcelona`
  - Chengdu appears as a larger-scale public-city surface in the paper-side discussion and repository-side continuation
- Thesis and reproduction interpretation:
  - Keep `CTD_R` on the strict `Mean-Std` thesis view with `empirical_mean_std_objective` as the main paper-facing metric.
  - `empirical_sota_at_T` should remain supplementary, not the headline metric.
  - Public Chengdu results still carry sparse-demand plus LET-surrogate boundaries and therefore belong in supplementary benchmark discussion only.

## GP3

- Paper: `.paper/5_T-ITS-GP3-ASTAR-spotlight.pdf`
- Supplementary note: `MyPaper/docs/paper_zip_extracted/GP3论文解析-CVTFTR7J.md`
- Task family: `Mean-Std`
- Output type: a priori path
- Primary paper metrics:
  - `relative gap`
  - planning quality
  - solve time
- Method keywords:
  - Gaussian process path planning
  - mean-std minimization
  - polynomial-time approximate planning over Gaussian assumptions
- Paper benchmark cues:
  - `Sioux Falls`
  - `Anaheim`
  - `Chicago Sketch`
  - `Barcelona`
  - `Chengdu`
- Thesis and reproduction interpretation:
  - Keep `GP3_R` as a planning-style `Mean-Std` row, separate from policy-learning rows.
  - Public Chengdu remains an approximate path because the repository still relies on the public structure-alignment reference rather than the original private covariance setup.
  - `relative gap` is the right project-specific paper-facing diagnostic; do not replace it with generic SOTA numbers.

## SEGAC

- Paper: `.paper/12T_ITS_SEGAC_final.pdf`
- Supplementary note: `MyPaper/docs/paper_zip_extracted/SEGAC-阅读笔记-8W3HIIJ4.md`
- Task family: `SOTA`
- Output type: policy network
- Primary paper metrics:
  - averaged SOTA probability
  - sample efficiency
  - training and decision time
- Method keywords:
  - sample-efficient generalized actor critic
  - off-policy correction
  - all-to-all destination handling in the paper claim
- Paper benchmark cues:
  - canonical benchmark networks include `Sioux Falls`, `Anaheim`, `Winnipeg`
  - real-world deployment is reported on `Chengdu` and `Beijing`
  - the supplementary note explicitly highlights unseen-destination generalization discussion
- Thesis and reproduction interpretation:
  - Keep `SEGAC_R` on the main `SOTA` thesis view.
  - Paper claims destination-general behavior, but current repository-side public reproduction still needs supplementary audit rather than headline generalization claims.
  - `Chengdu` can be used as supplementary benchmark evidence only when the public path and run contract are stable; it should not replace `SiouxFalls` or `Anaheim` as main benchmark evidence.

## FMA

- Paper: `.paper/3_T-ITS-FMA.pdf`
- Supplementary note: `MyPaper/docs/paper_zip_extracted/FMA-架构-TWA3VBRS.md`
- Task family: `SOTA lower-bound approximation`
- Output type: lower-bound estimate
- Primary paper metric:
  - lower bound on on-time arrival probability
- Method keywords:
  - fourth moment approach
  - extended Bellman equation
  - generalized policy iteration over bound estimates
- Paper benchmark cues:
  - canonical benchmark networks include `Sioux Falls`, `Anaheim`, `Winnipeg`
  - larger public-city discussion includes `Chengdu`
- Thesis and reproduction interpretation:
  - Keep `FMA_R` visible as a bound-oriented supplementary row, not a direct empirical-success-rate winner row.
  - Public Chengdu currently relies on a LET surrogate baseline and should be explained as such.
  - In the thesis main benchmark chapter, FMA belongs in overview tables and boundary discussion rather than strict shared-SOTA ranking.

## GP4

- Paper: `.paper/11-GP4-T-VT-preprint.pdf`
- Supplementary note: `MyPaper/docs/paper_zip_extracted/GP4-论文解析-R9DVHBZX.md`
- Task family: `SOTA`
- Output type: dynamic policy
- Primary paper metrics:
  - on-time arrival probability
  - planning or decision time
- Method keywords:
  - Gaussian process proactive path planning
  - proactive decision making
  - posterior distribution update after observations
- Paper benchmark cues:
  - canonical benchmark networks include `Sioux Falls`, `Anaheim`, `Barcelona`
  - paper also reports a real-data use case in `Chengdu`
- Thesis and reproduction interpretation:
  - Keep `GP4_R` on the main `SOTA` thesis view and discuss it together with `SEGAC_R` in the main benchmark chapter.
  - Its project-specific paper-facing diagnostic should emphasize proactive or policy-specific gain, not mean-std semantics.
  - Public Chengdu belongs to supplementary benchmark discussion; current public traces still need careful interpretation because they can remain close to shortest-path behavior.

## GE_DDRL

- Paper: `.paper/10-T-ITS_GE-DDRL.pdf`
- Supplementary note: `MyPaper/docs/paper_zip_extracted/GE-DDRL-解析-3N2S5MPV.md`
- Task family: `Universal reliable routing`
- Output type: distribution model / policy
- Primary paper metrics:
  - distribution-based reliable routing objectives
  - offline training cost
  - online decision time
- Method keywords:
  - graph embedding
  - deep distributional reinforcement learning
  - all-to-all generalization
  - universal RSP handling across multiple objective types
- Paper benchmark cues:
  - `Sioux Falls`
  - `Anaheim`
  - `Barcelona`
  - `Chengdu`
- Thesis and reproduction interpretation:
  - Keep `GE_DDRL_R` as the `Universal` representative in the thesis and let it appear in `SOTA` or `Mean-Std` views only as supplementary context.
  - The all-to-all / unseen-destination capability is central to its paper identity and must not be flattened into just one `SOTA@T` number.
  - Public Chengdu should be read as supplementary universal-routing evidence, not as a replacement for the two main benchmark surfaces.

## Chengdu Usage Summary

- Chengdu in this repository is a supplementary benchmark family, not the thesis-side third main benchmark.
- Main Chengdu tuning surface:
  - `data/datasets/chengdu/weekday_peak/edges.csv`
  - `data/datasets/chengdu/weekday_peak/demand.csv`
  - `data/datasets/chengdu/weekday_peak/odlists.yaml`
  - `train_ods_ref = shared_eval_tuned5`
  - `eval_ods_ref = shared_eval_tuned5`
- Supplementary future audit for generalization-capable methods:
  - use disjoint train/eval only when the public reproduction already supports that contract honestly
- Sanity-only surface:
  - `od_mode = single`
  - `train_ods_ref = shared_smoke`
  - `eval_ods_ref = shared_smoke`

## Thesis-Side Usage Summary

- Main benchmark chapter:
  - `SiouxFalls`
  - `Anaheim`
- Main benchmark writing structure:
  - system correctness and result-contract validity
  - benchmark overview table
  - task-family-specific tables
  - efficiency fields
  - supplementary audit
- Supplementary benchmark chapter:
  - `Chengdu single_slot` as historical checkpoint
  - `Chengdu tuned5` as supplementary benchmark for algorithms with credible public paths
  - `Chengdu multi_od_100` only when enough project-side evidence exists
