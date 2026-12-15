# Provenance & Archival Traceability

## 1. Upstream Experimental Revisions
The experimental training, calibration, prediction locking, and statistical audit pipelines documented in the manuscript originate from two immutable development commits preserved in the authors' private archival repository:

1. **Primary Pipeline & Initial Cluster-Aware Statistical Audit:**
   - Upstream archival SHA: `f85284802d82e756c10f8516c9a00c664d211e81`
   - Covers: Primary six-model evaluation, Experiments 1–3, target-label quarantine & SHA-256 prediction locking, and the primary log-domain cluster statistical audit (`scripts/run_statistical_audit_primary.py` -> `reports/statistics/primary_audit/stat_audit_primary.json`).
2. **Extended Statistical Scripts (Nested Bootstrap, Global Holm & Normal-vs-Recall Stratification):**
   - Upstream archival SHA: `1e61f44cc3f0918ae1a324929873f1c50b310794`
   - Covers: Paired two-stage nested bootstrap, pooled 30-test global Holm check, Exp 1 paired CIs, IMDB/MIAS CIs (`scripts/run_statistical_audit_extended.py`), and post-hoc exploratory NLBS normal vs false-positive recall stratification (`scripts/run_nlbs_normal_vs_fp_recall.py`).

## 2. Scientific Invariance & RSNA Manuscript Alignment
This standalone repository (`https://github.com/mammo-ai-benchmark/mammography-ai-triage`) was assembled directly from those verified revisions and synchronized with the final RSNA *Radiology: Artificial Intelligence* Original Research submission package (`Abstract: 246` words, `Main text: 2,789` words, `35` references, `4` main tables, `6` main figures, `11` supplementary tables, `6` supplementary figures, `all_checks_passed: true`) with:
- **Zero changes** to locked aggregate numerical outputs, statistical estimates, confidence intervals, P values, or figure source metrics.
- Removal of non-redistributable dataset manifests, per-examination prediction CSVs, raw imaging/checkpoint binaries, internal development logs, and machine-specific Windows paths (replaced with repository-relative `Path(__file__).resolve().parents[1]`).
- Removal of private cloud profile identifiers from shared scripts and documentation.

## 3. Verified Output Checksums (Aggregate Reports)
- `reports/statistics/primary_audit/stat_audit_primary.json`: `sha256: fbb07c2b6a20e3b4ff806e63b187ce051625ff5d53f1c50e77dd8ecbe4de3725`
- `reports/statistics/extended_audit/stat_audit_extended.json`: `sha256: ac12a3a77d9b2eb289e0392b51067571a36d824a5dc4d728dbb77c74053fa976`
- `reports/statistics/extended_audit/nlbs_normal_vs_fp_recall.json`: `sha256: b6f7adf789506299b246e2ecf50f58a441866b3e53c841d2edd33248e2943bcf`
- `reports/primary/six_model_summary.json`: `sha256: 94fa41cf54c5c11dccc5859b366319e2a3570b1665be4ed2cf3c83f6ff0743ae`
- `reports/experiments/exp2/exp2_summary.json`: `sha256: 86d905e0b6767e5538d62415eae31eb82e551f70c85bddd43ab53c5752cae46c`
- `reports/experiments/exp3/exp3_summary.json`: `sha256: d56009063fb7c21fb8bf2dbd9800e5917d29801a5b450d4e78000aea8e1e7920`
