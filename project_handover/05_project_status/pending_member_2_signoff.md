# FORMAL PENDING SIGN-OFF MATTERS FOR MEMBER 2

**Project Title:** Cold-Start Energy Forecasting for New Buildings  
**Academic Context:** B.Tech Computer Science & Engineering (AI / ML) CA1  
**Reference Document:** Consolidated Experimental Protocol Version 1.7 / Version 1.8 Correction Register  
**Sign-Off State:** **PENDING FORMAL WRITTEN CONFIRMATION BY MEMBER 2**  
**Execution Condition:** Model implementation remains **STRICTLY HALTED** until all 11 items below are explicitly confirmed.

---

## Instructions for Member 2

Please review each of the 11 technical items below against the audit reports in `project_handover/02_dataset_audits/` and `project_handover/03_additional_audits/`. Approval must be explicit, formal, and refer to the exact ratified protocol version.

---

### Item 1: Model A Baseline Architecture & Eligibility Criteria
- **Specification:** Global diurnal shape model normalized to unit mean, scaled by target building calibration mean $\mu_{\text{target}, b}^{(H)}$. Candidate pool comprises all 1,263 electricity donor buildings across 15 sites (including Swan). Eligibility requires $\ge 605 / 672$ valid readings ($\ge 90.03\%$) in $[T_0 - 672\text{h}, T_0)$, at least one valid reading for every hour-of-day ($|K_{d,h}| \ge 1, \forall h$), and positive mean $\mu_d > 0$.
- **Audit Findings:** Verified seasonal donor counts: Summer = 1,146; Autumn = 1,138; Winter = 1,160; Spring = 1,161. Swan buildings contribute strictly in Spring 2017. Defensive guard added for $|\mathcal{D}_A| = 0$.
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 2: Model B Multi-Criteria Donor Transfer Architecture
- **Specification:** Candidate pool of 1,244 donor buildings with valid `primaryspaceusage`. Weekly prediction template over 168 weekday-hour bins (gap interpolation for $\le 2$ internal bins; no boundary extrapolation; strictly no Sunday-to-Monday circular wrapping). 336-hour folding requires both weeks valid (no single-week fallback; native NaNs preserved).
- **Audit Findings:** Model B seasonal counts across 16 experimental conditions remain classified as `UNRESOLVED` to be logged deterministically upon authorized execution.
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 3: Model B Unweighted Top-Five Donor Ensemble Aggregation
- **Specification:** The top-5 selected donors are synthesized via a simple unweighted arithmetic mean of their normalized weekly templates ($w_j = 0.20$ for all $j \in \{1, \dots, 5\}$). Inverse-distance weighting ($1/D$) is explicitly rejected to avoid extreme weight spikes from near-zero shape distances.
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 4: Model B Three-Component Similarity Metric Weights
- **Specification:** Distance metric formulation:
  $$D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$$
  evaluated over mutual valid mask $\Omega$ with mandatory 50% overlap gate ($\|\Omega\| \ge 0.50 \times L$) and maximum zero-variance penalty ($d_{\text{shape}} = 1.0$).
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 5: Restored Four Seasonal Forecast Origins
- **Specification:** Mid-season Monday origins at 00:00:00:
  1. Summer 2016: `2016-07-18 00:00:00`
  2. Autumn 2016: `2016-10-17 00:00:00`
  3. Winter 2017: `2017-01-16 00:00:00`
  4. Spring 2017: `2017-04-17 00:00:00`
  Tentative early-month origins (`2016-07-04`, `2016-10-03`, `2017-01-09`, `2017-04-03`) are permanently discarded.
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 6: Target Calibration Eligibility & Common Target Cohorts
- **Specification:** Universal $\ge 95\%$ target calibration completeness across all 4 history lengths simultaneously:
  - 24h: $\ge 23 / 24$ ($95.83\%$)
  - 72h: $\ge 69 / 72$ ($95.83\%$)
  - 168h: $\ge 160 / 168$ ($95.24\%$)
  - 336h: $\ge 320 / 336$ ($95.24\%$)
  Forecast ground truth completeness: $\ge 135 / 168$ ($80.36\%$) in $[T_0, T_0 + 168\text{h})$.
- **Verified Cohorts:** Summer = **180**; Autumn = **182**; Winter = **274**; Spring = **285**.
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 7: Evaluation Metrics & Identical Paired Timestamp Masks
- **Specification:** Pointwise MAE, RMSE, and building-level nMAE. Comparative summary metrics (mean MAE/RMSE, median MAE/RMSE, macro-averaged nMAE) evaluated strictly over the identical actual paired cohort $S_{\text{paired}} = S_{\text{valid, Model A}} \cap S_{\text{valid, Model B}}$. Model A and Model B evaluated against ground truth over identical observed timestamp masks $\mathcal{T}_{\text{eval}, b}$.
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 8: Deterministic Wilcoxon Testing & Bootstrap Procedures
- **Specification:**
  - Wilcoxon signed-rank test evaluates zero location under the symmetry-about-zero assumption ($H_0: \theta = 0$). Pinned to `scipy==1.11.4`, `numpy==1.26.4`, `zero_method='wilcox'`, unconditional `method='approx'`, `correction=True`. Academic caveat regarding asymptotic approximation for small samples explicitly retained.
  - Non-parametric bootstrap resamples entire buildings ($B = 1,000$, `PCG64(42)`) using Hyndman & Fan Type 7 linear percentile interpolation (`method='linear'`).
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 9: Multiple Testing Multiplicity Adjustment (Fixed $M = 16$ Family)
- **Specification:** Planned comparison family is exactly $M = 16$ tests. Unavailable comparisons ($N_{\text{paired}} = 0$) receive raw $p = \text{NaN}$, placeholder $p = 1.0$, adjusted $p_{\text{BH}} = 1.0, p_{\text{Bonf}} = 1.0$. Available comparisons multiply raw $p$ by 16 for Bonferroni; Benjamini-Hochberg FDR ranks all 16 values simultaneously.
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 10: Four-Campus Spatial Clustering & Generalizability Limitations
- **Specification:** Formal acknowledgment in Section 7.5 that within-site correlation across the 4 target campuses violates mutual independence for both Wilcoxon signed-rank tests and bootstrap confidence intervals. Both procedures must be strictly interpreted as descriptive within-sample comparisons across the four evaluated campus cohorts, NOT as proof of independent cross-site generalizability.
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

### Item 11: Integration Schemas & Data Contract Governance
- **Specification:**
  - Predictions output schema: 9-column long-format `predictions.csv` (`season,forecast_start,building_id,site_id,history_days,model,timestamp,actual,predicted`).
  - Metrics output schema: 8-column `metrics.csv` (`season,forecast_start,building_id,site_id,history_days,model,mae,rmse`).
  - Statistical tests schema: 16-row `statistical_tests.csv`.
  - Data contracts are governed directly by Sections 6 and 8 of the protocol document (no standalone `integration_contract.md` exists).
- [ ] **CONFIRMED BY MEMBER 2** | Date: _______________

---

## Member 2 Final Written Confirmation Block

```text
I, Member 2, have thoroughly reviewed the Consolidated Experimental Protocol Version 1.7, 
the Dataset Audits 1–3, the Model A Seasonal Eligibility Audit, the Provenance Verification, 
and the Version 1.8 Correction Register. 

I hereby confirm my formal agreement with all 11 items specified above.

Signed: ____________________________________
Date:   ____________________________________
Status: APPROVED FOR DRAFTING PROTOCOL VERSION 1.8
```
