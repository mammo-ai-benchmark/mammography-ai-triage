# Statistical Audit Extension v2.2.8 (CPU-Only, Read-Only Locked Inputs)

- **Generated (UTC):** `2026-12-15T15:04:56.098949+00:00`
- **Seed / Bootstrap:** `seed = 42`, `B = 2000`
- **Output JSON SHA-256:** `ac12a3a77d9b2eb289e0392b51067571a36d824a5dc4d728dbb77c74053fa976`
- **Source `stat_audit_v2_2_1.json` SHA-256:** `fbb07c2b6a20e3b4ff806e63b187ce051625ff5d53f1c50e77dd8ecbe4de3725`

## 1. Table S10 — Paired Two-Stage Nested Bootstrap (Shared RSNA Patients + NLBS Clusters, N = 6,184)
Valid replicates: `2000 / 2000`.

| Contrast (A minus B) | ΔSens, pp (Nested 95% CI) | ΔSpec, pp (Nested 95% CI) | ΔDis, pp (Nested 95% CI) |
|---|---|---|---|
| `ce_b5_minus_trust_b5` | +5.30 (-3.21, +9.49) | -9.18 (-9.71, +6.34) | -9.09 (-9.61, +6.26) |
| `ce_b5_minus_dinov2_rsna` | -7.95 (-23.81, +1.82) | +21.13 (+4.66, +46.55) | +20.81 (+4.57, +46.01) |
| `ce_b5_minus_resnet50_rsna` | -7.28 (-21.59, +10.86) | +25.58 (-3.69, +48.22) | +25.13 (-3.86, +47.48) |
| `ce_b5_minus_gmic_pretrained` | -7.28 (-22.83, +4.91) | +6.18 (-23.42, +37.64) | +6.21 (-22.96, +37.14) |
| `ce_b5_minus_nyu_fourview_pretrained` | -9.93 (-26.18, -0.68) | +29.01 (+1.02, +52.55) | +28.54 (+0.98, +51.77) |
| `trust_b5_minus_dinov2_rsna` | -13.25 (-29.86, +1.74) | +30.32 (+3.73, +48.16) | +29.90 (+3.63, +47.57) |
| `trust_b5_minus_resnet50_rsna` | -12.58 (-25.17, +11.11) | +34.76 (-4.75, +50.30) | +34.22 (-4.94, +49.64) |
| `trust_b5_minus_gmic_pretrained` | -12.58 (-32.04, +4.76) | +15.37 (-23.35, +41.12) | +15.30 (-22.86, +40.82) |
| `trust_b5_minus_nyu_fourview_pretrained` | -15.23 (-34.00, -0.68) | +38.19 (+0.37, +55.37) | +37.63 (+0.35, +54.87) |
| `dinov2_rsna_minus_resnet50_rsna` | +0.66 (-6.06, +16.11) | +4.44 (-12.88, +13.45) | +4.32 (-12.94, +13.34) |
| `dinov2_rsna_minus_gmic_pretrained` | +0.66 (-7.20, +9.03) | -14.95 (-42.48, +4.66) | -14.60 (-41.68, +4.67) |
| `dinov2_rsna_minus_nyu_fourview_pretrained` | -1.99 (-9.72, +1.93) | +7.87 (-11.45, +16.26) | +7.73 (-11.21, +16.05) |
| `resnet50_rsna_minus_gmic_pretrained` | +0.00 (-15.03, +7.48) | -19.39 (-44.04, +5.36) | -18.92 (-43.07, +5.55) |
| `resnet50_rsna_minus_nyu_fourview_pretrained` | -2.65 (-18.41, +0.74) | +3.43 (-14.52, +18.59) | +3.41 (-14.18, +18.53) |
| `gmic_pretrained_minus_nyu_fourview_pretrained` | -2.65 (-10.56, +0.67) | +22.82 (+0.66, +39.06) | +22.33 (+0.66, +38.29) |

## 2. Global 30-Test Log-Domain Holm Robustness Check (alpha = 0.05)
- **Decision flips vs separate 15-pair families:** `0`
- **Sensitivity sig (separate -> global 30):** `5 -> 5`
- **Dismissal sig (separate -> global 30):** `15 -> 15`
- **Largest global-30 dismissal Holm P:** `ce_b5_minus_gmic_pretrained` = `9.83e-18` (`log10 P = -17.01`)

