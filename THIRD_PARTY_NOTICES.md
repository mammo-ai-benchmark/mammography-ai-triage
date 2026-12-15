# Third-Party Notices & Licensing

This repository contains original evaluation, calibration, and statistical analysis code plus adapter interfaces for external mammography AI models. **No upstream repositories, model weights, or medical imaging datasets are redistributed here.** Users who wish to run inference or training must obtain upstream code, checkpoints, and dataset approvals directly from the rights holders and comply with all applicable licenses.

---

## 1. Upstream Model & Backbone Licenses

| Model Identifier(s) | Upstream Repository / Source | Pinned Revision / Artifact | Verified Upstream License | Redistribution & Usage Notes |
|---|---|---|---|---|
| `ce_b5`, `trust_b5` | `shawn24/Mammo-CLIP` | Revision `2f356926a00fc3f0d9fdad1193c1464fd9adf564` (`b5-model-best-epoch-7.tar`) | **CC BY-NC-SA 4.0** (non-commercial, ShareAlike) | Backbone weights and RSNA-trained linear heads are **not redistributed**; RSNA-trained weights are additionally bound by the RSNA-SMBC non-commercial DUA. |
| `dinov2_rsna` | `facebookresearch/dinov2` | Revision `7764ea0f912e53c92e82eb78a2a1631e92725fc8` (`dinov2_vits14_pretrain.pth`) | **Apache-2.0** | Upstream backbone is Apache-2.0; the RSNA-trained classification head is bound by the RSNA-SMBC DUA and is **not redistributed**. |
| `resnet50_rsna` | `pytorch/vision` (`TorchVision ResNet-50`) | `ResNet50_Weights.IMAGENET1K_V2` (`resnet50-11ad3fa6.pth`) | **BSD-3-Clause** | Upstream ImageNet weights are BSD-3-Clause; RSNA fine-tuned weights are bound by the RSNA-SMBC DUA and are **not redistributed**. |
| `gmic_pretrained`, `gmic_rsna_finetuned` | `nyukat/GMIC` | Revision `594029efe6184bcca3a151fa1dd46c5fd620cb25` (`sample_model_1.p`) | **AGPL-3.0** | Pretrained checkpoint is governed by AGPL-3.0; RSNA fine-tuned weights are additionally bound by the RSNA-SMBC DUA. Neither checkpoint nor upstream source code is redistributed here. |
| `nyu_fourview_pretrained`, `nyu_fourview_rsna_finetuned` | `nyukat/breast_cancer_classifier` | Revision `6176ebea6950b0a953339593d2da417ab846dae0` (`sample_image_model.p`) | **AGPL-3.0** | Pretrained checkpoint is governed by AGPL-3.0; RSNA fine-tuned weights are additionally bound by the RSNA-SMBC DUA. Neither is redistributed here. |
| `glam_pretrained` | `nyukat/GLAM` | `model_joint.ckpt` (Experiment 2 only) | **Proprietary NYU Non-Commercial Research License** | See Section 2 below regarding the in-memory PyTorch 2.x compatibility adjustment in `src/triage/exp2_adapters.py`. Neither `nyukat/GLAM` source nor `model_joint.ckpt` is redistributed. |
| `end2end_cbis_ddsm` | `lishen/end2end-all-conv` | Converted TorchScript inference graph (Experiment 2 only) | **CC BY-NC-SA 4.0** | Non-commercial ShareAlike; converted weights are **not redistributed**. |

---

## 2. Special Notice: `nyukat/GLAM` Runtime Compatibility Adjustment (`src/triage/exp2_adapters.py`)

`nyukat/GLAM` is governed by a proprietary New York University non-commercial research license (`nyukat/GLAM/LICENSE`) stating:
> *"1) the above copyright notice, this paragraph and the following three paragraphs will prominently appear in all internal copies and modifications; 2) no rights to sublicense or further distribute this model are granted; 3) no rights to modify this model are granted; and 4) no rights to assign this license are granted."*

During internal Experiment 2 evaluation under PyTorch 2.5.1, `src.modeling.common_functions.get_max_window` in upstream GLAM raises a runtime error on PyTorch 1.x implicit tensor floor division (`max_linear_idx // W_map`). `src/triage/exp2_adapters.py` (`build_glam_model`) applies an in-memory runtime monkey-patch replacing `//` with `torch.div(max_linear_idx, W_map, rounding_mode="floor")` without modifying upstream files on disk or altering `model_joint.ckpt` weights or mathematical semantics.

**Compliance status:** Because clause (3) states *"no rights to modify this model are granted"* (despite clause (1) referencing *"internal copies and modifications"*), written clarification from the New York University Office of Industrial Liaison (`+1-212-263-8178`) remains pending. This notice preserves full transparency; no GLAM weights or upstream files are distributed in this repository.

---

## 3. Dataset Governance Summary

All six imaging cohorts remain governed by their respective data providers and Data Use Agreements; no patient-level records, DICOMs, or case-level outcome manifests are included in this repository. See [docs/DATA_AVAILABILITY.md](docs/DATA_AVAILABILITY.md) for official portals, citations, and access terms.
