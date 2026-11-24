# Final Submission Package Inventory & Hygiene Verification

**Document Reference:** INV-PKG-20261125-01  
**Date:** 25 November 2026, 00:32 IST  
**Repository Worktree:** `cold-start-energy-forecasting-integration`  
**Active Branch:** `integrate-remote-implementation`  
**Base Commit:** `b71200d6ef11d331aa52097e3c155d5b7fc40f2f`  
**Governance Status:** Protocol V1.7 Frozen Invariant; Protocol V1.8 **PENDING** Member 2 Sign-Off (`DEC-REC-20261124-01`)

---

## 1. Hygiene Audit of `evaluation/metrics.csv`

- **Inspection:** Inspected `git diff evaluation/metrics.csv` and `git log -n 3 -- evaluation/metrics.csv`.
- **Classification:** `evaluation/metrics.csv` is **NOT** a disposable test artifact. It is the committed legacy 16-condition summary table (`METRICS_COLUMNS`) originally introduced in commit `0efd557` and updated by `evaluation/evaluator.py` (when regenerating `outputs/metrics/statistical_tests.csv`) so its Autumn 2016 1-day `p_raw`, `p_bh`, and `p_bonf` values (`0.007833984`, `0.009641826`, `0.125343740`) remain 100% consistent with the corrected `outputs/metrics/statistical_tests.csv`.
- **Action Taken:** Preserved in its corrected state (not restored).

---

## 2. Final Verification Status

- **Complete Test Suite:** `python -m unittest discover -s tests -v`  
  **Result:** **46 / 46 tests PASSED in 4.688s** (0 failures, 0 errors).
- **Independent 256-Metric Verification:** **256 / 256 exact matches ($< 10^{-10}$)** against `outputs/metrics/statistical_tests.csv`.
- **Remote Safety:** No commits, merges, resets, or pushes executed; remote branches untouched.

---

## 3. Canonical Artifact & Protocol Checksums

| Category | File Path | Rows / Cols | SHA-256 Checksum | Status |
| :--- | :--- | :---: | :--- | :---: |
| **Eligibility Roster** | `artifacts/eligibility/building_eligibility_roster.csv` | 1,260 $\times$ 18 | `c7973e676281901304b6156071e085ce05ec750c1626940781faff1aa535d1ec` | Canonical (Unmodified) |
| **Hourly Predictions** | `outputs/predictions/predictions.csv` | 1,237,824 $\times$ 9 | `aa1cee65931cd7260b44e672a20cf85cdf3a4918a1a5800933d72c9d831e13d4` | Canonical (Unmodified) |
| **Building Metrics** | `outputs/metrics/metrics.csv` | 7,368 $\times$ 12 | `8cdc26866874685152d49fd6f782e2f7a8bde62f8c0e62d5056ec44d7c7fad47` | Canonical (Unmodified) |
| **Statistical Tests (Canonical)** | `outputs/metrics/statistical_tests.csv` | 16 $\times$ 18 | `a5aaf6d14d155f6b4d48b963d433207cfa1dcfcf17d5eb27078b02a40c402e45` | Canonical Corrected |
| **Statistical Tests (Pre-Fix)** | `outputs/metrics/statistical_tests_backup_pre_fix_20261124_235539.csv` | 16 $\times$ 18 | `22372ccf7a38008a1d3b42fc5f3f230e58db91bbc82ecc33c5cd5b7859c7b5f5` | Historical Backup |
| **Legacy Condition Metrics** | `evaluation/metrics.csv` | 16 $\times$ 23 | `586be7b8a155ae4189b31642cbcb805318727bb00de79c1379789df86b71adda` | Corrected Legacy Summary |
| **Protocol V1.7** | `documentation/consolidated_experimental_protocol_v1.7.md` | — | `62b5e03fc10cfcdf771709abfb7dd91505ef51c26a6eead2055c64aa391fc929` | Frozen Invariant |
| **Protocol V1.8 DRAFT** | `project_handover/01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md` | — | `58069087d4d1e351589574f49725410c0301bcd137c572b5c5f5fe07c37f9641` | **PENDING Approval** |

