# Final Evidence Reconciliation Audit (CA1 Project)

**Audit Reference:** AUD-REC-20261125-01  
**Audit Date:** 25 November 2026, 00:42 IST  
**Integration Worktree:** `C:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting-integration`  
**Active Branch:** `integrate-remote-implementation`  
**Base Commit:** `b71200d6ef11d331aa52097e3c155d5b7fc40f2f`  
**Mode:** Read-only reconciliation audit (no baselines, models, predictions, rosters, Git history, or remote branches modified)

---

## Executive Summary & Requirement Verdicts

| Task / Requirement | Verdict | Summary Finding |
| :--- | :---: | :--- |
| **Task 1: 23-Column V1.7 Aggregate Contract** | **PASS** | `evaluation/metrics.csv` (16 $\times$ 23) satisfies the exact 23-column V1.7 contract in `documentation/integration_contract.md`. `outputs/metrics/statistical_tests.csv` (16 $\times$ 18) is the V1.8 DRAFT schema; `outputs/metrics/metrics.csv` (7,368 $\times$ 12) is the supplementary building-level table. |
| **Task 2: Bonferroni Significance Resolution** | **PASS (Discrepancy Found in Prior Reports)** | Independent calculation proves **12 / 16** conditions are significant under Bonferroni ($\alpha = 0.05$, $p_{\text{raw}} < 0.003125$), NOT 14/16. Corrected Autumn 2016 1-day: $p_{\text{raw}} = 0.007833984$, $p_{\text{bonf}} = 0.125343740$. Canonical CSVs match 100%; prior markdown summary table in `reports/final_statistical_discrepancy_resolution.md` had stale/erroneous values (14/16). |
| **Task 3: Empirical Claims Verification** | **CONDITIONAL PASS (1 Claim Refuted)** | 8 of 9 empirical claims are 100% verified (921 eligible pairs, 16 conditions, 16/16 Model B lower median MAE, 16/16 BH-FDR significant, 16/16 CIs excluding zero, 7,368 building rows, 0 duplicate keys, 100% `VALID`). **Refuted claim:** There are **9** roster-only buildings ineligible across all 4 seasons (not 33). |
| **Task 4: Contribution Provenance** | **PASS** | Git history (`9880e14`–`9d927e5` vs `96cde2d`–`b71200d` + uncommitted fix) cleanly separates original Member 2 contributions, Member 1 integration/correction work, and jointly ratified V1.7 baseline. |
| **Task 5: Protocol Governance** | **BLOCKED (Pending Sign-Off)** | Protocol V1.7 remains the sole jointly ratified baseline (`62b5e03f...`). Protocol V1.8 (`58069087...`) remains an **unratified draft** pending Member 2 formal sign-off (`DEC-REC-20261124-01`). |

---

## TASK 1 — Resolution of the 23-Column Aggregate Contract

### 1.1 Source Specifications Inspected
- `documentation/consolidated_experimental_protocol_v1.7.md` (Section 7.1–7.5: Evaluation Metrics, Wilcoxon Signed-Rank Test, Multiplicity Corrections)
- `documentation/integration_contract.md` (Section 3: *Metrics Summary File Contract*, Version 1.7, Ratified by Member 1 and Member 2)

### 1.2 Exact 23 Column Names Required by Ratified V1.7 Contract
Per `documentation/integration_contract.md` Section 3 (`evaluation/metrics.csv`):
1. `season` (string)
2. `history_days` (integer)
3. `target_common_count` (integer)
4. `valid_model_a_count` (integer)
5. `valid_model_b_count` (integer)
6. `paired_count` (integer)
7. `undef_nmae_count` (integer)
8. `model_a_mean_mae` (float)
9. `model_a_median_mae` (float)
10. `model_b_mean_mae` (float)
11. `model_b_median_mae` (float)
12. `model_a_mean_rmse` (float)
13. `model_a_median_rmse` (float)
14. `model_b_mean_rmse` (float)
15. `model_b_median_rmse` (float)
16. `model_a_macro_nmae` (float)
17. `model_b_macro_nmae` (float)
18. `median_paired_diff_mae` (float)
19. `ci_95_lower` (float)
20. `ci_95_upper` (float)
21. `p_raw` (float)
22. `p_bh` (float)
23. `p_bonf` (float)

