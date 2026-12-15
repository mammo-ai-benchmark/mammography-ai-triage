# Model Availability & Licensing Guide

**No model weights or upstream model repositories are redistributed in this repository.** Trained RSNA-supervised checkpoints remain subject to the RSNA-SMBC non-commercial DUA and upstream model licenses.

---

## 1. All Ten Model Configurations

### Primary Six-Model Benchmark
| Stratum | Model ID | Backbone / Architecture | Source Repo & Revision | Training / Fine-Tuning Regime | Upstream License |
|---|---|---|---|---|---|
| **A** | `ce_b5` | Mammo-CLIP EfficientNet-B5 (frozen UPMC encoder) + linear head | `shawn24/Mammo-CLIP` (`2f356926a00fc3f0d9fdad1193c1464fd9adf564`, `b5-model-best-epoch-7.tar`) | RSNA `train` BCE, fixed epoch 20 | `CC BY-NC-SA 4.0` + RSNA DUA |
| **A** | `trust_b5` | Mammo-CLIP EfficientNet-B5 (frozen UPMC encoder) + linear head | `shawn24/Mammo-CLIP` (`2f356926a00fc3f0d9fdad1193c1464fd9adf564`, `b5-model-best-epoch-7.tar`) | RSNA `train` reimplemented TRUST-style loss (BCE + Focal + Dynamic Dismissal, no target recalibration), fixed epoch 20 | `CC BY-NC-SA 4.0` + RSNA DUA |
| **A** | `dinov2_rsna` | Frozen DINOv2 `ViT-S/14` + `LayerNorm->Dropout->Linear` head | `facebookresearch/dinov2` (`7764ea0f912e53c92e82eb78a2a1631e92725fc8`) | RSNA `train` BCE head, best `train_calib` AUROC | `Apache-2.0` + RSNA DUA |
| **A** | `resnet50_rsna` | TorchVision ResNet-50 (`IMAGENET1K_V2`) | `pytorch/vision` (`resnet50-11ad3fa6.pth`) | End-to-end RSNA `train`, best `train_calib` AUROC | `BSD-3-Clause` + RSNA DUA |
| **B** | `gmic_pretrained` | GMIC ResNet-18 (Global + Local + Fusion) | `nyukat/GMIC` (`594029efe6184bcca3a151fa1dd46c5fd620cb25`, `sample_model_1.p`) | Original NYU pretrained weights (no RSNA updates; thresholds calibrated on RSNA `val_calib`) | `AGPL-3.0` |
| **B** | `nyu_fourview_pretrained` | NYU Four-View Image-Only CNN | `nyukat/breast_cancer_classifier` (`6176ebea6950b0a953339593d2da417ab846dae0`, `sample_image_model.p`) | Original NYU pretrained weights (no RSNA updates; thresholds calibrated on RSNA `val_calib`) | `AGPL-3.0` |

### Experiment 1 — Within-Architecture RSNA Fine-Tuning
| Model ID | Base Checkpoint | Fine-Tuning Strategy | Selection Rule | License |
|---|---|---|---|---|
| `gmic_rsna_finetuned` | `nyukat/GMIC` (`sample_model_1.p`) | Partial fine-tuning (`ds_net.layer_list.4`, `dn_resnet.layer4`, MIL attention, classifier/fusion; malignant-only BCE + L1 saliency) | Best `train_calib` AUROC | `AGPL-3.0` + RSNA DUA |
| `nyu_fourview_rsna_finetuned` | `nyukat/breast_cancer_classifier` (`sample_image_model.p`) | Head-only (`fc1_cc/mlo`, `output_layer_cc/mlo`; malignant NLLLoss) | Best `train_calib` AUROC | `AGPL-3.0` + RSNA DUA |

### Experiment 2 — Original Pretrained Category C Models (Thresholdless)
| Model ID | Source Repo | Upstream Artifact | Notes & License Status |
|---|---|---|---|
| `glam_pretrained` | `nyukat/GLAM` | `model_joint.ckpt` (SHA-256 `a647ba9176b3e11d...`) | Proprietary NYU non-commercial license; `src/triage/exp2_adapters.py` applies an in-memory PyTorch 2.x `get_max_window` floor-division compatibility patch (`EXTERNAL ACTION`: NYU OIL clarification pending). |
| `end2end_cbis_ddsm` | `lishen/end2end-all-conv` | Converted TorchScript inference graph | `CC BY-NC-SA 4.0`; film-trained on CBIS-DDSM (`1152x896` uncropped). |

---

## 2. Important Implementation Distinctions
- `trust_b5` is an **independent reimplementation** of TRUST-style regularization (`FocalLoss` + `DynamicDismissalLoss`) without the original paper's 20% labeled target-site recalibration; it is not an official upstream TRUST checkpoint.
- `glam_pretrained` and `end2end_cbis_ddsm` are evaluated strictly under Experiment 2 Category C (threshold-independent AUROC/AUPRC only), with zero RSNA threshold selection.
- Candidate checkpoints `petrini_twoview_efnb3` (`blocked_upstream`: truncated 88.0 MiB file) and `frcnn_cad` (`disqualified`: dead URL and legacy Caffe/CUDA 8.0 incompatibility) were excluded per protocol before evaluation.
