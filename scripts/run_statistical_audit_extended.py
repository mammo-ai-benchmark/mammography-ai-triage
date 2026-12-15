"""Read-only CPU-only Extended Statistical Audit (Zero GPU, Locked Inputs Only).

Adds four targeted statistical robustness outputs WITHOUT modifying any locked inputs,
prior audit scripts, or historical results:
  1. Paired two-stage nested cluster bootstrap across all 15 primary model pairs (Table S10):
     shared RSNA val_calib patient resampling (re-estimating tau_98 per model) + shared
     NLBS split_cluster_id resampling (B=2,000, seed=42). Captures source-threshold +
     target-sample uncertainty simultaneously while preserving the paired design.
  2. Global 30-test log10-domain Holm-Bonferroni robustness check pooling the 15 raw
     exact cluster sign-flip sensitivity P values and 15 raw Obuchowski score-Z P values,
     compared against the primary separate 15-pair endpoint families (alpha=0.05).
  3. Exp 1 descriptive paired cluster-bootstrap 95% CIs (gmic_rsna_finetuned minus
     gmic_pretrained; nyu_fourview_rsna_finetuned minus nyu_fourview_pretrained; no test).
  4. Table S7 bootstrap 95% CIs across IMDB (6 subsets, 6 models) and MIAS (161 MLO pairs,
     5 models), suppressing AUROC CIs whenever n_neg <= 1 (e.g., IMDB A r1: n_neg = 1).
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.run_statistical_audit_primary import (
    MODELS,
    N_BOOT,
    SEED,
    format_log10_p,
    holm_bonferroni_log10,
    sha256_file,
    weighted_auroc_fast,
)
from src.evaluation.stage_c_eval import compute_auprc, compute_auroc
from src.training.calibration import compute_target_recall_threshold

EXP3_MODELS_6: Tuple[str, ...] = (
    "ce_b5",
    "trust_b5",
    "dinov2_rsna",
    "resnet50_rsna",
    "gmic_rsna_finetuned",
    "nyu_fourview_rsna_finetuned",
)
EXP3_MODELS_5: Tuple[str, ...] = (
    "ce_b5",
    "trust_b5",
    "dinov2_rsna",
    "resnet50_rsna",
    "gmic_rsna_finetuned",
)


def _ci_dict(vals: np.ndarray, point: float | None = None) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "mean": float(np.mean(vals)),
        "ci95_low": float(np.percentile(vals, 2.5)),
        "ci95_high": float(np.percentile(vals, 97.5)),
    }
    if point is not None:
        out["point"] = float(point)
    return out


def compute_paired_nested_two_stage_bootstrap(
    rsna_scores_by_model: Dict[str, np.ndarray],
    y_rsna: np.ndarray,
    nlbs_scores_by_model: Dict[str, np.ndarray],
    y_nlbs: np.ndarray,
    cluster_codes: np.ndarray,
    n_clust: int,
    models: Sequence[str] = MODELS,
    n_boot: int = N_BOOT,
    seed: int = SEED,
    target_recall: float = 0.98,
) -> Dict[str, Any]:
    """Shared two-stage nested bootstrap across models.

    Every replicate draws:
      - ONE RSNA val_calib patient index vector (shared across all models) to re-estimate tau_98.
      - ONE NLBS split_cluster_id weight vector (shared across all models) for target evaluation.
    y_nlbs NEVER enters RSNA threshold estimation.
    """
    n_rsna = len(y_rsna)
    pos_mask = y_nlbs == 1
    neg_mask = y_nlbs == 0
    rng = np.random.default_rng(seed)

    # Precompute point metrics at full-val_calib frozen thresholds
    pt_tau: Dict[str, float] = {}
    pt_sens: Dict[str, float] = {}
    pt_spec: Dict[str, float] = {}
    pt_dis: Dict[str, float] = {}
    for m in models:
        t = float(compute_target_recall_threshold(rsna_scores_by_model[m][y_rsna == 1], target_recall))
        pt_tau[m] = t
        s_n = nlbs_scores_by_model[m]
        dis = s_n < t
        ret = ~dis
        pt_sens[m] = float(ret[pos_mask].sum() / pos_mask.sum())
        pt_spec[m] = float(dis[neg_mask].sum() / neg_mask.sum())
        pt_dis[m] = float(dis.sum() / len(y_nlbs))

    b_tau = {m: np.empty(n_boot, dtype=np.float64) for m in models}
    b_sens = {m: np.empty(n_boot, dtype=np.float64) for m in models}
    b_spec = {m: np.empty(n_boot, dtype=np.float64) for m in models}
    b_dis = {m: np.empty(n_boot, dtype=np.float64) for m in models}

    valid = 0
    for _ in range(n_boot):
        r_idx = rng.integers(0, n_rsna, size=n_rsna)
        yr = y_rsna[r_idx]
        if yr.sum() == 0:
            continue
        r_pos_mask = yr == 1
        c_weights = np.bincount(rng.integers(0, n_clust, size=n_clust), minlength=n_clust)
        w = c_weights[cluster_codes]
        w_pos = float(w[pos_mask].sum())
        w_neg = float(w[neg_mask].sum())
        w_tot = float(w.sum())
        if w_pos <= 0.0 or w_neg <= 0.0 or w_tot <= 0.0:
            continue

        for m in models:
            tau_star = float(compute_target_recall_threshold(rsna_scores_by_model[m][r_idx][r_pos_mask], target_recall))
            dis_star = nlbs_scores_by_model[m] < tau_star
            ret_star = ~dis_star
            b_tau[m][valid] = tau_star
            b_sens[m][valid] = float(w[pos_mask & ret_star].sum() / w_pos)
            b_spec[m][valid] = float(w[neg_mask & dis_star].sum() / w_neg)
            b_dis[m][valid] = float(w[dis_star].sum() / w_tot)
        valid += 1

    single_models = {}
    for m in models:
        single_models[m] = {
            "tau": _ci_dict(b_tau[m][:valid], pt_tau[m]),
            "sens": _ci_dict(b_sens[m][:valid], pt_sens[m]),
            "spec": _ci_dict(b_spec[m][:valid], pt_spec[m]),
            "dis": _ci_dict(b_dis[m][:valid], pt_dis[m]),
        }

    pairs = {}
    for i in range(len(models)):
        for j in range(i + 1, len(models)):
            ma, mb = models[i], models[j]
            pkey = f"{ma}_minus_{mb}"
            pairs[pkey] = {
                "delta_sens98_nested": _ci_dict(b_sens[ma][:valid] - b_sens[mb][:valid], pt_sens[ma] - pt_sens[mb]),
                "delta_spec98_nested": _ci_dict(b_spec[ma][:valid] - b_spec[mb][:valid], pt_spec[ma] - pt_spec[mb]),
                "delta_dis98_nested": _ci_dict(b_dis[ma][:valid] - b_dis[mb][:valid], pt_dis[ma] - pt_dis[mb]),
                "tau_a_minus_tau_b_nested_boot_note": "Thresholds differ in scale across architectures; compare operational endpoints only.",
            }

    return {
        "n_boot_requested": n_boot,
        "n_valid_reps": valid,
        "seed": seed,
        "target_recall": target_recall,
        "single_models": single_models,
        "paired_contrasts_15": pairs,
    }


def compute_global_30_holm(paired_contrasts_15: Dict[str, Any], alpha: float = 0.05) -> Dict[str, Any]:
    """Pool 15 sensitivity sign-flip raw P values + 15 Obuchowski score-Z raw log10 P values."""
    keys: List[str] = []
    labels: List[str] = []
    families: List[str] = []
    raw_log10: List[float] = []
    sep_holm_display: List[str] = []
    sep_sig: List[bool] = []

    pair_names = list(paired_contrasts_15.keys())
    assert len(pair_names) == 15

    for pk in pair_names:
        v = paired_contrasts_15[pk]
        ct = v["cancer_retention_cluster_test"]
        p_raw = float(ct["p_cluster_perm_raw"])
        p_sep = float(ct["p_cluster_perm_holm"])
        keys.append(pk)
        labels.append(f"{pk}::sensitivity")
        families.append("sensitivity")
        raw_log10.append(math.log10(max(p_raw, 1e-323)) if p_raw > 0 else -323.0)
        sep_holm_display.append(f"{p_sep:.6f}")
        sep_sig.append(p_sep < alpha)

    for pk in pair_names:
        v = paired_contrasts_15[pk]
        dt = v["overall_dismissal_cluster_test"]
        lp_raw = float(dt["log10_p_cluster_z_raw"])
        lp_sep = float(dt["log10_p_cluster_z_holm"])
        keys.append(pk)
        labels.append(f"{pk}::dismissal")
        families.append("dismissal")
        raw_log10.append(lp_raw)
        sep_holm_display.append(str(dt["p_cluster_z_holm_display"]))
        sep_sig.append(lp_sep < math.log10(alpha))

    global_log10 = holm_bonferroni_log10(raw_log10)
    rows = []
    decision_flips = 0
    for idx in range(30):
        g_lp = float(global_log10[idx])
        g_sig = g_lp < math.log10(alpha)
        flipped = g_sig != sep_sig[idx]
        if flipped:
            decision_flips += 1
        rows.append({
            "pair": keys[idx],
            "endpoint": families[idx],
            "raw_log10_p": float(raw_log10[idx]),
            "separate_15_holm_display": sep_holm_display[idx],
            "separate_15_sig_alpha005": bool(sep_sig[idx]),
            "global_30_log10_holm_p": g_lp,
            "global_30_holm_display": f"{10.0**g_lp:.6f}" if g_lp >= -3.0 else format_log10_p(g_lp),
            "global_30_sig_alpha005": bool(g_sig),
            "decision_changed": bool(flipped),
        })

    dis_rows = [r for r in rows if r["endpoint"] == "dismissal"]
    max_dis_row = max(dis_rows, key=lambda r: r["global_30_log10_holm_p"])
    sens_rows = [r for r in rows if r["endpoint"] == "sensitivity"]
    return {
        "alpha": alpha,
        "n_tests_pooled": 30,
        "decision_flips_vs_separate_15": decision_flips,
        "n_sensitivity_sig_separate": sum(r["separate_15_sig_alpha005"] for r in sens_rows),
        "n_sensitivity_sig_global30": sum(r["global_30_sig_alpha005"] for r in sens_rows),
        "n_dismissal_sig_separate": sum(r["separate_15_sig_alpha005"] for r in dis_rows),
        "n_dismissal_sig_global30": sum(r["global_30_sig_alpha005"] for r in dis_rows),
        "largest_global30_dismissal_holm": {
            "pair": max_dis_row["pair"],
            "log10_p": max_dis_row["global_30_log10_holm_p"],
            "display": max_dis_row["global_30_holm_display"],
        },
        "tests": rows,
    }


def _weighted_auprc_fast(y: np.ndarray, scores: np.ndarray, weights: np.ndarray) -> float:
    """Exact weighted average-precision (matches sklearn.metrics.average_precision_score for integer weights)."""
    # Expand only when needed? Fast exact replicate-safe computation via sort + tie grouping!
    order = np.argsort(-scores, kind="mergesort")
    y_s = y[order]
    w_s = weights[order].astype(np.float64)
    s_s = scores[order]
    tot_pos = float(np.sum(w_s * y_s))
    if tot_pos <= 0.0:
        return float("nan")
    starts = np.flatnonzero(np.r_[True, s_s[1:] != s_s[:-1]])
    grp_tp = np.add.reduceat(w_s * y_s, starts)
    grp_w = np.add.reduceat(w_s, starts)
    nz = grp_w > 0.0
    grp_tp = grp_tp[nz]
    grp_w = grp_w[nz]
    cum_tp = np.cumsum(grp_tp)
    cum_w = np.cumsum(grp_w)
    precision = cum_tp / cum_w
    recall_inc = grp_tp / tot_pos
    return float(np.sum(precision * recall_inc))


def compute_exp1_paired_bootstrap(
    nlbs_meta: pd.DataFrame,
    cluster_codes: np.ndarray,
    n_clust: int,
    root: Path,
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> Dict[str, Any]:
    """Descriptive paired cluster-bootstrap 95% CIs for Exp 1 fine-tuned minus pretrained."""
    y = nlbs_meta["exam_cancer"].values.astype(np.int64)
    pos_mask = y == 1
    neg_mask = y == 0

    specs = [
        (
            "gmic_rsna_finetuned_minus_gmic_pretrained",
            "gmic_rsna_finetuned",
            "reports/experiments/exp1/predictions_locked/gmic_rsna_finetuned_locked_nlbs_predictions.csv",
            "reports/experiments/exp1/gmic_rsna_finetuned_nlbs_evaluation.json",
            "gmic_pretrained",
            "reports/primary/locked_nlbs/gmic_pretrained_locked_nlbs_predictions.csv",
            "reports/primary/six_model_summary.json",
        ),
        (
            "nyu_fourview_rsna_finetuned_minus_nyu_fourview_pretrained",
            "nyu_fourview_rsna_finetuned",
            "reports/experiments/exp1/predictions_locked/nyu_fourview_rsna_finetuned_locked_nlbs_predictions.csv",
            "reports/experiments/exp1/nyu_fourview_rsna_finetuned_nlbs_evaluation.json",
            "nyu_fourview_pretrained",
            "reports/primary/locked_nlbs/nyu_fourview_pretrained_locked_nlbs_predictions.csv",
            "reports/primary/six_model_summary.json",
        ),
    ]

    rng = np.random.default_rng(seed)
    shared_w = np.vstack([np.bincount(rng.integers(0, n_clust, size=n_clust), minlength=n_clust) for _ in range(n_boot)])
    out: Dict[str, Any] = {}

    for cname, m_ft, csv_ft, json_ft, m_pre, csv_pre, json_pre in specs:
        dft = pd.read_csv(root / csv_ft)
        dpre = pd.read_csv(root / csv_pre)
        jft = json.loads((root / json_ft).read_text(encoding="utf-8"))
        jpre = json.loads((root / json_pre).read_text(encoding="utf-8"))
        tau_ft = float(jft["nlbs_common_4view_primary"]["target_98"]["threshold"])
        tau_pre = float(jpre["rsna_source_eval"][m_pre]["full_val_calib_thresholds"]["target_98"])

        mft = nlbs_meta.merge(dft[["StudyInstanceUID", "score"]], on="StudyInstanceUID", how="inner").sort_values("StudyInstanceUID").reset_index(drop=True)
        mpre = nlbs_meta.merge(dpre[["StudyInstanceUID", "score"]], on="StudyInstanceUID", how="inner").sort_values("StudyInstanceUID").reset_index(drop=True)
        assert len(mft) == 6184 and len(mpre) == 6184
        assert (mft["StudyInstanceUID"].values == mpre["StudyInstanceUID"].values).all()

        s_ft = mft["score"].values.astype(np.float64)
        s_pre = mpre["score"].values.astype(np.float64)
        dis_ft = s_ft < tau_ft
        dis_pre = s_pre < tau_pre
        ret_ft = ~dis_ft
        ret_pre = ~dis_pre

        # Exact point checks against published JSONs
        assert abs(float(compute_auroc(y, s_ft)) - float(jft["nlbs_common_4view_primary"]["auroc"])) < 1e-6
        assert abs(float(compute_auroc(y, s_pre)) - float(jpre["nlbs_common_4view_primary"]["models"][m_pre]["auroc"])) < 1e-6
        assert abs(float(compute_auprc(y, s_ft)) - float(jft["nlbs_common_4view_primary"]["auprc"])) < 1e-6
        assert abs(float(_weighted_auprc_fast(y, s_ft, np.ones_like(y))) - float(compute_auprc(y, s_ft))) < 1e-12

        pt = {
            "delta_auroc": float(compute_auroc(y, s_ft) - compute_auroc(y, s_pre)),
            "delta_auprc": float(compute_auprc(y, s_ft) - compute_auprc(y, s_pre)),
            "delta_sens98": float(ret_ft[pos_mask].mean() - ret_pre[pos_mask].mean()),
            "delta_spec98": float(dis_ft[neg_mask].mean() - dis_pre[neg_mask].mean()),
            "delta_dis98": float(dis_ft.mean() - dis_pre.mean()),
        }

        b_da = np.empty(n_boot)
        b_dp = np.empty(n_boot)
        b_ds = np.empty(n_boot)
        b_dsp = np.empty(n_boot)
        b_dd = np.empty(n_boot)
        for b in range(n_boot):
            w = shared_w[b][cluster_codes]
            wp = float(w[pos_mask].sum())
            wn = float(w[neg_mask].sum())
            wt = float(w.sum())
            b_da[b] = weighted_auroc_fast(y, s_ft, w) - weighted_auroc_fast(y, s_pre, w)
            b_dp[b] = _weighted_auprc_fast(y, s_ft, w) - _weighted_auprc_fast(y, s_pre, w)
            b_ds[b] = w[pos_mask & ret_ft].sum() / wp - w[pos_mask & ret_pre].sum() / wp
            b_dsp[b] = w[neg_mask & dis_ft].sum() / wn - w[neg_mask & dis_pre].sum() / wn
            b_dd[b] = w[dis_ft].sum() / wt - w[dis_pre].sum() / wt

        out[cname] = {
            "note": "Descriptive only; unmatched partial vs head-only update protocols; no paired hypothesis test performed.",
            "delta_auroc": _ci_dict(b_da, pt["delta_auroc"]),
            "delta_auprc": _ci_dict(b_dp, pt["delta_auprc"]),
            "delta_sens98": _ci_dict(b_ds, pt["delta_sens98"]),
            "delta_spec98": _ci_dict(b_dsp, pt["delta_spec98"]),
            "delta_dis98": _ci_dict(b_dd, pt["delta_dis98"]),
        }
    return out


def _bootstrap_binary_metrics(
    y: np.ndarray,
    scores: np.ndarray,
    dismissed98: np.ndarray,
    cluster_codes: np.ndarray,
    n_clust: int,
    n_boot: int = N_BOOT,
    seed: int = SEED,
) -> Dict[str, Any]:
    """Cluster-bootstrap 95% CIs for one external stress cohort/model; suppresses AUROC CI if n_neg<=1 or n_pos<=1."""
    n_pos = int((y == 1).sum())
    n_neg = int((y == 0).sum())
    pos_mask = y == 1
    neg_mask = y == 0
    ret = ~dismissed98

    pt_auroc = float(compute_auroc(y, scores)) if (n_pos > 0 and n_neg > 0) else float("nan")
    pt_auprc = float(compute_auprc(y, scores)) if (n_pos > 0 and n_neg > 0) else float("nan")
    pt_sens = float(ret[pos_mask].mean()) if n_pos > 0 else float("nan")
    pt_spec = float(dismissed98[neg_mask].mean()) if n_neg > 0 else float("nan")

    rng = np.random.default_rng(seed)
    b_auc, b_prc, b_sens, b_spec = [], [], [], []
    for _ in range(n_boot):
        w = np.bincount(rng.integers(0, n_clust, size=n_clust), minlength=n_clust)[cluster_codes]
        wp = float(w[pos_mask].sum())
        wn = float(w[neg_mask].sum())
        if wp > 0 and wn > 0 and n_pos > 1 and n_neg > 1:
            b_auc.append(weighted_auroc_fast(y, scores, w))
            b_prc.append(_weighted_auprc_fast(y, scores, w))
        if wp > 0:
            b_sens.append(float(w[pos_mask & ret].sum() / wp))
        if wn > 0:
            b_spec.append(float(w[neg_mask & dismissed98].sum() / wn))

    fn_obs = int((pos_mask & dismissed98).sum())
    fp_obs = int((neg_mask & ret).sum())
    return {
        "n_exams": int(len(y)),
        "n_pos": n_pos,
        "n_neg": n_neg,
        "auroc": (
            {"point": pt_auroc, "unestimable_ci": True, "reason": f"n_neg={n_neg} <= 1 or n_pos={n_pos} <= 1"}
            if (n_neg <= 1 or n_pos <= 1)
            else _ci_dict(np.asarray(b_auc), pt_auroc)
        ),
        "auprc": (
            {"point": pt_auprc, "unestimable_ci": True, "reason": f"n_neg={n_neg} <= 1 or n_pos={n_pos} <= 1"}
            if (n_neg <= 1 or n_pos <= 1)
            else _ci_dict(np.asarray(b_prc), pt_auprc)
        ),
        "sens98": (
            {"point": pt_sens, "degenerate_zero_fn": True, "ci95_low": None, "ci95_high": None}
            if fn_obs == 0
            else _ci_dict(np.asarray(b_sens), pt_sens)
        ),
        "spec98": (
            {"point": pt_spec, "unestimable_ci": True, "reason": f"n_neg={n_neg} <= 1"}
            if n_neg <= 1
            else (
                {"point": pt_spec, "degenerate_zero_tn": True, "ci95_low": None, "ci95_high": None}
                if fp_obs == n_neg
                else _ci_dict(np.asarray(b_spec), pt_spec)
            )
        ),
    }


def compute_table_s7_cis(root: Path, n_boot: int = N_BOOT, seed: int = SEED) -> Dict[str, Any]:
    """Compute bootstrap 95% CIs for all IMDB (6 subsets) and MIAS (161 pairs) rows in Table S7."""
    # IMDB
    im_json = json.loads((root / "reports/experiments/exp3/imdb_mias/imdb_results.json").read_text(encoding="utf-8"))
    im_man = pd.read_csv(root / "datasets/exp3_meta/imdb_ffdm_4view_outcome_manifest.csv")
    im_man["release"] = im_man["eligibility_flags"].apply(lambda s: json.loads(s)["release"])

    subset_masks = {
        "analysis_a_r1_path": (im_man["release"] == "r1") & im_man["label_source"].isin(["pathology_confirmed_malignant", "pathology_confirmed_benign"]),
        "analysis_a_r2_path": (im_man["release"] == "r2") & im_man["label_source"].isin(["pathology_confirmed_malignant", "pathology_confirmed_benign"]),
        "analysis_a_combined_path": im_man["label_source"].isin(["pathology_confirmed_malignant", "pathology_confirmed_benign"]),
        "analysis_b_r1_orig": (im_man["release"] == "r1") & (im_man["label_source"] != "unknown_or_ambiguous"),
        "analysis_b_r2_orig": (im_man["release"] == "r2") & (im_man["label_source"] != "unknown_or_ambiguous"),
        "analysis_b_combined_orig": im_man["label_source"] != "unknown_or_ambiguous",
    }

    imdb_out: Dict[str, Any] = {}
    for skey, mask in subset_masks.items():
        sub = im_man.loc[mask].sort_values("exam_id").reset_index(drop=True)
        ref = im_json["analyses"][skey]
        assert len(sub) == int(ref["n_exams"]), f"{skey}: {len(sub)} != {ref['n_exams']}"
        assert int(sub["outcome_label"].sum()) == int(ref["n_positive"])
        _, ccodes = np.unique(sub["cluster_id"].astype(str).values, return_inverse=True)
        n_cl = int(ccodes.max() + 1)

        s_models: Dict[str, Any] = {}
        for m in EXP3_MODELS_6:
            pred_p = root / f"reports/experiments/exp3/locked_preds/imdb_ffdm_4view/{m}/imdb/{m}_locked_imdb_predictions.csv"
            pdf = pd.read_csv(pred_p)
            merged = sub[["exam_id", "outcome_label"]].merge(pdf[["exam_id", "score", "dismissed_98"]], on="exam_id", how="inner").sort_values("exam_id").reset_index(drop=True)
            assert len(merged) == len(sub)
            res = _bootstrap_binary_metrics(
                y=merged["outcome_label"].values.astype(np.int64),
                scores=merged["score"].values.astype(np.float64),
                dismissed98=merged["dismissed_98"].astype(bool).values,
                cluster_codes=ccodes,
                n_clust=n_cl,
                n_boot=n_boot,
                seed=seed,
            )
            rm = ref["models"][m]
            assert abs(res["auroc"]["point"] - float(rm["auroc"])) < 1e-6, f"IMDB {skey} {m} AUROC mismatch"
            assert abs(res["sens98"]["point"] - float(rm["target_98"]["sensitivity"])) < 1e-6, f"IMDB {skey} {m} Sens mismatch"
            assert abs(res["spec98"]["point"] - float(rm["target_98"]["specificity"])) < 1e-6, f"IMDB {skey} {m} Spec mismatch"
            s_models[m] = res
        imdb_out[skey] = {"n_exams": int(len(sub)), "n_clusters": n_cl, "n_pos": int(sub["outcome_label"].sum()), "n_neg": int((sub["outcome_label"] == 0).sum()), "models": s_models}

    # MIAS
    mi_json = json.loads((root / "reports/experiments/exp3/imdb_mias/mias_eval/exp3_summary.json").read_text(encoding="utf-8"))
    mi_man = pd.read_csv(root / "datasets/exp3_meta/mias_outcome_manifest.csv").sort_values("exam_id").reset_index(drop=True)
    assert len(mi_man) == 161 and int(mi_man["outcome_label"].sum()) == 52
    _, m_ccodes = np.unique(mi_man["cluster_id"].astype(str).values, return_inverse=True)
    m_ncl = int(m_ccodes.max() + 1)

    mias_models: Dict[str, Any] = {}
    for m in EXP3_MODELS_5:
        pred_p = root / f"reports/experiments/exp3/locked_preds/mias/{m}_locked_mias_predictions.csv"
        pdf = pd.read_csv(pred_p)
        merged = mi_man[["exam_id", "outcome_label"]].merge(pdf[["exam_id", "score", "dismissed_98"]], on="exam_id", how="inner").sort_values("exam_id").reset_index(drop=True)
        assert len(merged) == 161
        res = _bootstrap_binary_metrics(
            y=merged["outcome_label"].values.astype(np.int64),
            scores=merged["score"].values.astype(np.float64),
            dismissed98=merged["dismissed_98"].astype(bool).values,
            cluster_codes=m_ccodes,
            n_clust=m_ncl,
            n_boot=n_boot,
            seed=seed,
        )
        rm = mi_json["datasets"]["mias"]["full_cohort_view_agnostic"]["models"][m]
        t98 = rm["target_98"]
        expected_spec = float((t98["n_dismissed"] - t98["missed_cancers"]) / (t98["total_cases"] - t98["total_cancers"]))
        assert abs(res["auroc"]["point"] - float(rm["auroc"])) < 1e-6, f"MIAS {m} AUROC mismatch"
        assert abs(res["sens98"]["point"] - float(t98["triage_recall"])) < 1e-6, f"MIAS {m} Sens mismatch"
        assert abs(res["spec98"]["point"] - expected_spec) < 1e-6, f"MIAS {m} Spec mismatch"
        mias_models[m] = res

    return {"imdb": imdb_out, "mias": {"n_exams": 161, "n_clusters": m_ncl, "n_pos": 52, "n_neg": 109, "models": mias_models}}


def _fmt_ci(block: Dict[str, Any], pct: bool = False) -> str:
    if block.get("unestimable_ci"):
        return f"{block['point']*100:.2f}% (unestimable)" if pct else f"{block['point']:.4f} (unestimable)"
    if block.get("degenerate_zero_fn") or block.get("degenerate_zero_tn"):
        tag = "degen, FN=0" if block.get("degenerate_zero_fn") else "degen, TN=0"
        return f"{block['point']*100:.2f}% ({tag})" if pct else f"{block['point']:.4f} ({tag})"
    if pct:
        return f"{block['point']*100:+.2f} ({block['ci95_low']*100:+.2f}, {block['ci95_high']*100:+.2f})" if block["point"] < 0 or block["ci95_low"] < 0 else f"{block['point']*100:.2f}% ({block['ci95_low']*100:.2f}%, {block['ci95_high']*100:.2f}%)"
    return f"{block['point']:.4f} ({block['ci95_low']:.4f}, {block['ci95_high']:.4f})"


def run_audit(root: Path = ROOT, out_dir: Path | None = None) -> Dict[str, Any]:
    if out_dir is None:
        out_dir = root / "reports/statistics/extended_audit"
    out_dir.mkdir(parents=True, exist_ok=True)

    elig = pd.read_csv(root / "datasets/cohort_splits/nlbs_4view_study_eligibility.csv")
    elig4 = elig[elig["is_4view_eligible"] == True][["StudyInstanceUID", "split_cluster_id"]].drop_duplicates("StudyInstanceUID")
    exam_man = pd.read_csv(root / "datasets/nlbs/exam_manifest.csv")[["StudyInstanceUID", "exam_cancer"]].drop_duplicates("StudyInstanceUID")
    nlbs_meta = elig4.merge(exam_man, on="StudyInstanceUID", how="inner").sort_values("StudyInstanceUID").reset_index(drop=True)
    assert len(nlbs_meta) == 6184 and int(nlbs_meta["exam_cancer"].sum()) == 151
    _, cluster_codes = np.unique(nlbs_meta["split_cluster_id"].values, return_inverse=True)
    n_clust = int(cluster_codes.max() + 1)
    assert n_clust == 5868
    y_nlbs = nlbs_meta["exam_cancer"].values.astype(np.int64)

    rsna_scores: Dict[str, np.ndarray] = {}
    nlbs_scores: Dict[str, np.ndarray] = {}
    ref_pids = None
    y_rsna = None
    for m in MODELS:
        rs = pd.read_csv(root / f"reports/primary/inputs/{m}_rsna.csv").sort_values("patient_id").reset_index(drop=True)
        assert len(rs) == 2382 and int(rs["cancer"].sum()) == 97
        if ref_pids is None:
            ref_pids = rs["patient_id"].values
            y_rsna = rs["cancer"].values.astype(np.int64)
        else:
            assert (rs["patient_id"].values == ref_pids).all()
            assert (rs["cancer"].values.astype(np.int64) == y_rsna).all()
        lp = pd.read_csv(root / f"reports/primary/locked_nlbs/{m}_locked_nlbs_predictions.csv")
        merged = nlbs_meta.merge(lp[["StudyInstanceUID", "score"]], on="StudyInstanceUID", how="inner").sort_values("StudyInstanceUID").reset_index(drop=True)
        assert len(merged) == 6184
        rsna_scores[m] = rs["score"].values.astype(np.float64)
        nlbs_scores[m] = merged["score"].values.astype(np.float64)

    v221_path = root / "reports/statistics/primary_audit/stat_audit_primary.json"
    v221 = json.loads(v221_path.read_text(encoding="utf-8"))

    paired_nested = compute_paired_nested_two_stage_bootstrap(
        rsna_scores_by_model=rsna_scores,
        y_rsna=y_rsna,
        nlbs_scores_by_model=nlbs_scores,
        y_nlbs=y_nlbs,
        cluster_codes=cluster_codes,
        n_clust=n_clust,
        models=MODELS,
        n_boot=N_BOOT,
        seed=SEED,
        target_recall=0.98,
    )
    global_holm = compute_global_30_holm(v221["paired_contrasts_15"], alpha=0.05)
    exp1_paired = compute_exp1_paired_bootstrap(nlbs_meta, cluster_codes, n_clust, root, n_boot=N_BOOT, seed=SEED)
    s7_cis = compute_table_s7_cis(root, n_boot=N_BOOT, seed=SEED)

    out = {
        "schema_version": "triage_statistical_audit_v2_2_8",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "software": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
        "seed": SEED,
        "n_boot": N_BOOT,
        "source_v2_2_1_sha256": sha256_file(v221_path),
        "paired_two_stage_nested_bootstrap": paired_nested,
        "global_30_test_holm_robustness": global_holm,
        "exp1_descriptive_paired_bootstrap": exp1_paired,
        "table_s7_bootstrap_95ci": s7_cis,
    }
    json_path = out_dir / "stat_audit_extended.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")

    # Write compact human-readable markdown summary
    md = [
        "# Extended Statistical Audit (CPU-Only, Read-Only Locked Inputs)",
        "",
        f"- **Generated (UTC):** `{out['generated_at_utc']}`",
        f"- **Seed / Bootstrap:** `seed = {SEED}`, `B = {N_BOOT}`",
        f"- **Output JSON SHA-256:** `{sha256_file(json_path)}`",
        f"- **Source `stat_audit_primary.json` SHA-256:** `{out['source_v2_2_1_sha256']}`",
        "",
        "## 1. Table S10 — Paired Two-Stage Nested Bootstrap (Shared RSNA Patients + NLBS Clusters, N = 6,184)",
        f"Valid replicates: `{paired_nested['n_valid_reps']} / {paired_nested['n_boot_requested']}`.",
        "",
        "| Contrast (A minus B) | ΔSens, pp (Nested 95% CI) | ΔSpec, pp (Nested 95% CI) | ΔDis, pp (Nested 95% CI) |",
        "|---|---|---|---|",
    ]
    for pk, pv in paired_nested["paired_contrasts_15"].items():
        def fp(d): return f"{d['point']*100:+.2f} ({d['ci95_low']*100:+.2f}, {d['ci95_high']*100:+.2f})"
        md.append(f"| `{pk}` | {fp(pv['delta_sens98_nested'])} | {fp(pv['delta_spec98_nested'])} | {fp(pv['delta_dis98_nested'])} |")

    md += [
        "",
        "## 2. Global 30-Test Log-Domain Holm Robustness Check (alpha = 0.05)",
        f"- **Decision flips vs separate 15-pair families:** `{global_holm['decision_flips_vs_separate_15']}`",
        f"- **Sensitivity sig (separate -> global 30):** `{global_holm['n_sensitivity_sig_separate']} -> {global_holm['n_sensitivity_sig_global30']}`",
        f"- **Dismissal sig (separate -> global 30):** `{global_holm['n_dismissal_sig_separate']} -> {global_holm['n_dismissal_sig_global30']}`",
        f"- **Largest global-30 dismissal Holm P:** `{global_holm['largest_global30_dismissal_holm']['pair']}` = `{global_holm['largest_global30_dismissal_holm']['display']}` (`log10 P = {global_holm['largest_global30_dismissal_holm']['log10_p']:.2f}`)",
        "",
        "## 3. Exp 1 Descriptive Paired Cluster-Bootstrap 95% CIs (No Hypothesis Test)",
        "| Contrast (FT minus Pretrained) | ΔAUROC (95% CI) | ΔAUPRC (95% CI) | ΔSens, pp (95% CI) | ΔSpec, pp (95% CI) | ΔDis, pp (95% CI) |",
        "|---|---|---|---|---|---|",
    ]
    for ck, cv in exp1_paired.items():
        def f4(d): return f"{d['point']:+.4f} ({d['ci95_low']:+.4f}, {d['ci95_high']:+.4f})"
        def fpp(d): return f"{d['point']*100:+.2f} ({d['ci95_low']*100:+.2f}, {d['ci95_high']*100:+.2f})"
        md.append(f"| `{ck}` | {f4(cv['delta_auroc'])} | {f4(cv['delta_auprc'])} | {fpp(cv['delta_sens98'])} | {fpp(cv['delta_spec98'])} | {fpp(cv['delta_dis98'])} |")

    md += [
        "",
        "## 4. Table S7 Bootstrap 95% CIs — IMDB (6 Subsets) & MIAS (N = 161)",
        "| Subset | Model | AUROC (95% CI) | AUPRC (95% CI) | Sens @98% (95% CI) | Spec @98% (95% CI) |",
        "|---|---|---|---|---|---|",
    ]
    for sk, sv in s7_cis["imdb"].items():
        for m, mv in sv["models"].items():
            md.append(f"| `{sk}` (N={sv['n_exams']}, {sv['n_pos']}/{sv['n_neg']}) | `{m}` | {_fmt_ci(mv['auroc'])} | {_fmt_ci(mv['auprc'])} | {_fmt_ci(mv['sens98'], True)} | {_fmt_ci(mv['spec98'], True)} |")
    for m, mv in s7_cis["mias"]["models"].items():
        md.append(f"| `mias` (N=161, 52/109) | `{m}` | {_fmt_ci(mv['auroc'])} | {_fmt_ci(mv['auprc'])} | {_fmt_ci(mv['sens98'], True)} | {_fmt_ci(mv['spec98'], True)} |")

    (out_dir / "statistical_audit_extended_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    run_audit()
    print("Completed statistical audit extended cleanly.")
