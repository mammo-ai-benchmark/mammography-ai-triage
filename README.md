# High-Sensitivity Mammography AI Triage at Source-Selected Thresholds: External Testing in Canadian Screening and Cross-Domain Cohorts

Official evaluation, calibration, statistical audit, and figure-reproduction codebase accompanying the Original Research manuscript submitted to *Radiology: Artificial Intelligence* (RSNA).

---

## 1. Plain-English Overview & Research Question

**Governing Research Question:**  
Can existing mammography artificial intelligence (AI) models preserve high cancer sensitivity (`>=98%`) while correctly dismissing noncancer examinations from radiologist review when their operating thresholds are selected exclusively from source-dataset labels and transferred without target-site tuning to an external screening cohort?

**Key Answer:**  
High ranking discrimination (AUROC) does not automatically translate into safe or useful rule-out dismissal at an unseen hospital. On the external Canadian screening cohort (`NLBS`, `N = 6,184` four-view studies; `151` cancers), only two of six primary models retained `>=98%` observed cancer sensitivity (`nyu_fourview_pretrained` `100.00%`, `dinov2_rsna` `98.01%`), and neither exceeded `9.86%` specificity — leaving more than `90%` of noncancer screening examinations retained for radiologist review.

---

## 2. Retrospective Study Design & Post-Hoc Expansion Disclosure

This is a **retrospective external testing study** (not prospectively registered).  
- Initial cross-entropy (`ce_b5`) and reimplemented TRUST-style (`trust_b5`) NLBS results were inspected on November 20, 2026.  
- The primary protocol and analysis plan ([protocols/protocol_v1.md](protocols/protocol_v1.md), [protocols/analysis_plan.md](protocols/analysis_plan.md)) were frozen on November 21, 2026 prior to inference of the remaining four primary models (`dinov2_rsna`, `resnet50_rsna`, `gmic_pretrained`, `nyu_fourview_pretrained`).  
- Primary six-model outcomes were observed on November 24, 2026, followed by post-hoc protocol expansions **Experiments 1–3** (November 24–26, 2026) and post-hoc exploratory normal (`N = 4,557`) versus false-positive recall (`N = 1,476`) stratification.  
- **Target-Label Quarantine:** External target labels (NLBS, CMMD, LUMINA, IMDB, MIAS) were strictly excluded from model training, checkpoint selection, preprocessing, and threshold calibration. External predictions were generated from label-free manifests (`assert_no_forbidden_columns`) and SHA-256 locked before outcome joining.

---

## 3. Experimental Architecture: Ten Models & Four Evaluations

### Primary Six-Model Benchmark (`NLBS`, Source-Calibrated at RSNA `val_calib`)
- **Stratum A — RSNA-Supervised:**
  1. `ce_b5` — Frozen UPMC Mammo-CLIP EfficientNet-B5 encoder + RSNA BCE linear head (fixed epoch 20)
  2. `trust_b5` — Frozen UPMC Mammo-CLIP EfficientNet-B5 encoder + independent reimplementation of TRUST-style focal/dismissal regularization (fixed epoch 20; no 20% target recalibration)
  3. `dinov2_rsna` — Frozen DINOv2 `ViT-S/14` + RSNA `LayerNorm->Dropout->Linear` head (best `train_calib` AUROC)
  4. `resnet50_rsna` — TorchVision ResNet-50 (`IMAGENET1K_V2`) end-to-end RSNA fine-tuned (best `train_calib` AUROC)
- **Stratum B — Original Pretrained Specialists (No RSNA Weight Updates; RSNA-Calibrated Thresholds):**
  5. `gmic_pretrained` — NYU Globally-Aware Multiple Instance Classifier (`nyukat/GMIC`)
  6. `nyu_fourview_pretrained` — NYU Four-View Image-Only CNN (`nyukat/breast_cancer_classifier`)

### Companion Experiments (Post-Hoc Expansions)
- **Experiment 1 (Within-Architecture RSNA Fine-Tuning):** Evaluates `gmic_rsna_finetuned` (partial fine-tuning) and `nyu_fourview_rsna_finetuned` (head-only fine-tuning) against their NYU-pretrained counterparts (no paired hypothesis tests).
- **Experiment 2 (Threshold-Independent Pretrained Ranking, Category C):** Evaluates `gmic_pretrained`, `glam_pretrained` (`nyukat/GLAM`), `nyu_fourview_pretrained`, and `end2end_cbis_ddsm` (`lishen/end2end-all-conv`) on NLBS using AUROC/AUPRC without RSNA threshold calibration.
- **Experiment 3 (Unpooled External Stress Tests):** Evaluates all six RSNA-supervised configurations (`ce_b5`, `trust_b5`, `dinov2_rsna`, `resnet50_rsna`, `gmic_rsna_finetuned`, `nyu_fourview_rsna_finetuned`, with NYU excluded where four-view studies are absent) across CMMD, LUMINA, IMDB, and MIAS without cross-cohort pooling.