## 3. Exp 1 Descriptive Paired Cluster-Bootstrap 95% CIs (No Hypothesis Test)
| Contrast (FT minus Pretrained) | ΔAUROC (95% CI) | ΔAUPRC (95% CI) | ΔSens, pp (95% CI) | ΔSpec, pp (95% CI) | ΔDis, pp (95% CI) |
|---|---|---|---|---|---|
| `gmic_rsna_finetuned_minus_gmic_pretrained` | +0.0082 (-0.0068, +0.0247) | -0.0092 (-0.0356, +0.0168) | -1.32 (-3.40, +0.00) | +9.07 (+8.06, +10.06) | +8.88 (+7.90, +9.83) |
| `nyu_fourview_rsna_finetuned_minus_nyu_fourview_pretrained` | -0.0079 (-0.0324, +0.0157) | +0.0109 (-0.0161, +0.0395) | -3.31 (-6.54, -0.68) | +12.98 (+12.09, +13.89) | +12.74 (+11.86, +13.66) |

## 4. Table S7 Bootstrap 95% CIs — IMDB (6 Subsets) & MIAS (N = 161)
| Subset | Model | AUROC (95% CI) | AUPRC (95% CI) | Sens @98% (95% CI) | Spec @98% (95% CI) |
|---|---|---|---|---|---|
| `analysis_a_r1_path` (N=61, 60/1) | `ce_b5` | 0.5000 (unestimable) | 0.9888 (unestimable) | 100.00% (degen, FN=0) | 0.00% (unestimable) |
| `analysis_a_r1_path` (N=61, 60/1) | `trust_b5` | 0.5167 (unestimable) | 0.9894 (unestimable) | 100.00% (degen, FN=0) | 0.00% (unestimable) |
| `analysis_a_r1_path` (N=61, 60/1) | `dinov2_rsna` | 0.4000 (unestimable) | 0.9853 (unestimable) | 100.00% (degen, FN=0) | 0.00% (unestimable) |
| `analysis_a_r1_path` (N=61, 60/1) | `resnet50_rsna` | 0.4167 (unestimable) | 0.9860 (unestimable) | 98.33% (94.92%, 100.00%) | 0.00% (unestimable) |
| `analysis_a_r1_path` (N=61, 60/1) | `gmic_rsna_finetuned` | 0.2000 (unestimable) | 0.9747 (unestimable) | 98.33% (94.92%, 100.00%) | 0.00% (unestimable) |
| `analysis_a_r1_path` (N=61, 60/1) | `nyu_fourview_rsna_finetuned` | 0.4667 (unestimable) | 0.9878 (unestimable) | 100.00% (degen, FN=0) | 0.00% (unestimable) |
| `analysis_a_r2_path` (N=223, 192/31) | `ce_b5` | 0.5061 (0.3935, 0.6210) | 0.8649 (0.8019, 0.9216) | 91.15% (86.77%, 94.85%) | 9.68% (0.00%, 21.74%) |
| `analysis_a_r2_path` (N=223, 192/31) | `trust_b5` | 0.5040 (0.3917, 0.6169) | 0.8634 (0.8001, 0.9210) | 88.54% (83.68%, 92.94%) | 9.68% (0.00%, 21.74%) |
| `analysis_a_r2_path` (N=223, 192/31) | `dinov2_rsna` | 0.5204 (0.4076, 0.6290) | 0.8822 (0.8291, 0.9316) | 98.96% (97.31%, 100.00%) | 0.00% (degen, TN=0) |
| `analysis_a_r2_path` (N=223, 192/31) | `resnet50_rsna` | 0.5632 (0.4509, 0.6653) | 0.8817 (0.8229, 0.9366) | 98.44% (96.37%, 100.00%) | 0.00% (degen, TN=0) |
| `analysis_a_r2_path` (N=223, 192/31) | `gmic_rsna_finetuned` | 0.5109 (0.4081, 0.6093) | 0.8824 (0.8292, 0.9297) | 96.35% (93.47%, 98.51%) | 0.00% (degen, TN=0) |
| `analysis_a_r2_path` (N=223, 192/31) | `nyu_fourview_rsna_finetuned` | 0.5576 (0.4500, 0.6680) | 0.8909 (0.8360, 0.9374) | 99.48% (98.40%, 100.00%) | 0.00% (degen, TN=0) |
| `analysis_a_combined_path` (N=284, 252/32) | `ce_b5` | 0.5510 (0.4352, 0.6567) | 0.9038 (0.8548, 0.9466) | 93.25% (90.12%, 96.09%) | 9.38% (0.00%, 20.69%) |
| `analysis_a_combined_path` (N=284, 252/32) | `trust_b5` | 0.5515 (0.4383, 0.6560) | 0.9034 (0.8535, 0.9467) | 91.27% (87.70%, 94.53%) | 9.38% (0.00%, 20.69%) |
| `analysis_a_combined_path` (N=284, 252/32) | `dinov2_rsna` | 0.5213 (0.4142, 0.6178) | 0.9066 (0.8642, 0.9448) | 99.21% (98.01%, 100.00%) | 0.00% (degen, TN=0) |
| `analysis_a_combined_path` (N=284, 252/32) | `resnet50_rsna` | 0.5442 (0.4382, 0.6492) | 0.9017 (0.8526, 0.9469) | 98.41% (96.55%, 99.61%) | 0.00% (degen, TN=0) |
| `analysis_a_combined_path` (N=284, 252/32) | `gmic_rsna_finetuned` | 0.5035 (0.4098, 0.5982) | 0.9033 (0.8610, 0.9401) | 96.83% (94.40%, 98.81%) | 0.00% (degen, TN=0) |
| `analysis_a_combined_path` (N=284, 252/32) | `nyu_fourview_rsna_finetuned` | 0.5501 (0.4463, 0.6528) | 0.9094 (0.8653, 0.9481) | 99.60% (98.76%, 100.00%) | 0.00% (degen, TN=0) |
| `analysis_b_r1_orig` (N=304, 60/244) | `ce_b5` | 0.5212 (0.4316, 0.6075) | 0.2398 (0.1696, 0.3368) | 100.00% (degen, FN=0) | 0.00% (degen, TN=0) |
| `analysis_b_r1_orig` (N=304, 60/244) | `trust_b5` | 0.5082 (0.4183, 0.5956) | 0.2323 (0.1636, 0.3259) | 100.00% (degen, FN=0) | 0.00% (degen, TN=0) |
| `analysis_b_r1_orig` (N=304, 60/244) | `dinov2_rsna` | 0.5055 (0.4177, 0.5901) | 0.2627 (0.1828, 0.3658) | 100.00% (degen, FN=0) | 0.00% (degen, TN=0) |
| `analysis_b_r1_orig` (N=304, 60/244) | `resnet50_rsna` | 0.4971 (0.4143, 0.5818) | 0.2449 (0.1692, 0.3457) | 98.33% (94.03%, 100.00%) | 1.64% (0.40%, 3.50%) |
| `analysis_b_r1_orig` (N=304, 60/244) | `gmic_rsna_finetuned` | 0.5169 (0.4293, 0.6006) | 0.2511 (0.1798, 0.3721) | 98.33% (94.34%, 100.00%) | 1.23% (0.00%, 2.78%) |
| `analysis_b_r1_orig` (N=304, 60/244) | `nyu_fourview_rsna_finetuned` | 0.5476 (0.4623, 0.6311) | 0.2410 (0.1772, 0.3412) | 100.00% (degen, FN=0) | 0.82% (0.00%, 2.07%) |
| `analysis_b_r2_orig` (N=1359, 192/1167) | `ce_b5` | 0.5379 (0.4955, 0.5783) | 0.1591 (0.1328, 0.2004) | 91.15% (86.98%, 94.90%) | 14.40% (12.43%, 16.53%) |
| `analysis_b_r2_orig` (N=1359, 192/1167) | `trust_b5` | 0.5365 (0.4955, 0.5780) | 0.1589 (0.1329, 0.1997) | 88.54% (84.00%, 92.79%) | 17.74% (15.65%, 20.00%) |
| `analysis_b_r2_orig` (N=1359, 192/1167) | `dinov2_rsna` | 0.5103 (0.4693, 0.5529) | 0.1529 (0.1252, 0.1887) | 98.96% (97.33%, 100.00%) | 0.43% (0.09%, 0.85%) |
| `analysis_b_r2_orig` (N=1359, 192/1167) | `resnet50_rsna` | 0.5299 (0.4864, 0.5760) | 0.1630 (0.1344, 0.2067) | 98.44% (96.43%, 100.00%) | 1.20% (0.60%, 1.86%) |
| `analysis_b_r2_orig` (N=1359, 192/1167) | `gmic_rsna_finetuned` | 0.5170 (0.4709, 0.5622) | 0.1539 (0.1299, 0.1897) | 96.35% (93.41%, 98.91%) | 4.88% (3.70%, 6.16%) |
| `analysis_b_r2_orig` (N=1359, 192/1167) | `nyu_fourview_rsna_finetuned` | 0.5115 (0.4677, 0.5571) | 0.1573 (0.1312, 0.1990) | 99.48% (98.30%, 100.00%) | 0.86% (0.35%, 1.46%) |
| `analysis_b_combined_orig` (N=1663, 252/1411) | `ce_b5` | 0.5444 (0.5077, 0.5830) | 0.1779 (0.1517, 0.2167) | 93.25% (90.08%, 96.31%) | 11.91% (10.23%, 13.61%) |
| `analysis_b_combined_orig` (N=1663, 252/1411) | `trust_b5` | 0.5421 (0.5059, 0.5795) | 0.1773 (0.1506, 0.2151) | 91.27% (87.87%, 94.58%) | 14.67% (12.85%, 16.51%) |
| `analysis_b_combined_orig` (N=1663, 252/1411) | `dinov2_rsna` | 0.5102 (0.4723, 0.5500) | 0.1660 (0.1398, 0.2004) | 99.21% (98.00%, 100.00%) | 0.35% (0.07%, 0.70%) |
| `analysis_b_combined_orig` (N=1663, 252/1411) | `resnet50_rsna` | 0.5182 (0.4802, 0.5594) | 0.1760 (0.1468, 0.2143) | 98.41% (96.64%, 99.64%) | 1.28% (0.71%, 1.90%) |
| `analysis_b_combined_orig` (N=1663, 252/1411) | `gmic_rsna_finetuned` | 0.5180 (0.4777, 0.5595) | 0.1694 (0.1433, 0.2045) | 96.83% (94.58%, 98.78%) | 4.25% (3.24%, 5.36%) |
| `analysis_b_combined_orig` (N=1663, 252/1411) | `nyu_fourview_rsna_finetuned` | 0.5154 (0.4735, 0.5573) | 0.1661 (0.1412, 0.2025) | 99.60% (98.74%, 100.00%) | 0.85% (0.42%, 1.35%) |
| `mias` (N=161, 52/109) | `ce_b5` | 0.5258 (0.4360, 0.6191) | 0.3426 (0.2613, 0.4654) | 94.23% (86.79%, 100.00%) | 11.93% (6.19%, 17.93%) |
| `mias` (N=161, 52/109) | `trust_b5` | 0.5319 (0.4435, 0.6247) | 0.3419 (0.2619, 0.4646) | 86.54% (76.19%, 95.31%) | 23.85% (16.50%, 32.08%) |
| `mias` (N=161, 52/109) | `dinov2_rsna` | 0.5567 (0.4505, 0.6529) | 0.3981 (0.3005, 0.5340) | 7.69% (1.69%, 15.56%) | 92.66% (87.39%, 97.20%) |
| `mias` (N=161, 52/109) | `resnet50_rsna` | 0.4486 (0.3530, 0.5492) | 0.3064 (0.2252, 0.4144) | 65.38% (52.50%, 78.18%) | 30.28% (21.82%, 38.84%) |
| `mias` (N=161, 52/109) | `gmic_rsna_finetuned` | 0.5453 (0.4502, 0.6397) | 0.3965 (0.2941, 0.5244) | 15.38% (6.00%, 26.23%) | 93.58% (88.46%, 97.41%) |