### 1.3 Artifact Comparison (Rows, Columns, Schemas & Types)

| Artifact Path | Shape | Satisfies 23-Col V1.7 Contract? | Role & Schema Details |
| :--- | :---: | :---: | :--- |
| **`evaluation/metrics.csv`** | **16 rows $\times$ 23 cols** | **YES (100% Exact Match)** | Contains all 16 experimental conditions (4 seasons $\times$ 4 history lengths) with exact V1.7 column names, order, and dtypes (`str`, `int64`, `float64`). Complete with zero nulls. |
| **`outputs/metrics/statistical_tests.csv`** | **16 rows $\times$ 18 cols** | **NO (V1.8 DRAFT Schema)** | Columns: `season` (`str`), `history_days`, `n_target`, `n_model_a`, `n_model_b`, `n_paired`, `n_undef_nmae` (`int64`), `mean_mae_model_a`, `mean_mae_model_b`, `macro_nmae_model_a`, `macro_nmae_model_b`, `median_paired_diff`, `ci_95_low`, `ci_95_high`, `wilcoxon_stat`, `p_raw`, `p_bh`, `p_bonf` (`float64`). Adds `wilcoxon_stat`; omits median MAE and RMSE columns. |
| **`outputs/metrics/metrics.csv`** | **7,368 rows $\times$ 12 cols** | **NO (Supplementary Building-Level)** | Columns: `season`, `forecast_start`, `building_id`, `site_id` (`str`), `history_days` (`int64`), `model` (`str`), `valid_forecast_hours` (`int64`), `mean_actual`, `mae`, `rmse`, `nmae` (`float64`), `metric_status` (`str`). Separate supplementary building-level records (3,684 paired evaluations $\times$ 2 models). |

### 1.4 Completeness & Authority Conclusion
- The 16-condition aggregate metrics in `evaluation/metrics.csv` are **100% complete** and satisfy the ratified V1.7 23-column contract.
- Building-level metrics in `outputs/metrics/metrics.csv` are **separate supplementary records**, not a substitute for the 16-condition aggregate table.

---

## TASK 2 — Bonferroni Significance Resolution

### 2.1 Independent Verification Parameters
- **Family Size:** $M = 16$ conditions (4 seasons $\times$ 4 history lengths)
- **Significance Level:** $\alpha = 0.05$
- **Method:** $p_{\text{bonf}} = \min(1.0, 16 \times p_{\text{raw}})$ (equivalently, $p_{\text{raw}} < 0.05 / 16 = 0.003125$)

### 2.2 Independent Calculation vs. Canonical CSVs
Comparing independent calculation directly against `outputs/metrics/statistical_tests.csv` and `evaluation/metrics.csv`:
- **Maximum Difference (`p_raw`, `p_bh`, `p_bonf`):** `0.000e+00` (Exact bit-for-bit match across both CSVs).
- **Corrected Autumn 2016, 1-day Result:**
  - $W = 6358.0$
  - $p_{\text{raw}} = 0.007833984$
  - $p_{\text{bh}} = 0.009641826$
  - $p_{\text{bonf}} = 0.125343740$ (Non-significant under Bonferroni)
- **Exact Significant Condition Count under Bonferroni:** **12 / 16** (NOT 14/16).

### 2.3 The 4 Non-Significant Conditions under Bonferroni ($p_{\text{bonf}} \ge 0.05$)
1. **Autumn 2016, 1-day:** $p_{\text{raw}} = 0.007833984 \implies p_{\text{bonf}} = \mathbf{0.125343740}$
2. **Autumn 2016, 7-day:** $p_{\text{raw}} = 0.011480559 \implies p_{\text{bonf}} = \mathbf{0.183688941}$
3. **Spring 2017, 1-day:** $p_{\text{raw}} = 0.045666879 \implies p_{\text{bonf}} = \mathbf{0.730670063}$
4. **Spring 2017, 7-day:** $p_{\text{raw}} = 0.009632954 \implies p_{\text{bonf}} = \mathbf{0.154127260}$