---

## 4. Six Datasets & Distinct Clinical Roles

| Dataset | Country | Clinical Role | Key Cohort Counts |
|---|---|---|---|
| **RSNA-SMBC** | USA / Australia | Source training & calibration | `11,913` women (`54,706` images, `486` cancers): `train` `8,339` (`340` pos), `train_calib` `1,192` (`49` pos), `val_calib` `2,382` (`97` pos) |
| **NLBS** | Canada | **Primary external population-screening cohort** *(only screening cohort)* | `6,359` studies (`26,988` images); **`6,184` matched 4-view studies** (`5,868` clusters; `151` cancers in `149` clusters; `4,557` normal, `1,476` FP recalls) |
| **CMMD** | China | Diagnostic biopsy-enriched stress test | `1,775` full (`1,310` mal / `465` benign); `826` four-view (`765` / `61`) |
| **LUMINA** | Turkey | Multi-vendor diagnostic stress test | `468` cases (`218` mal / `250` noncancer; `0` four-view) |
| **IMDB** | India | Tertiary oncology / mixed diagnostic stress test | `1,665` four-view; pathology-confirmed Analysis A `284` (`252`/`32`); Analysis B `1,663` (`252`/`1,411`; `97.7%` noncancer unfollowed) |
| **MIAS v1.21** | United Kingdom | Legacy digitized film stress test | `161` MLO pairs (`52` mal / `56` benign / `53` normal; `0` CC views) |

CMMD, LUMINA, IMDB, and MIAS are **not** population-screening validations and are never pooled with NLBS.

---

## 5. Metric Definitions

Threshold assignment defines `score >= tau` as **retained for radiologist review** (not a standalone cancer diagnosis) and `score < tau` as **proposed dismissal**.
- **Sensitivity:** `TP / (TP + FN)` — cancer retention.
- **Specificity:** `TN / (TN + FP)` — **correct noncancer dismissal**.
- **Overall Dismissal:** `(TN + FN) / N` — total below-threshold proportion (mixes true noncancer dismissals with missed cancers; never used as a substitute for specificity).
- **False Omission Rate (FOR):** `FN / (TN + FN)` — cancer prevalence among dismissed examinations.

---

## 6. Main Results (`NLBS`, `N = 6,184`, RSNA `98%` Source-Selected Thresholds)

| Stratum | Model | AUROC (95% CI) | AUPRC | Sensitivity (`TP/151`) | Specificity (`TN/6,033`) | Overall Dismissal | Missed Cancers | Exam FOR |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **A** | `ce_b5` | `0.7089` (`0.6668–0.7463`) | `0.0548` | `90.07%` (`136/151`) | `31.00%` (`1,870/6,033`) | `30.48%` | `15` | `0.80%` |
| **A** | `trust_b5` | `0.7040` (`0.6617–0.7423`) | `0.0539` | `84.77%` (`128/151`) | `40.18%` (`2,424/6,033`) | `39.57%` | `23` | `0.94%` |
| **A** | `dinov2_rsna` | `0.6299` (`0.5861–0.6710`) | `0.0425` | `98.01%` (`148/151`) | `9.86%` (`595/6,033`) | `9.67%` | `3` | `0.50%` |
| **A** | `resnet50_rsna` | `0.6452` (`0.5935–0.6941`) | `0.1039` | `97.35%` (`147/151`) | `5.42%` (`327/6,033`) | `5.35%` | `4` | `1.21%` |
| **B** | `gmic_pretrained` | `0.8541` (`0.8187–0.8874`) | `0.3437` | `97.35%` (`147/151`) | `24.81%` (`1,497/6,033`) | `24.27%` | `4` | `0.27%` |
| **B** | `nyu_fourview_pretrained` | `0.7925` (`0.7551–0.8280`) | `0.1490` | `100.00%` (`151/151`) | `1.99%` (`120/6,033`) | `1.94%` | `0` | `0.00%` |

