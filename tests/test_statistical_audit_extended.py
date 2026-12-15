"""Unit tests for Extended Statistical Audit (paired nested bootstrap, global 30 Holm, S7 guards)."""

import math
import numpy as np

from scripts.run_statistical_audit_primary import holm_bonferroni_log10
from scripts.run_statistical_audit_extended import (
    _bootstrap_binary_metrics,
    _weighted_auprc_fast,
    compute_global_30_holm,
    compute_paired_nested_two_stage_bootstrap,
)


def test_paired_nested_bootstrap_excludes_nlbs_labels_from_thresholds():
    rng = np.random.default_rng(7)
    y_rsna = np.array([1] * 25 + [0] * 75, dtype=np.int64)
    rsna = {
        "m1": np.clip(rng.normal(0.7, 0.15, size=100) * y_rsna + rng.normal(0.2, 0.1, size=100) * (1 - y_rsna), 0, 1),
        "m2": np.clip(rng.normal(0.6, 0.15, size=100) * y_rsna + rng.normal(0.3, 0.1, size=100) * (1 - y_rsna), 0, 1),
    }
    nlbs = {
        "m1": rng.uniform(0, 1, size=80),
        "m2": rng.uniform(0, 1, size=80),
    }
    clusters = np.repeat(np.arange(40), 2)
    y_nlbs_a = np.array([1] * 20 + [0] * 60, dtype=np.int64)
    y_nlbs_b = np.array([0] * 60 + [1] * 20, dtype=np.int64)

    out_a = compute_paired_nested_two_stage_bootstrap(
        rsna, y_rsna, nlbs, y_nlbs_a, clusters, 40, models=("m1", "m2"), n_boot=120, seed=42
    )
    out_b = compute_paired_nested_two_stage_bootstrap(
        rsna, y_rsna, nlbs, y_nlbs_b, clusters, 40, models=("m1", "m2"), n_boot=120, seed=42
    )
    for m in ("m1", "m2"):
        assert out_a["single_models"][m]["tau"] == out_b["single_models"][m]["tau"]
    assert out_a["n_valid_reps"] == 120
    assert "m1_minus_m2" in out_a["paired_contrasts_15"]


def test_paired_nested_bootstrap_preserves_zero_difference_for_identical_models():
    rng = np.random.default_rng(11)
    y_rsna = np.array([1] * 30 + [0] * 70, dtype=np.int64)
    s_r = rng.uniform(0, 1, size=100)
    s_n = rng.uniform(0, 1, size=60)
    y_n = np.array([1] * 15 + [0] * 45, dtype=np.int64)
    cl = np.arange(60)
    out = compute_paired_nested_two_stage_bootstrap(
        {"a": s_r, "b": s_r.copy()}, y_rsna, {"a": s_n, "b": s_n.copy()}, y_n, cl, 60,
        models=("a", "b"), n_boot=100, seed=42,
    )
    p = out["paired_contrasts_15"]["a_minus_b"]
    for k in ("delta_sens98_nested", "delta_spec98_nested", "delta_dis98_nested"):
        assert p[k]["point"] == 0.0
        assert p[k]["ci95_low"] == 0.0
        assert p[k]["ci95_high"] == 0.0


def test_global_30_holm_exact_math_and_monotonicity():
    raw_sens = [1e-4 if i < 2 else 0.02 for i in range(15)]
    raw_dis = [1e-20 if i < 14 else 1e-18 for i in range(15)]
    sep_s = [10 ** x for x in holm_bonferroni_log10([math.log10(v) for v in raw_sens])]
    sep_d = holm_bonferroni_log10([math.log10(v) for v in raw_dis])
    fake = {}
    for i in range(15):
        fake[f"p{i}"] = {
            "cancer_retention_cluster_test": {
                "p_cluster_perm_raw": raw_sens[i],
                "p_cluster_perm_holm": sep_s[i],
            },
            "overall_dismissal_cluster_test": {
                "log10_p_cluster_z_raw": math.log10(raw_dis[i]),
                "log10_p_cluster_z_holm": sep_d[i],
                "p_cluster_z_holm_display": f"{10**sep_d[i]:.2e}",
            },
        }
    g = compute_global_30_holm(fake, alpha=0.05)
    assert g["n_tests_pooled"] == 30
    assert g["n_dismissal_sig_global30"] == 15
    # Smallest sensitivity P = 1e-4 gets multiplier 15 (after 15 dismissal Ps? rank 15 -> m-r = 15) => 1.5e-3
    assert math.isclose(g["largest_global30_dismissal_holm"]["log10_p"], math.log10(1e-18 * 16), rel_tol=1e-9)
    assert g["n_sensitivity_sig_global30"] == 2
    assert g["decision_flips_vs_separate_15"] == 0


def test_single_negative_suppresses_auroc_and_auprc_ci():
    y = np.array([1] * 10 + [0], dtype=np.int64)
    scores = np.linspace(0.9, 0.1, 11)
    dis = scores < 0.15
    cl = np.arange(11)
    res = _bootstrap_binary_metrics(y, scores, dis, cl, 11, n_boot=50, seed=42)
    assert res["auroc"]["unestimable_ci"] is True
    assert res["auprc"]["unestimable_ci"] is True
    assert res["spec98"]["unestimable_ci"] is True
    assert res["sens98"]["degenerate_zero_fn"] is True


def test_weighted_auprc_handles_zero_weights_and_ties():
    from sklearn.metrics import average_precision_score

    y = np.array([1, 0, 1, 0, 0, 1], dtype=np.int64)
    s = np.array([0.9, 0.9, 0.5, 0.5, 0.5, 0.2], dtype=np.float64)
    w = np.array([0, 0, 2, 1, 0, 3], dtype=np.int64)
    y_rep = np.repeat(y, w)
    s_rep = np.repeat(s, w)
    fast = _weighted_auprc_fast(y, s, w)
    ref = float(average_precision_score(y_rep, s_rep))
    assert math.isfinite(fast)
    assert math.isclose(fast, ref, rel_tol=1e-12, abs_tol=1e-12)
