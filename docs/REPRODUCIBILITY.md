# Reproducibility Guide

This repository supports four distinct levels of reproduction depending on whether you hold the restricted imaging datasets, upstream repositories, and GPU compute:

1. **Level 1 — Aggregate Figures, Tables & Unit Tests (CPU-only, works out of the box)**
2. **Level 2 — Full Statistical Re-Audit from Locked Predictions (CPU-only, requires local restricted manifests & locked prediction CSVs)**
3. **Level 3 — External Inference from Preprocessed Images / Checkpoints (GPU, requires authorized datasets & upstream weights)**
4. **Level 4 — Full RSNA Training & Calibration (GPU, requires RSNA-SMBC under DUA)**

---

## 1. Environment Setup (Level 1 — CPU-Only Out of the Box)

Tested on Python 3.12 (`3.12.10` used for manuscript audits) and Python 3.14:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-analysis.txt
```

For full PyTorch / DICOM / Modal training and inference environments, see `requirements-lock.txt` (pinned Python 3.12 direct dependencies).

---

## 2. Out-of-the-Box Verification Commands (Level 1)

### Syntax & Repository Hygiene
```bash
python -m compileall -q src scripts tests figures
```

### Regenerate All Six Publication Figures (1200 dpi PNG + SVG)
```bash
python figures/generate_figures.py
```
Outputs are written to `figures/Figure_01_Study_Design.{png,svg}` through `figures/Figure_06_Cross_Cohort_Heatmaps.{png,svg}` from the verified aggregate JSON summaries in `reports/`.

### Run Synthetic & Statistical Unit Tests
```bash
python -m unittest tests/test_quarantine_and_eval.py tests/test_statistical_audit_primary.py -v
python -c "import tests.test_statistical_audit_extended as t; [getattr(t, f)() for f in dir(t) if f.startswith('test_')]"
```
> Integration tests requiring non-redistributable local `datasets/`, `external/`, or `models/` files are automatically skipped when those local files are absent (`unittest.skipUnless`). Skipped integration tests are never counted as passing.

---

## 3. Reproducibility Matrix (Levels 2–4)

| Manuscript Output | Experiment | Script | Required Local Inputs (Beyond Public Repo) | Output Artifact |
|---|---|---|---|---|
| **Primary 6-Model Summary & Tables 2–3** | Primary Benchmark | `scripts/evaluate_six_models.py` | RSNA `splits_seed42.csv`, NLBS `exam_manifest.csv` & `4view` manifests, locked predictions | `reports/primary/six_model_summary.{json,md}` |
| **Table S1–S5, S8 (Primary Statistical Audit)** | Primary Stats | `scripts/run_statistical_audit_primary.py` | NLBS manifests + locked RSNA/NLBS per-exam score CSVs | `reports/statistics/primary_audit/stat_audit_primary.json` |
| **Table S10–S11, Exp 1 & S7 CIs (Extended Audit)** | Extended Stats | `scripts/run_statistical_audit_extended.py` & `scripts/run_nlbs_normal_vs_fp_recall.py` | NLBS/IMDB/MIAS manifests + locked predictions + `stat_audit_primary.json` | `reports/statistics/extended_audit/` |
| **Experiment 1 (GMIC / NYU Fine-Tuning)** | Exp 1 | `scripts/run_gmic_finetune_modal.py`, `scripts/run_nyu_finetune_modal.py`, `scripts/evaluate_specialist_finetune.py` | RSNA + NLBS DICOMs, `nyukat/GMIC`, `nyukat/breast_cancer_classifier` | `reports/experiments/exp1/*.json` |
| **Experiment 2 (Category C Pretrained)** | Exp 2 | `scripts/run_exp2_modal.py`, `scripts/evaluate_exp2.py` | NLBS DICOMs, `nyukat/GLAM`, `lishen/end2end-all-conv`, `nyukat/GMIC`, `nyukat/breast_cancer_classifier` | `reports/experiments/exp2/exp2_summary.{json,md}` |
| **Experiment 3 (CMMD, LUMINA, IMDB, MIAS)** | Exp 3 | `scripts/run_exp3_modal.py`, `scripts/evaluate_exp3.py`, `scripts/evaluate_imdb_ffdm_4view.py` | CMMD, LUMINA, IMDB, MIAS raw archives + trained checkpoints | `reports/experiments/exp3/` |
| **Figures 1–6 (`1200 dpi` PNG + SVG)** | All | `figures/generate_figures.py` | *Included* (`reports/primary/six_model_summary.json`, `reports/experiments/exp3/...`) | `figures/Figure_01..06.{png,svg}` |

---

## 4. Independent Statistical Replication Status
All statistical analyses in `reports/statistics/` were executed deterministically (`seed=42`, `B=2,000`) by the study authors from locked prediction files. Independent replication by an external biostatistician has not yet been performed.