---

## 4. Complete Submission Package Inventory

### 4.1 Core Source Code & Pipeline
- `src/pipeline.py` — Main experimental orchestrator (16 conditions).
- `src/data_loader.py` — BDG2 ingestion, site partitioning, and eligibility roster builder.
- `src/models/model_a.py` — Seasonal/Site baseline (Model A).
- `src/models/model_b.py` — Top-5 donor-template cold-start forecaster (Model B).
- `evaluation/evaluator.py` — Corrected evaluator (single-accumulation fix in lines 458–468).
- `evaluation/verify_roster.py` — Roster schema and integrity verifier.

### 4.2 Regression & Verification Test Suite (`tests/`)
- `tests/test_loader.py` — Dataset partitioning, site inventories, and cohort eligibility tests.
- `tests/test_models.py` — Model A & Model B algorithmic unit tests.
- `tests/test_evaluator.py` — Metric, bootstrap CI, Wilcoxon, and multiplicity unit tests.
- `tests/test_v18_contract.py` — Protocol V1.8 schema contracts, paired difference sign convention, exact-zero Wilcoxon handling, and single-accumulation regression tests.

### 4.3 Canonical Experimental Artifacts (`artifacts/` & `outputs/`)
- `artifacts/eligibility/building_eligibility_roster.csv` — 1,260-row electricity-filtered roster.
- `outputs/predictions/predictions.csv` — 1,237,824 hourly actual/predicted records.
- `outputs/metrics/metrics.csv` — 7,368 building-level metric rows (12 columns).
- `outputs/metrics/statistical_tests.csv` — 16 condition-level statistical inference rows (18 columns, corrected).
- `outputs/metrics/statistical_tests_backup_pre_fix_20261124_235539.csv` — Historical pre-fix backup.
- `evaluation/metrics.csv` — Corrected legacy 16-condition summary table.

### 4.4 Protocols, Audit Reports & Governance Records
- `documentation/consolidated_experimental_protocol_v1.7.md` — Frozen canonical baseline.
- `project_handover/01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md` — Unratified review candidate (pending Member 2 sign-off).
- `reports/final_statistical_discrepancy_resolution.md` — Complete 256-metric verification and empirical results report (uses corrected values, no mock data).
- `reports/final_submission_readiness_checklist.md` — Five-gate readiness certificate.
- `reports/final_submission_freeze_audit.md` — Independent freeze audit report.
- `reports/final_submission_package_inventory.md` — This submission package inventory.
- `reports/final_forensic_audit_20261124.md` — Pre-fix forensic audit record.
- `reports/independent_recomputation_comparison.csv` — 256-row independent comparison output.

---

## 5. Verification of Empirical Reporting & Remaining Blockers

1. **Empirical Results vs. Mock Values:**
   - All final audit and statistical reports in `reports/` use the **corrected empirical results** from `outputs/metrics/statistical_tests.csv` (e.g., Autumn 2016 1d $W=6358.0$, $p_{\text{raw}}=0.007834$, $p_{\text{bh}}=0.009642$, $p_{\text{bonf}}=0.125344$; descriptive BDG2 win-rate 65.74% across 3,684 evaluations).
   - *Note on Legacy Viva Guides:* Pre-experiment handover documents in `project_handover/06_viva_preparation/` (authored 22 Nov 2026) contain pre-execution mock placeholders and should not be used for final empirical reporting; any slide deck or presentation must cite `reports/final_statistical_discrepancy_resolution.md` and `outputs/metrics/statistical_tests.csv`.
2. **Remaining Governance Blocker:**
   - **Member 2 Sign-Off Pending:** Formal joint ratification of Protocol V1.8 remains pending per `DEC-REC-20261124-01`.
