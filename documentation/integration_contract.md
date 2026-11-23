# Member 1 and Member 2 Integration Contract

**Document Version:** 1.7 (Aligned with Consolidated Experimental Protocol Version 1.7)  
**Status:** Ratified by Member 1 and Member 2  
**Implementation Authorization:** Unhalted / Authorized  

---

## 1. Overview & Operational Responsibilities

- **Member 1 Ownership:** Model forecasting pipelines (Model A global-average diurnal baseline and Model B similarity-based kNN transfer), donor candidate filtering, and prediction artifact generation.
- **Member 2 Ownership:** Independent evaluation pipeline, metrics calculation, non-parametric statistical testing, multiple-comparisons corrections, interactive dashboard, and validation reporting.

---

## 2. Prediction File Contract

- **Path:** `evaluation/predictions.csv`
- **Granularity:** Hourly prediction records for every valid target building across each evaluated season, model, and calibration history length.
- **Schema:**
  1. `season` (string): Season label (`Summer 2016`, `Autumn 2016`, `Winter 2017`, `Spring 2017`).
  2. `forecast_start` (string): ISO timestamp of forecast origin (`YYYY-MM-DD 00:00:00`).
  3. `building_id` (string): Target building identifier (e.g., `Panther_education_Austin`).
  4. `site_id` (string): Target site campus (`Bull`, `Panther`, `Robin`, `Bobcat`).
  5. `history_days` (integer): Calibration window in days (`1`, `3`, `7`, `14`).
  6. `model` (string): Model identifier (`Model A`, `Model B`).
  7. `timestamp` (string): Forecast hour timestamp in raw native format (`YYYY-MM-DD HH:00:00`).
  8. `actual` (float): Observed ground-truth electricity consumption (kWh) or NaN if missing.
  9. `predicted` (float): Model forecast electricity consumption (kWh).

---

## 3. Metrics Summary File Contract

- **Path:** `evaluation/metrics.csv`
- **Granularity:** One summary row per experimental condition (4 seasons $\times$ 4 history lengths = 16 rows).
- **Mandatory Reporting Schema:**
  1. `season` (string): Season label.
  2. `history_days` (integer): Calibration length (1, 3, 7, 14).
  3. `target_common_count` (integer): Common target cohort count $N_{\text{target}}$ (180, 182, 274, 285).
  4. `valid_model_a_count` (integer): Target count with valid Model A forecast ($N_{\text{Model A}}$).
  5. `valid_model_b_count` (integer): Target count with valid Model B forecast ($N_{\text{Model B}}$).
  6. `paired_count` (integer): Actual paired cohort count $N_{\text{paired}} = |S_{\text{paired}}|$.
  7. `undef_nmae_count` (integer): Count of paired buildings with $\bar{y}_b \le 0$ ($N_{\text{undef, nMAE}}$).
  8. `model_a_mean_mae` (float): Comparative mean MAE for Model A evaluated on $S_{\text{paired}}$.
  9. `model_a_median_mae` (float): Comparative median MAE for Model A evaluated on $S_{\text{paired}}$.
  10. `model_b_mean_mae` (float): Comparative mean MAE for Model B evaluated on $S_{\text{paired}}$.
  11. `model_b_median_mae` (float): Comparative median MAE for Model B evaluated on $S_{\text{paired}}$.
  12. `model_a_mean_rmse` (float): Comparative mean RMSE for Model A evaluated on $S_{\text{paired}}$.
  13. `model_a_median_rmse` (float): Comparative median RMSE for Model A evaluated on $S_{\text{paired}}$.
  14. `model_b_mean_rmse` (float): Comparative mean RMSE for Model B evaluated on $S_{\text{paired}}$.
  15. `model_b_median_rmse` (float): Comparative median RMSE for Model B evaluated on $S_{\text{paired}}$.
  16. `model_a_macro_nmae` (float): Comparative macro-nMAE for Model A on $S_{\text{valid, nMAE}}$.
  17. `model_b_macro_nmae` (float): Comparative macro-nMAE for Model B on $S_{\text{valid, nMAE}}$.
  18. `median_paired_diff_mae` (float): Sample median of building-level paired differences $\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$.
  19. `ci_95_lower` (float): 2.5th percentile of 1,000 building bootstrap replicate medians.
  20. `ci_95_upper` (float): 97.5th percentile of 1,000 building bootstrap replicate medians.
  21. `p_raw` (float): Two-sided Wilcoxon signed-rank $p$-value (`scipy.stats.wilcoxon(..., method='approx')`), or NaN if $N_{\text{paired}} = 0$.
  22. `p_bh` (float): Benjamini-Hochberg FDR-adjusted $p$-value across the fixed 16-test family.
  23. `p_bonf` (float): Bonferroni-adjusted $p$-value ($\min(1.0, 16 \times p_{\text{raw}})$).

---

## 4. Models and Forecast Constraints

- **Forecast Horizon:** Exactly 168 hours (Monday 00:00 to Sunday 23:00).
- **Model A (Baseline):** Unweighted global diurnal shape from 15 donor campuses, scaled by target building calibration mean.
- **Model B (Transfer):** Multi-attribute $k\text{NN}$ transfer ($k=5$) using composite distance $0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$ with strict $\ge 50\%$ pairwise overlap gate.
- **Deterministic Top-5 Tie-Breaking (Option B):** Strict IEEE 754 64-bit float total order on `(Distance, Usage Mismatch, building_id)`.
- **Fewer-Than-Five Rule:** If $< 5$ eligible donors survive, Model B cannot forecast the target building; silent reduction of $k$ is prohibited.

---

## 5. Integration and Execution Rules

1. **Strict Holdout Split:** Donor and target buildings reside in disjoint campuses. Under no circumstance may donor buildings originate from target sites (Bull, Panther, Robin, Bobcat).
2. **Identical Masking:** Evaluated timestamps for Model A and Model B must match ground-truth availability identically.
3. **No Synthetic Records:** Output prediction files must contain only actual empirical model outputs.
4. **Column Integrity:** Agreed column names, casing, and types cannot be modified unilaterally.
5. **Separation of Concerns:** Model prediction generation remains cleanly separated from Member 2 evaluation and verification code.