### 2.4 Discrepancy Found in Prior Audit Report
- `reports/final_statistical_discrepancy_resolution.md` (Section 3) erroneously reported "14 of 16 conditions achieve statistical significance" and displayed a stale markdown table that did not match `outputs/metrics/statistical_tests.csv`.
- **Canonical CSV status:** Both `outputs/metrics/statistical_tests.csv` and `evaluation/metrics.csv` are mathematically correct and require **no modification**. The prior markdown report requires correction before final submission.

---

## TASK 3 — Empirical Claims Verification

| Claim | Verified Value | Status | Evidence Source |
| :--- | :--- | :---: | :--- |
| **921 eligible season-building pairs** | **921** (`Summer`: 180, `Autumn`: 182, `Winter`: 274, `Spring`: 285) | **VERIFIED** | `artifacts/eligibility/building_eligibility_roster.csv` (`cohort_pass == True`) |
| **16 evaluation conditions** | **16** (4 seasons $\times$ 4 horizons) | **VERIFIED** | `evaluation/metrics.csv` & `outputs/metrics/statistical_tests.csv` |
| **Model B lower median MAE in 16/16 conditions** | **16 / 16** (`model_b_median_mae < model_a_median_mae`) | **VERIFIED** | `evaluation/metrics.csv` |
| **BH-FDR significance in 16/16 conditions** | **16 / 16** ($p_{\text{bh}} < 0.05$; max $p_{\text{bh}} = 0.045667$ in Spring 1d) | **VERIFIED** | `outputs/metrics/statistical_tests.csv` & `evaluation/metrics.csv` |
| **Bootstrap CIs excluding zero in 16/16 conditions** | **16 / 16** (`ci_95_high < 0.0`; max upper bound $= -0.161287$) | **VERIFIED** | `outputs/metrics/statistical_tests.csv` & `evaluation/metrics.csv` |
| **7,368 building-level records** | **7,368** (3,684 paired evaluations $\times$ 2 models) | **VERIFIED** | `outputs/metrics/metrics.csv` |
| **Zero duplicate building-level keys** | **0 duplicates** on `['season', 'history_days', 'model', 'building_id']` | **VERIFIED** | `outputs/metrics/metrics.csv` |
| **All records marked VALID** | **7,368 / 7,368** `metric_status == 'VALID'` | **VERIFIED** | `outputs/metrics/metrics.csv` |
| **33 roster-only buildings ineligible across all 4 seasons** | **REFUTED — Actual count is 9** (315 unique roster buildings $-$ 306 evaluated buildings $= 9$ ineligible across all 4 seasons) | **DISCREPANCY / REFUTED** | `artifacts/eligibility/building_eligibility_roster.csv` & `outputs/metrics/metrics.csv` |

*Detail on the 9 always-ineligible buildings (`cohort_pass == False` in all 4 seasons):*  
`Bobcat_education_Barbra`, `Bobcat_education_Emile`, `Bobcat_education_Rodrick`, `Bobcat_education_Seth`, `Bobcat_public_Angie`, `Bobcat_science_Tammy`, `Bobcat_warehouse_Charlie`, `Bull_assembly_Newton`, `Bull_office_Mai`. (Pass distribution across 315 buildings: 0 seasons = 9, 1 season = 8, 2 seasons = 131, 3 seasons = 17, 4 seasons = 150).

---

## TASK 4 — Contribution Provenance

Classified strictly from Git commit history on branch `integrate-remote-implementation`:

1. **Original Member 2 Contributions (Commits `9880e14` through `9d927e5`, Nov 13–17, 2026):**
   - `documentation/member2_protocol_signoff.md`, `documentation/evaluation_specification.md`, `documentation/integration_contract.md`, `requirements.txt` (`9880e14`, `e347d96`).
   - Initial evaluation engine `evaluation/evaluator.py`, `evaluation/verify_roster.py`, `dashboard/app.py`, `tests/test_evaluator.py` (`d9fa8a3`).
   - Model implementations `src/models/model_a.py`, `src/models/model_b.py`, `src/data/loader.py`, `src/pipeline.py`, `tests/test_models.py` (`ae9752a`).
   - README V1.7 update (`3146117`), zero-dependency fallback architecture & `run_mock_pipeline.py` (`4d63d11`), BH test fix (`4e47020`), `.gitignore` cleanups (`4cf5d54`, `9d927e5`).
