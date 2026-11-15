# Member 2 Evaluation Specification

**Document Version:** 1.7 (Aligned with Consolidated Experimental Protocol Version 1.7)  
**Status:** Ratified by Member 1 and Member 2  
**Implementation Authorization:** Unhalted / Authorized following Member 2 sign-off  

---

## 1. Experimental Scope & Forecast Horizons

- **Forecast Horizon ($H_{\text{fc}}$):** Exactly 168 hours (7 continuous calendar days, Monday 00:00:00 through Sunday 23:00:00).
- **Calibration Windows ($H_{\text{calib}}$):**
  - **1 Day (24 hours):** Immediate prior Sunday $[T_0 - 24\text{h}, T_0)$.
  - **3 Days (72 hours):** Immediate prior Friday through Sunday $[T_0 - 72\text{h}, T_0)$.
  - **7 Days (168 hours):** Immediate prior Monday through Sunday $[T_0 - 168\text{h}, T_0)$.
  - **14 Days (336 hours):** Immediate prior two full weeks $[T_0 - 336\text{h}, T_0)$, folded into a 168-dimensional weekday-hour vector via pairwise average. If either week is missing at $(d, h)$, slot is preserved as NaN (no single-week fallback).
- **Approved Seasonal Forecast Origins ($T_0$):**
  - **Summer 2016:** `2016-07-18 00:00:00`
  - **Autumn 2016:** `2016-10-17 00:00:00`
  - **Winter 2017:** `2017-01-16 00:00:00`
  - **Spring 2017:** `2017-04-17 00:00:00`

---

## 2. Target Eligibility & Common Cohorts

Target buildings (from Bull, Panther, Robin, Bobcat; total 315 buildings) must satisfy:
1. **Forecast Horizon Completeness ($\ge 80\%$):** $\ge 135 / 168$ valid readings in $[T_0, T_0 + 168\text{h})$.
2. **Universal Calibration Completeness ($\ge 95\%$):** Must satisfy calibration completeness across all four history lengths simultaneously:
   - 24h: $\ge 23 / 24$ (95.83%)
   - 72h: $\ge 69 / 72$ (95.83%)
   - 168h: $\ge 160 / 168$ (95.24%)
   - 336h: $\ge 320 / 336$ (95.24%)

### Verified Common Target Cohort Counts ($N_{\text{target}}$):
- **Summer 2016:** 180 buildings (Panther: 103, Robin: 52, Bobcat: 25, Bull: 0)
- **Autumn 2016:** 182 buildings (Panther: 104, Robin: 52, Bobcat: 26, Bull: 0)
- **Winter 2017:** 274 buildings (Bull: 119, Panther: 104, Robin: 51, Bobcat: 0)
- **Spring 2017:** 285 buildings (Bull: 117, Panther: 103, Robin: 49, Bobcat: 16)

---

## 3. Performance Metrics Formulation

For each building $b$ over valid forecast timestamps $T_{\text{eval}, b}$ ($|T_{\text{eval}, b}| \ge 135$):

### Mean Absolute Error (MAE)
$$\text{MAE}_b = \frac{1}{|T_{\text{eval}, b}|} \sum_{t \in T_{\text{eval}, b}} |y_b[t] - \hat{y}_b[t]|$$

### Root Mean Squared Error (RMSE)
$$\text{RMSE}_b = \sqrt{\frac{1}{|T_{\text{eval}, b}|} \sum_{t \in T_{\text{eval}, b}} (y_b[t] - \hat{y}_b[t])^2}$$

### Normalized Mean Absolute Error (nMAE)
$$\bar{y}_b = \frac{1}{|T_{\text{eval}, b}|} \sum_{t \in T_{\text{eval}, b}} y_b[t]$$
$$\text{nMAE}_b = \frac{\text{MAE}_b}{\bar{y}_b}$$

#### Edge-Case & Undefined Rules:
- If $\bar{y}_b \le 0$ or is non-finite: $\text{nMAE}_b = \text{NaN}$.
- Silent clipping or division by zero is strictly prohibited.
- Undefined buildings remain fully eligible for MAE and RMSE reporting.
- Count of undefined cases is explicitly tracked and reported as $N_{\text{undef, nMAE}}$.

### Paired Cohort & Macro-Averaged nMAE
- **Paired Evaluation Cohort:** $S_{\text{paired}} = S_{\text{valid, Model A}} \cap S_{\text{valid, Model B}}$.
- All comparative metrics (mean MAE, median MAE, mean RMSE, median RMSE, macro-nMAE) must be computed over the identical paired cohort $S_{\text{paired}}$.
- Macro-nMAE is the arithmetic mean across valid nMAE cases in $S_{\text{paired}}$:
$$\overline{\text{nMAE}} = \frac{1}{|S_{\text{valid, nMAE}}|} \sum_{b \in S_{\text{valid, nMAE}}} \text{nMAE}_b$$
where $S_{\text{valid, nMAE}} = \{ b \in S_{\text{paired}} \mid \bar{y}_b > 0 \text{ and } \bar{y}_b \text{ is finite} \}$.

---

## 4. Statistical Testing & Multiplicity Correction

### Paired Wilcoxon Signed-Rank Test
- **Variable:** Paired building-level differences $\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$ for $b \in S_{\text{paired}}$.
- **Hypothesis:** $H_0: \theta = 0$ (location/pseudo-median of differences is zero under symmetry assumption) vs $H_1: \theta \ne 0$.
- **SciPy Formulation:**
  ```python
  scipy.stats.wilcoxon(
      deltas,
      alternative='two-sided',
      zero_method='wilcox',
      correction=True,
      method='approx'
  )
  ```
- **Edge Cases:**
  - $N_{\text{paired}} = 0$: $p_{\text{raw}} = \text{NaN}$, CI = `[NaN, NaN]`.
  - $N_{\text{paired}} > 0 \land N_r = 0$ (all differences zero): $p_{\text{raw}} = 1.0$, CI = `[0.0, 0.0]`.

### Bootstrap Confidence Intervals (95%)
- Resampling unit: Entire buildings $b \in S_{\text{paired}}$ with replacement.
- Seed and Generator: `np.random.Generator(np.random.PCG64(42))`.
- Iterations: $B = 1,000$.
- Percentile convention: NumPy `method='linear'` (Hyndman & Fan Type 7).

### Multiplicity Correction Family ($M = 16$)
Evaluated across all 16 comparisons (4 seasons $\times$ 4 calibration lengths) simultaneously:
- **Bonferroni Adjustment:** $p_{\text{Bonf}} = \min(1.0, 16 \times p_{\text{raw}})$. (Unavailable tests receive placeholder 1.0).
- **Benjamini-Hochberg (BH) FDR:** Step-up monotone adjustment across the sorted family of 16 values (with placeholder 1.0 for unavailable tests).

### Spatial & Institutional Clustering Limitation
The 315 target buildings belong to only 4 campuses (Bull, Panther, Robin, Bobcat). Due to unobserved shared site-level environmental factors, both the building-level Wilcoxon signed-rank test and bootstrap CIs are subject to within-site correlation. All statistical outputs are interpreted strictly as within-sample descriptive summaries, not cross-site generalization proofs.

---

## 5. Integration Artifacts

- **Predictions File:** `evaluation/predictions.csv`
- **Metrics Summary File:** `evaluation/metrics.csv`
- **315-Row Roster Artifact:** `evaluation/building_roster_eligibility.csv` (tracks calibration and forecast gates)
