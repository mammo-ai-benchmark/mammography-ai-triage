"""Post-hoc exploratory CPU-only analysis: NLBS Normal (N=4,557) vs False-Positive Recall (N=1,476) dismissal.

Uses ONLY existing locked predictions and frozen RSNA val_calib thresholds (zero threshold changes,
zero model selection, zero GPU). Resamples split_cluster_id (B=2,000, seed=42).
IMPORTANT: False-positive recalls are cleared by biopsy or additional diagnostic imaging/workup;
do NOT describe all 1,476 recalls as pathologically benign.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Dict, Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MODELS = (
    "ce_b5",
    "trust_b5",
    "dinov2_rsna",
    "resnet50_rsna",
    "gmic_pretrained",
    "nyu_fourview_pretrained",
)
N_BOOT = 2000
SEED = 42


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run() -> Dict[str, Any]:
    elig = pd.read_csv(ROOT / "datasets/cohort_splits/nlbs_4view_study_eligibility.csv")
    elig4 = elig[elig["is_4view_eligible"] == True][["StudyInstanceUID", "split_cluster_id"]].drop_duplicates("StudyInstanceUID")
    exam_man = pd.read_csv(ROOT / "datasets/nlbs/exam_manifest.csv")[["StudyInstanceUID", "cohort_group", "exam_cancer"]].drop_duplicates("StudyInstanceUID")
    meta = elig4.merge(exam_man, on="StudyInstanceUID", how="inner").sort_values("StudyInstanceUID").reset_index(drop=True)
    assert len(meta) == 6184
    assert int((meta["cohort_group"] == "normal").sum()) == 4557
    assert int((meta["cohort_group"] == "False Positive").sum()) == 1476
    assert int((meta["cohort_group"] == "abnormal").sum()) == 151

    norm_mask = (meta["cohort_group"] == "normal").values
    fp_mask = (meta["cohort_group"] == "False Positive").values
    _, cluster_codes = np.unique(meta["split_cluster_id"].values, return_inverse=True)
    n_clust = int(cluster_codes.max() + 1)
    assert n_clust == 5868

    rng = np.random.default_rng(SEED)
    shared_w = np.vstack([np.bincount(rng.integers(0, n_clust, size=n_clust), minlength=n_clust) for _ in range(N_BOOT)])

    summary = json.loads((ROOT / "reports/primary/six_model_summary.json").read_text(encoding="utf-8"))
    results: Dict[str, Any] = {}
    for m in MODELS:
        lp_path = ROOT / f"reports/primary/locked_nlbs/{m}_locked_nlbs_predictions.csv"
        lp = pd.read_csv(lp_path)
        merged = meta.merge(lp[["StudyInstanceUID", "score"]], on="StudyInstanceUID", how="inner").sort_values("StudyInstanceUID").reset_index(drop=True)
        assert len(merged) == 6184
        scores = merged["score"].values.astype(np.float64)
        results[m] = {}
        for label, thr_key in (("target_98", "target_98"), ("target_95", "target_95")):
            tau = float(summary["rsna_source_eval"][m]["full_val_calib_thresholds"][thr_key])
            dis = scores < tau
            # Sanity check total TN against published summary
            tn_obs = int((dis & (norm_mask | fp_mask)).sum())
            ref_tn = int(summary["nlbs_common_4view_primary"]["models"][m][thr_key]["n_dismissed"] - summary["nlbs_common_4view_primary"]["models"][m][thr_key]["missed_cancers"])
            assert tn_obs == ref_tn, f"{m} {label}: {tn_obs} != {ref_tn}"

            n_dis_norm = int((dis & norm_mask).sum())
            n_dis_fp = int((dis & fp_mask).sum())
            pt_norm = float(n_dis_norm / 4557)
            pt_fp = float(n_dis_fp / 1476)
            pt_diff = pt_norm - pt_fp

            b_norm = np.empty(N_BOOT)
            b_fp = np.empty(N_BOOT)
            for b in range(N_BOOT):
                w = shared_w[b][cluster_codes]
                b_norm[b] = w[dis & norm_mask].sum() / w[norm_mask].sum()
                b_fp[b] = w[dis & fp_mask].sum() / w[fp_mask].sum()
            b_diff = b_norm - b_fp
            results[m][label] = {
                "tau": tau,
                "normal": {
                    "n_total": 4557,
                    "n_dismissed": n_dis_norm,
                    "n_retained": 4557 - n_dis_norm,
                    "dismissal_rate": pt_norm,
                    "retained_rate": 1.0 - pt_norm,
                    "ci95_low": float(np.percentile(b_norm, 2.5)),
                    "ci95_high": float(np.percentile(b_norm, 97.5)),
                },
                "false_positive_recall": {
                    "n_total": 1476,
                    "n_dismissed": n_dis_fp,
                    "n_retained": 1476 - n_dis_fp,
                    "dismissal_rate": pt_fp,
                    "retained_rate": 1.0 - pt_fp,
                    "ci95_low": float(np.percentile(b_fp, 2.5)),
                    "ci95_high": float(np.percentile(b_fp, 97.5)),
                },
                "normal_minus_fp_recall_pp": {
                    "point": pt_diff * 100.0,
                    "ci95_low": float(np.percentile(b_diff, 2.5) * 100.0),
                    "ci95_high": float(np.percentile(b_diff, 97.5) * 100.0),
                },
            }

    out_dir = ROOT / "reports/statistics/extended_audit"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = {
        "schema_version": "triage_nlbs_normal_vs_fp_recall_v2_2_8",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "analysis_role": "post_hoc_exploratory_locked_predictions_only",
        "seed": SEED,
        "n_boot": N_BOOT,
        "n_clusters_total": n_clust,
        "models": results,
    }
    jp = out_dir / "nlbs_normal_vs_fp_recall.json"
    jp.write_text(json.dumps(out, indent=2), encoding="utf-8")

    md = [
        "# Post-Hoc Exploratory NLBS Noncancer Stratification: Normal (N=4,557) vs False-Positive Recall (N=1,476)",
        "",
        f"- **Generated (UTC):** `{out['generated_at_utc']}` | **Seed:** `{SEED}` | **Bootstrap:** `B={N_BOOT}` (`split_cluster_id`)",
        f"- **JSON SHA-256:** `{sha256_file(jp)}`",
        "",
        "| Threshold | Model | Normal Dismissed (n/4,557; 95% CI) | Normal Retained | FP Recall Dismissed (n/1,476; 95% CI) | FP Recall Retained | Normal minus FP Recall, pp (95% CI) |",
        "|---|---|---|---:|---|---:|---|",
    ]
    for thr in ("target_98", "target_95"):
        lbl = "98%" if thr == "target_98" else "95%"
        for m in MODELS:
            r = results[m][thr]
            rn, rf, rd = r["normal"], r["false_positive_recall"], r["normal_minus_fp_recall_pp"]
            md.append(
                f"| {lbl} | `{m}` | {rn['dismissal_rate']*100:.2f}% ({rn['n_dismissed']}/4,557; {rn['ci95_low']*100:.2f}–{rn['ci95_high']*100:.2f}%) | {rn['retained_rate']*100:.2f}% | "
                f"{rf['dismissal_rate']*100:.2f}% ({rf['n_dismissed']}/1,476; {rf['ci95_low']*100:.2f}–{rf['ci95_high']*100:.2f}%) | {rf['retained_rate']*100:.2f}% | "
                f"{rd['point']:+.2f} ({rd['ci95_low']:+.2f}, {rd['ci95_high']:+.2f}) |"
            )
    (out_dir / "nlbs_normal_vs_fp_recall.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    return out


if __name__ == "__main__":
    run()
