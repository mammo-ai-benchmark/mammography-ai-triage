# Methodology Summary

## 1. Evaluation Question & Endpoint Definitions
The study evaluates whether existing mammography AI models can preserve high cancer sensitivity (`>=98%` primary target, `>=95%` secondary target) while correctly dismissing noncancer examinations when thresholds are calibrated **exclusively on source labels (RSNA)** and applied without target tuning to an external population-screening cohort (**NLBS**).

All metrics strictly distinguish screening triage endpoints:
- **Sensitivity:** `TP / (TP + FN)` — proportion of cancer-positive examinations retained (`score >= tau`) for radiologist review.
- **Specificity (correct noncancer dismissal):** `TN / (TN + FP)` — proportion of noncancer examinations dismissed (`score < tau`).
- **Overall dismissal:** `(TN + FN) / N` — total proportion dismissed, which mixes true noncancer dismissals (`TN`) with missed cancers (`FN`) and must never be conflated with specificity.
- **False Omission Rate (FOR):** `FN / (TN + FN)` — cancer prevalence among dismissed examinations.

---

## 2. Source Partitioning, Calibration & Target Quarantine
- **RSNA (`11,913` women, `54,706` images, `486` cancers):** Patient-disjoint split (`seed=42`) into `train` (`8,339` patients / `340` cancers), `train_calib` (`1,192` / `49` for dynamic threshold/early-stopping selection), and held-out `val_calib` (`2,382` / `97`, strictly unseen during training and checkpoint selection).
- **Source Evaluation:** Two-fold patient-disjoint cross-fitting inside `val_calib` (`fold_a`: 1,191/49; `fold_b`: 1,191/48).
- **Target Operating Thresholds (`tau_98`, `tau_95`):** Empirical order-statistic threshold selection on full `val_calib` (`C=97` cancers; `k = C - ceil(r * C)`), forcing `score >= tau` retention for radiologist review (not standalone cancer diagnosis).
- **Target-Label Quarantine & Cryptographic Locking:** All external inference runs mount strictly label-free manifests checked by `assert_no_forbidden_columns`. Raw scores and frozen dismissal flags are written and SHA-256 locked prior to joining external cancer outcomes.

---

## 3. Retrospective Chronology Disclosure
This study was **not prospectively registered** before observing any external target outcomes:
1. Initial `ce_b5` and `trust_b5` NLBS outcomes were inspected on November 20, 2026.
2. [protocols/analysis_plan.md](../protocols/analysis_plan.md) and [protocols/protocol_v1.md](../protocols/protocol_v1.md) were frozen on November 21, 2026 prior to running inference on the four added primary models (`dinov2_rsna`, `resnet50_rsna`, `gmic_pretrained`, `nyu_fourview_pretrained`), whose primary six-model results were inspected on November 24, 2026.
3. Experiments 1–3 (`gmic_rsna_finetuned`, `nyu_fourview_rsna_finetuned`, `glam_pretrained`, `end2end_cbis_ddsm`, and CMMD/LUMINA/IMDB/MIAS stress cohorts) were added as post-hoc protocol expansions on November 24–26, 2026.
4. Post-hoc exploratory normal (`N=4,557`) versus false-positive recall (`N=1,476`) stratification was computed later from locked predictions without modifying thresholds or models.

---

## 4. Preprocessing & Precision Details
- **Stratum A (`ce_b5`, `trust_b5`, `dinov2_rsna`, `resnet50_rsna`):** VOI LUTs, `MONOCHROME1` inversion, right-breast mirroring, foreground cropping (0 NLBS fallbacks), `uint16` quantization, resized (`1520x912`, `518x518`, `854x512`).
- **GMIC & GLAM:** Native `2944x1920` chest-wall aligned cropping with per-image z-score (`gmic_rsna_finetuned` Experiment 3 crop fallbacks: 1 CMMD, 6 LUMINA, 5 MIAS; 0 NLBS fallbacks on primary `gmic_pretrained`).
- **NYU Four-View:** Native `2677x1942` (CC) / `2974x1748` (MLO), 10 test-time augmentations (`seed=0`), label-blind tie-breaking across duplicate view slots, `max(L, R)` aggregation.
- **FP32 vs FP16 Cutoffs:** Primary thresholds use FP32 cutoffs applied to AMP FP16 NLBS scores; historical FP16 cutoffs differed by `<=0.000036` (causing 7 `ce_b5` @98% and 8 `trust_b5` @95% noncancer flips, 0 cancer flips).

---

## 5. Statistical Analysis
- **Cluster-Aware Confidence Intervals:** 2,000 paired cluster-bootstrap replicates (`split_cluster_id`, `seed=42`, `5,868` NLBS clusters).
- **Two-Stage Nested Bootstrap:** Resamples RSNA `val_calib` patients (re-estimating `tau_98`) and NLBS `split_cluster_id` clusters simultaneously (`2,000 / 2,000` valid replicates).
- **Paired Hypothesis Tests (Fixed Thresholds):** Exact 149-cluster sign-flip randomization test for cancer retention (sensitivity) and 5,868-cluster Obuchowski score Z-test (`scipy.stats.norm.logsf`, `log10` domain) for dismissal, Holm-Bonferroni adjusted per 15-pair family (`alpha=0.05`), plus a pooled 30-test global Holm robustness check (`0` decision flips) and 50,000 Monte Carlo cluster permutations (`P <= 1/50,001`).
- **FOR Bounds:** One-sided 99% Clopper-Pearson upper bounds assume independent dismissed examinations and are reported separately from positive-cluster miss rates (`N=149` clusters). Zero-miss (`FN=0`) FOR bootstrap CIs are suppressed as degenerate.