### Key Failure-Mechanism Findings
1. **Narrow Source Headroom:** RSNA two-fold out-of-fold `@98%` dismissal was only `6.76%–13.39%`, with `3/6` primary models dropping below `98%` sensitivity under half-fold (`C=48–49`) calibration.
2. **Threshold Estimation Uncertainty:** Two-stage nested cluster bootstraps (`2,000` replicates) across the `97` source calibration cancers yielded wide uncertainty (`64.73%–100.00%` sensitivity; `1.62%–66.39%` specificity).
3. **Score Shift vs. Discrimination:** Models with moderate/high AUROC (`ce_b5` `0.7089`, `trust_b5` `0.7040`, `gmic_pretrained` `0.8541`) still failed to simultaneously hold `>=98%` sensitivity and substantial specificity under frozen RSNA cutoffs, and fine-tuning GMIC/NYU on RSNA raised dismissal (`33.15%`, `14.68%`) while lowering sensitivity below `98%` (`96.03%`, `96.69%`).
4. **Domain Fragility:** Cross-domain AUROC and `@98%` sensitivity degraded sharply on diagnostic and legacy-film cohorts (`0.4486–0.7426` in four-view/eligible analyses; `7.69%–94.23%` sensitivity on MIAS film).

Detailed results, Experiment 1–3 breakdowns, and statistical audit logs are linked in [docs/RESULTS_GUIDE.md](docs/RESULTS_GUIDE.md).

---

## 7. Repository Structure

```
mammography-ai-triage/
├── README.md
├── LICENSE
├── THIRD_PARTY_NOTICES.md
├── CITATION.cff
├── requirements-analysis.txt
├── requirements-lock.txt
├── docs/                   # Reproducibility, data/model availability, methodology, provenance
├── protocols/              # Frozen experimental protocols, YAML configs, analysis plan
├── src/                    # Preprocessing, model adapters, training, calibration, locking/eval
├── scripts/                # Evaluation, calibration, preprocessing, statistical & Modal scripts
├── reports/                # Verified aggregate summaries & primary/extended statistical audits
├── figures/                # Reproducible 1200-dpi PNG + SVG figures & figure generator
├── tables/                 # Machine-readable summary CSVs & provenance checksums
├── references/             # BibTeX reference library
└── tests/                  # Unit & synthetic validation tests
```

---

## 8. Quick Start (CPU Verification & Figure Regeneration)

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements-analysis.txt

# 1. Verify syntax across all modules, scripts, and tests
python -m compileall -q src scripts tests figures

# 2. Regenerate all six 1200-dpi PNG + SVG figures from aggregate JSON reports
python figures/generate_figures.py

# 3. Run CPU statistical & quarantine unit tests (no restricted datasets required)
python -m unittest tests/test_quarantine_and_eval.py tests/test_statistical_audit_primary.py -v
python -c "import tests.test_statistical_audit_extended as t; [getattr(t, f)() for f in dir(t) if f.startswith('test_')]"
```

For full Level 2–4 statistical, inference, and training commands (requiring authorized datasets and upstream model checkpoints), see [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md).

---

## 9. Data, Models, & Licensing

- **Data Availability:** Raw images, patient identifiers, case-level manifests, and per-exam prediction CSVs are **not redistributed**. Acquisition portals, DUAs, citations, and expected CSV schemas are documented in [docs/DATA_AVAILABILITY.md](docs/DATA_AVAILABILITY.md).
- **Model Availability & Licenses:** Author-written code is MIT-licensed ([LICENSE](LICENSE)); upstream architectures and checkpoints remain governed by `AGPL-3.0`, `CC BY-NC-SA 4.0`, `Apache-2.0`, `BSD-3-Clause`, and NYU's proprietary non-commercial license (`nyukat/GLAM` runtime PyTorch 2.x compatibility disclosure in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [docs/MODEL_AVAILABILITY.md](docs/MODEL_AVAILABILITY.md)).

---

## 10. Study Limitations

- Retrospective secondary analysis of de-identified public archives; no prospective clinical trial, radiologist reader study, or power calculation.
- NLBS screening cohort is overwhelmingly single-vendor (`6,181/6,184` GE Medical Systems, `3` Siemens) with unrecorded sex and redacted dates.
- RSNA `val_calib` contains `97` cancers, driving wide nested threshold-estimation intervals; `trust_b5` is an independent reimplementation without target recalibration.
- IMDB has `582` numeric patient-ID suffix collisions and `97.7%` unfollowed noncancer cases; MIAS has `0` craniocaudal views; LUMINA has `0` four-view cases.
- Independent replication of statistical scripts by an external biostatistician has not yet been completed.

---

## 11. Citation & Provenance

See [CITATION.cff](CITATION.cff) and [docs/PROVENANCE.md](docs/PROVENANCE.md).