2. **Subsequent Integration Changes by Member 1 (`kashish`, Commits `96cde2d`–`b71200d` + uncommitted local fixes, Nov 22–25, 2026):**
   - Protocol V1.8 DRAFT, dataset/model audits, and project handover documentation under `project_handover/` (`96cde2d`).
   - Integration merge (`7e5951b`).
   - Alignment of `src/pipeline.py`, `src/data/loader.py`, `evaluation/evaluator.py`, `evaluation/verify_roster.py`, and `tests/test_v18_contract.py` with V1.8 DRAFT, plus full experiment execution generating `artifacts/eligibility/building_eligibility_roster.csv`, `outputs/metrics/metrics.csv`, `outputs/metrics/statistical_tests.csv`, and `evaluation/metrics.csv` (`0efd557`).
   - Paired difference sign-convention regression test (`b71200d`).
   - Uncommitted local fixes: removal of duplicate-accumulation bug in `evaluation/evaluator.py`, regeneration of `outputs/metrics/statistical_tests.csv` and `evaluation/metrics.csv`, exact-zero & accumulation regression tests in `tests/test_v18_contract.py`, and audit reports under `reports/`.
3. **Jointly Approved Decisions:**
   - **Protocol V1.7** (`documentation/consolidated_experimental_protocol_v1.7.md`, SHA-256: `62b5e03fc10cfcdf771709abfb7dd91505ef51c26a6eead2055c64aa391fc929`) and **Integration Contract V1.7** (`documentation/integration_contract.md`), signed off in `documentation/member2_protocol_signoff.md` (`e347d96`).
4. **Unresolved Ownership / Provenance:**
   - All V1.8 alignment edits (`0efd557`, `b71200d`, and uncommitted evaluator fix) were performed by Member 1 under controlled completion (`project_handover/05_project_status/member_2_unresponsive_controlled_completion_record.md`) and await Member 2's read-only comparison via `member2_comparison_package`.

---

## TASK 5 — Protocol Governance Status

- **Authoritative Ratified Baseline:** **Protocol V1.7** (`documentation/consolidated_experimental_protocol_v1.7.md`, SHA-256: `62b5e03fc10cfcdf771709abfb7dd91505ef51c26a6eead2055c64aa391fc929`).
- **Unratified Draft:** **Protocol V1.8 DRAFT** (`project_handover/01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md`, SHA-256: `58069087d4d1e351589574f49725410c0301bcd137c572b5c5f5fe07c37f9641`).
- **Status:** V1.8 remains **UNRATIFIED / PENDING** formal joint approval and checksum sign-off by Member 2 (`DEC-REC-20261124-01`).

---

## Artifact Authority Recommendations & Outstanding Blockers

### Artifact Authority Recommendations
1. **Ratified V1.7 Aggregate Table:** `evaluation/metrics.csv` (16 $\times$ 23) is the authoritative 23-column V1.7 summary artifact.
2. **V1.8 DRAFT Statistical Table:** `outputs/metrics/statistical_tests.csv` (16 $\times$ 18) is the authoritative V1.8-aligned statistical summary (including `wilcoxon_stat`).
3. **Supplementary Building-Level Metrics:** `outputs/metrics/metrics.csv` (7,368 $\times$ 12) is the authoritative supplementary building-level table.
4. **Eligibility Roster:** `artifacts/eligibility/building_eligibility_roster.csv` (1,260 $\times$ 18) is the authoritative roster.

### Outstanding Blockers Before Final Research Report / Viva Update
1. **Stale Summary Table & Bonferroni Count in Prior Audit Report:** `reports/final_statistical_discrepancy_resolution.md` (and `reports/final_submission_readiness_checklist.md`) must be corrected to state **12 / 16** Bonferroni-significant conditions (not 14/16) and replace the stale Section 3 table with the exact values from `outputs/metrics/statistical_tests.csv`.
2. **Refuted Roster-Only Count:** Any text claiming "33 roster-only buildings ineligible across all four seasons" must be corrected to **9** roster-only buildings (315 total $-$ 306 evaluated $= 9$).
3. **Member 2 Sign-Off Pending:** Protocol V1.8 remains unratified until Member 2 completes his read-only comparison and approves V1.8 (`58069087...`).
4. **Pre-Experiment Viva Guides:** `project_handover/06_viva_preparation/` still contains pre-execution mock placeholders and has not yet been updated with the reconciled empirical findings.
