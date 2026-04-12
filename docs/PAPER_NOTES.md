# Paper Notes

This file caches the paper-reading outcome for the seven maintained replication projects so Chengdu audits do not need to reopen the PDFs every time.

## Shared interpretation rules

- `single_slot` Chengdu is a sanity surface only. It is valid for dataflow checks, runtime smoke checks, and basic algorithm-effect confirmation.
- Chengdu tuning and scientific comparison should prefer a shared small multi-OD surface such as `weekday_peak + shared_eval_tuned5`.
- For methods without destination generalization, the main public comparison should evaluate on the same OD list used for tuning.
- For methods that claim destination generalization, the main public comparison may still stay on the shared training/eval list, with unseen-destination checks kept as supplementary audit output.
- `FMA_R` primary metric is a lower bound, not an empirical success rate. It must not be ranked as if it were the same metric as `SEGAC_R`, `GP4_R`, or `GE_DDRL_R`.
- `DDP_R`, `GP3_R`, and `CTD_R` are mean-std style methods. Their primary metrics are not directly comparable to SOTA success-rate rows.

## DDP

- Paper: `.paper/4-T-VT-DDP.pdf`
- Task family: `Mean-Std CTP`
- Output type: dynamic policy / decision list
- Primary paper metric: `competitive ratio`
- Supports unseen destination: no
- Chengdu interpretation:
  - The maintained public path is a controlled Chengdu approximation over canonical weekday-peak edges.
  - Single-OD Chengdu is only a sanity check for solver and dataflow.
  - Small multi-OD Chengdu is the right place to compare parameter choices because DDP does not learn a reusable destination-general policy.

## CTD

- Paper: `.paper/4_T-ITS-CTD.pdf`
- Task family: `Mean-Std`
- Output type: policy network
- Primary paper metrics:
  - empirical mean-std objective
  - convergence episodes
  - training and decision time
- Supports unseen destination: no
- Chengdu interpretation:
  - The public Chengdu path uses sparse public demand with a LET surrogate reference.
  - The paper uses much heavier training than the public single-OD surface, so single-OD values are under-trained sanity numbers.
  - For Chengdu tuning, use the same small OD list for train/eval and treat the result as a tuning surface, not a paper-equivalent final table.

## GP3

- Paper: `.paper/5_T-ITS-GP3-ASTAR-spotlight.pdf`
- Task family: `Mean-Std`
- Output type: a priori path
- Primary paper metrics:
  - relative gap
  - optimality index / planning quality
  - solve time
- Supports unseen destination: no
- Chengdu interpretation:
  - The public Chengdu path is approximate because it still depends on the public GP3 incidence reference rather than a maintained private covariance source.
  - Single-OD Chengdu only proves the path planner still works on the public Chengdu adapter.
  - Small multi-OD Chengdu is better for tuning gap and iteration budgets, but the result still remains an approximate public path.

## FMA

- Paper: `.paper/3_T-ITS-FMA.pdf`
- Task family: `SOTA lower-bound approximation`
- Output type: lower-bound estimate
- Primary paper metric: lower bound on on-time arrival probability
- Supports unseen destination: no
- Chengdu interpretation:
  - Public Chengdu currently uses a LET surrogate baseline.
  - The maintained public number should be read as a conservative bound, not as empirical success rate.
  - Small multi-OD Chengdu should keep the same bound semantics and remain a supplementary SOTA-bound row rather than a direct winner row against empirical success-rate methods.

## GP4

- Paper: `.paper/11-GP4-T-VT-preprint.pdf`
- Task family: `SOTA`
- Output type: dynamic policy
- Primary paper metrics:
  - on-time arrival probability
  - planning / decision time
- Supports unseen destination: no
- Chengdu interpretation:
  - The method is a success-rate policy and is scientifically closer to `SEGAC_R` than to mean-std methods.
  - Single-OD Chengdu can confirm that dynamic policy selection still beats trivial routing on at least one public OD, but it is too weak for tuning.
  - Small multi-OD Chengdu is the right maintained tuning surface because GP4 does not claim unseen-destination generalization.

## SEGAC

- Paper: `.paper/12T_ITS_SEGAC_final.pdf`
- Task family: `SOTA`
- Output type: policy network
- Primary paper metrics:
  - averaged SOTA probability
  - sample efficiency
  - training and decision time
- Supports unseen destination: paper yes, current public reproduction not yet validated
- Chengdu interpretation:
  - The paper claims destination-general behavior, but the current public reproduction does not yet prove unseen-destination transfer on Chengdu.
  - Single-OD Chengdu is only a smoke surface and can easily produce misleading coarse scores when evaluation episode counts are tiny.
  - The maintained Chengdu tuning surface should use a shared small multi-OD list for both train and eval, with any disjoint-OOD check reported separately as an audit.

## GE-DDRL

- Paper: `.paper/10-T-ITS_GE-DDRL.pdf`
- Task family: `Universal reliable routing`
- Output type: distribution model / policy
- Primary paper metrics:
  - optimality-oriented reliability metrics
  - offline training cost
  - online decision time
- Supports unseen destination: yes
- Chengdu interpretation:
  - The paper positions GE-DDRL as a universal learner, so very small single-OD budgets are not representative.
  - Single-OD Chengdu is only enough to verify the universal pipeline still runs end to end.
  - Small multi-OD Chengdu should be the primary public tuning surface, and a disjoint train/eval split can be added later as supplementary generalization audit.

## Chengdu usage summary

- Main Chengdu tuning surface:
  - `data/datasets/chengdu/weekday_peak/edges.csv`
  - `data/datasets/chengdu/weekday_peak/demand.csv`
  - `data/datasets/chengdu/weekday_peak/odlists.yaml`
  - `train_ods_ref = shared_eval_tuned5`
  - `eval_ods_ref = shared_eval_tuned5`
- Supplementary future audit for generalization-capable methods:
  - `train_ods_ref = shared_train_100_disjoint`
  - `eval_ods_ref = shared_eval_tuned5`
- Sanity-only surface:
  - `od_mode = single`
  - `train_ods_ref = shared_smoke`
  - `eval_ods_ref = shared_smoke`
