# Results & Artifacts Guide

This guide maps all machine-readable aggregate outputs, statistical audits, and figure source tables in this repository.

---

## 1. Primary Six-Model Benchmark (`NLBS`, `N = 6,184`, `5,868` clusters, `151` cancers, `6,033` noncancer)

| Stratum | Model | AUROC (95% CI) | AUPRC | @98% Sens (TP/151) | @98% Spec (TN/6,033) | @98% Dismissal | Missed Cancers |
|---|---|---:|---:|---:|---:|---:|---:|
| **A (RSNA)** | `ce_b5` | `0.7089` | `0.0548` | `90.07%` (`136/151`) | `31.00%` (`1,870/6,033`) | `30.48%` | `15` |
| **A (RSNA)** | `trust_b5` | `0.7040` | `0.0539` | `84.77%` (`128/151`) | `40.18%` (`2,424/6,033`) | `39.57%` | `23` |
| **A (RSNA)** | `dinov2_rsna` | `0.6299` | `0.0425` | `98.01%` (`148/151`) | `9.86%` (`595/6,033`) | `9.67%` | `3` |
| **A (RSNA)** | `resnet50_rsna` | `0.6452` | `0.1039` | `97.35%` (`147/151`) | `5.42%` (`327/6,033`) | `5.35%` | `4` |
| **B (Pretrained)** | `gmic_pretrained` | `0.8541` | `0.3437` | `97.35%` (`147/151`) | `24.81%` (`1,497/6,033`) | `24.27%` | `4` |
| **B (Pretrained)** | `nyu_fourview_pretrained` | `0.7925` | `0.1490` | `100.00%` (`151/151`) | `1.99%` (`120/6,033`) | `1.94%` | `0` |

- **Core Takeaway:** At source-selected `98%` thresholds, only two primary models achieved `>=98%` observed sensitivity (`nyu_fourview_pretrained` `100.00%`, `dinov2_rsna` `98.01%`), and neither exceeded `9.86%` specificity — leaving `>90%` of noncancer examinations retained for radiologist review.
- **RSNA 2-Fold Source OOF Headroom (`N = 2,382`, `97` cancers):** OOF `@98%` dismissal spanned only `6.76%–13.39%`, and 3 of 6 primary models dropped below `98%` sensitivity under half-fold (`C=48–49`) source calibration (`dinov2_rsna` `96.91%`, `resnet50_rsna` `97.94%`, `nyu_fourview_pretrained` `96.91%`).
- **Score Shifts & Missed-Cancer Overlap (`151` NLBS cancers):** `121` cancers were retained by all six primary models and `30` were missed by at least one (`ce_b5`/`trust_b5` Jaccard overlap `0.652` at `98%` and `0.903` at `95%`; `dinov2_rsna` missed `3` disjoint cancers, Jaccard `0.000`). Steep downward cancer-positive model-score shifts occurred in `ce_b5` (`-0.2365`, `KS D=0.5538`) and `trust_b5` (`-0.1991`, `KS D=0.5649`), whereas the remaining four models showed smaller cancer-positive shifts (`-0.0255` to `+0.1440`).
- **Manuscript Deliverable Alignment (RSNA Original Research):** `4` main tables (`Tables 1–4`), `6` main figures (`Figures 1–6` in `figures/`), `11` supplementary tables (`Tables S1–S11`), `6` supplementary figures (`Figures S1–S6`), and `35` references (`references/references.bib`).

---

## 2. Experiments 1–3 & Extended Statistical Audits

- **Experiment 1 (`reports/experiments/exp1/` & `tables/training_regime_comparison.csv`):**
  - Partial RSNA fine-tuning of GMIC raised AUROC slightly (`0.8541 -> 0.8624`, AUPRC `0.3345`) and increased dismissal (`24.27% -> 33.15%`) while sensitivity dropped to `96.03%` (`6` missed).
  - Head-only RSNA fine-tuning of NYU Four-View shifted dismissal (`1.94% -> 14.68%`) while sensitivity dropped from `100.00%` to `96.69%` (`5` missed; AUROC `0.7925 -> 0.7846`).
- **Experiment 2 (`reports/experiments/exp2/exp2_summary.md` & `tables/original_pretrained_experiment2.csv`):**
  - Threshold-independent NLBS (`N = 6,184`): `gmic_pretrained` `0.8541` AUROC (`0.3437` AUPRC), `glam_pretrained` `0.8006` (`0.1163`), `nyu_fourview_pretrained` `0.7925` (`0.1490`), `end2end_cbis_ddsm` `0.5292` (`0.0446`).
- **Experiment 3 (`reports/experiments/exp3/exp3_summary.md`, `imdb_mias/`, `tables/cross_dataset_metrics.csv`):**
  - **CMMD** (`4-view N=826` AUROC `0.4741–0.7137`, sens `45.36%–99.35%`; `Full N=1,775` AUROC `0.5776–0.7671`, sens `41.53%–98.93%`).
  - **LUMINA** (`N=468`, 5 view-agnostic models): AUROC `0.5730–0.7426`, sens `89.91%–95.87%`.
  - **IMDB** (`N=1,665` 4-view; Analysis A `N=284`: AUROC `0.5035–0.5515`, sens `91.27%–99.60%`; Analysis B `N=1,663`: AUROC `0.5102–0.5444`; strict `r2` `N=223`: AUROC `0.5040–0.5632`; `r1` `N=61` `n_neg=1` with `gmic_rsna_finetuned` AUROC `0.2000`).
  - **MIAS** (`N=161` digitized film MLO pairs): AUROC `0.4486–0.5567`, sens `7.69%–94.23%`.
- **Statistical Audits (`reports/statistics/`):**
  - `primary_audit/`: `log10` cluster Z-tests + exact 149-cluster sign-flip tests + Holm-Bonferroni (`0` float64 `0.0` underflows), 50,000-permutation floor `<=0.00002`, 149-cluster miss bounds, and FOR Clopper-Pearson bounds.
  - `extended_audit/`: Paired two-stage nested bootstrap (`2,000/2,000` replicates; `13/15` sensitivity CIs and `10/15` dismissal CIs span zero), global 30-test Holm robustness (`0` decision flips), Exp 1 paired cluster-bootstrap CIs, IMDB/MIAS CIs with `n_neg <= 1` CI suppression, and post-hoc exploratory NLBS normal (`N=4,557`) vs false-positive recall (`N=1,476`) dismissal comparisons (`nlbs_normal_vs_fp_recall.md`).
