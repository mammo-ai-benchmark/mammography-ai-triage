# Data Availability & Access Guide

No raw medical images (DICOM or PNG), patient identifiers, case-level clinical manifests, or per-examination model prediction CSVs are redistributed in this repository. External researchers must obtain each dataset directly from its official host under the governing Data Use Agreement (DUA) or open license.

---

## 1. Datasets & Clinical Roles

| Dataset | Country / Setting | Clinical Role | Primary Cohort Denominators | License / Terms | Official Source |
|---|---|---|---|---|---|
| **RSNA-SMBC** | USA (2013–2020) & Australia (2013–2015) | **Source training & calibration** | 11,913 women, 54,706 images, 486 cancers (`train`: 8,339 pts / 340 cancers; `train_calib`: 1,192 pts / 49 cancers; `val_calib`: 2,382 pts / 97 cancers) | Non-commercial research DUA; redistribution prohibited | RSNA MIRA / Kaggle (`10.1148/dataset.smbc.2024`) |
| **NL-Breast-Screening (NLBS)** | Canada | **Primary external population-screening cohort** | 26,988 images, 6,359 studies (5,942 clusters); **6,184 four-view studies** (5,868 clusters; 151 cancers across 149 positive clusters; 4,557 normal screens, 1,476 false-positive recalls) | `CC BY 4.0` (HREB `2025.020`, dates/IDs redacted) | FRDR (`10.1038/s41597-025-05866-0`) |
| **CMMD** | China (Jul 2012–Jan 2016) | **Diagnostic biopsy-enriched stress test** *(not population screening)* | 1,775 full (1,310 malignant, 465 benign); 826 four-view (765 malignant, 61 benign) | `CC BY 4.0` + TCIA policy & required citation | TCIA (`10.7937/tcia.eqde-4b16`) |
| **LUMINA** | Turkey | **Multi-vendor diagnostic stress test** *(not population screening)* | 468 cases (218 malignant, 250 noncancer; 1,285/1,824 images; 0 four-view) | `CC BY-NC 4.0` (non-commercial) | OSF (`osf.io/b63jc/`) |
| **IMDB** | India (r1: 2020; r2: Aug–Dec 2025) | **Tertiary oncology / mixed diagnostic stress test** *(not population screening)* | 1,665 four-view exams; Analysis A pathology-confirmed (284: 252/32); Analysis B (1,663: 252/1,411; 97.7% of noncancer unfollowed) | IBIA Open Access (DBT Biotech-PRIDE & FeED; `AIIMSA1985/06.08.2024`) | Indian Biological Images Archive (IBIA) |
| **MIAS v1.21** | United Kingdom (1994) | **Legacy digitized film stress test** *(not population screening)* | 161 MLO pairs (52 malignant, 56 benign, 53 normal; 0 CC views) | `CC BY 2.0 UK` | University of Cambridge Apollo (`10.17863/CAM.105113`) |

> **Critical Pooling Rule:** NLBS is the **only** external population-screening cohort. CMMD, LUMINA, IMDB, and MIAS are unpooled external domain stress tests and must never be pooled with NLBS or cited as population-screening dismissal validations.

---

## 2. Expected Local Directory & Manifest Schemas

When running local preprocessing or inference pipelines after obtaining authorized datasets, place data under the gitignored `datasets/` root using the schemas below.

### Expected Directory Layout
```
datasets/
├── rsna/
│   ├── manifest.csv
│   └── splits_seed42.csv
├── nlbs/
│   ├── manifest.csv
│   ├── exam_manifest.csv
│   └── inference_manifest_stage_c.csv
├── cohort_splits/
│   ├── rsna_val_calib_2fold_seed42.csv
│   ├── rsna_val_calib_4view_selection.csv
│   ├── nlbs_4view_study_eligibility.csv
│   └── nlbs_4view_common_cohort_label_free.csv
└── exp3_meta/
    ├── *_inference_manifest.csv
    └── *_outcome_manifest.csv
```

### Key Input Schemas
- **RSNA `splits_seed42.csv`:** `patient_id, image_id, split, cancer, laterality, view, site_id, machine_id, rel_path`
- **NLBS label-free inference manifest (`inference_manifest_stage_c.csv`):** `image_uid, StudyInstanceUID, SeriesInstanceUID, exam_id, case_id, visit_idx, split_cluster_id, laterality, view_position, manufacturer, manufacturer_model, photometric_interpretation, dicom_rel_path` (strictly checked by `assert_no_forbidden_columns` to prohibit label leakage)
- **NLBS 4-view label-free manifest (`nlbs_4view_common_cohort_label_free.csv`):** `StudyInstanceUID, split_cluster_id, view_slot, image_uid, laterality, view_position, manufacturer, photometric_interpretation, dicom_rel_path, n_candidates_in_slot`
- **NLBS outcome manifest (`exam_manifest.csv`, joined ONLY after prediction SHA-256 locking):** `exam_id, case_id, visit_idx, cohort_group, StudyInstanceUID, n_images, exam_cancer, n_cancer_images, hard_to_state_negative, ages, n_distinct_ages, manufacturers, models, has_L, has_R, has_CC, has_MLO, split_cluster_id`
- **Experiment 3 external manifests (`exp3_meta/`):**
  - Inference: `dataset_id, cluster_id, exam_id, image_id, laterality, view, image_path, acquisition_meta, preprocess_version`
  - Outcome (post-lock join only): `dataset_id, cluster_id, exam_id, outcome_label, label_source, cohort_role, eligibility_flags`

---

## 3. Data Preparation Commands

1. Build label-free NLBS inference manifest:
   ```bash
   python scripts/build_nlbs_inference_manifest.py
   ```
2. Generate RSNA `val_calib` 2-fold splits and NLBS 4-view label-free eligibility manifests:
   ```bash
   python scripts/prepare_eval_cohorts.py
   ```
3. Build Experiment 3 IMDB inference/outcome manifests:
   ```bash
   python scripts/build_imdb_manifests.py
   ```
