# Study Protocols — Source-Selected High-Sensitivity Mammography AI Triage

**Repository:** `https://github.com/mammo-ai-benchmark/mammography-ai-triage`

---

## Core Research Question
> Can existing mammography AI models reliably preserve cancer sensitivity and correctly dismiss noncancer examinations when transferred to an unseen external screening population using thresholds calibrated exclusively on a source dataset?

## Primary Six-Model Benchmark (Two Evaluation Strata)

| Stratum | Model ID | Model Family & Pretraining | Status |
|---|---|---|---|
| **A: RSNA-Supervised** | `ce_b5` | Mammo-CLIP EfficientNet-B5 (UPMC frozen) + BCE head | Complete (frozen RSNA calibration & locked NLBS) |
| **A: RSNA-Supervised** | `trust_b5` | Mammo-CLIP EfficientNet-B5 (UPMC frozen) + TRUST-style focal/dismissal head | Complete (frozen RSNA calibration & locked NLBS) |
| **A: RSNA-Supervised** | `dinov2_rsna` | DINOv2 ViT-S/14 (LVD-142M frozen) + RSNA cancer head | Complete (frozen RSNA calibration & locked NLBS) |
| **A: RSNA-Supervised** | `resnet50_rsna` | ImageNet ResNet-50 (`IMAGENET1K_V2`) end-to-end RSNA fine-tune | Complete (frozen RSNA calibration & locked NLBS) |
| **B: Pretrained-Direct** | `gmic_pretrained` | GMIC ResNet-18 (NYU 2010–2017, `sample_model_1.p`, `2944x1920`) | Complete (frozen RSNA calibration & locked NLBS) |
| **B: Pretrained-Direct** | `nyu_fourview_pretrained` | NYU Four-View CNN (NYU 2010–2017, `sample_image_model.p`, image-only) | Complete (frozen RSNA calibration & locked NLBS) |

## Scope Boundary
This repository documents an unadapted, source-frozen external validation benchmark and failure-mechanism analysis across RSNA, NL-Breast-Screening (NLBS), CMMD, LUMINA, IMDB, and MIAS (no target-label calibration, no prospective clinical deployment claim, and no new training algorithm). See:
- [protocol_v1.md](protocol_v1.md) — Primary six-model source calibration and NLBS external evaluation protocol.
- [analysis_plan.md](analysis_plan.md) — Prespecified endpoints, cluster bootstrap, and crop-fallback rules.
- [specialist_finetuning_protocol_v1.md](specialist_finetuning_protocol_v1.md) — Experiment 1 within-architecture RSNA fine-tuning protocol.
- [expanded_three_experiment_protocol_v1.md](expanded_three_experiment_protocol_v1.md) — Experiments 1–3 external expansion protocol.
