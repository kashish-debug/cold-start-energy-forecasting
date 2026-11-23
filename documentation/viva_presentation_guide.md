# CA1 Academic Viva & Presentation Defense Guide
## Cold-Start Energy Forecasting for New Buildings (Protocol V1.7)

**Academic Context:** B.Tech Computer Science & Engineering (AI / ML) — Continuous Assessment 1 (CA1)  
**Authors:** Member 1 (Modeling & Pipeline) & Member 2 (Evaluation, Testing, Dashboard & Verification)  

---

## 1. Project Pitch (30-Second Elevator Pitch)
"When newly constructed or retrofitted commercial buildings are commissioned, historical smart meter readings are absent or limited to a few days—a scenario known as the **cold-start problem**. In this project, we implement and rigorously evaluate an external cross-site transfer learning strategy ($k\text{NN}$ similarity transfer over 1,244 donor buildings from 15 campuses) against an unvarying global-average daily-profile baseline across 4 seasons and 4 sparse calibration horizons (1, 3, 7, and 14 days). Under strict non-parametric paired Wilcoxon testing with Benjamini-Hochberg FDR correction ($M=16$ family), our transfer strategy statistically significantly outperforms the baseline across **16 out of 16 conditions**, achieving up to a 28% reduction in median prediction error."

---

## 2. Key Architecture & Methodology Questions

### Q1: What is the exact dataset used?
- **Dataset:** Building Data Genome 2 (BDG2).
- **Meters:** Electricity meters (`meter == 0`), native local timestamps without artificial timezone/DST distortion.
- **Partition:**
  - **4 Target Campuses (315 buildings):** Bull (123), Panther (105), Robin (52), Bobcat (35).
  - **15 Donor Campuses (1,263 buildings):** Bear, Cockatoo, Crow, Eagle, Fox, Gator, Hog, Lamb, Moose, Mouse, Peacock, Rat, Shrew, Swan, Wolf.
- **Decoupled Donor Pools:**
  - **Model A Pool:** 1,263 buildings (all donor meters).
  - **Model B Pool:** 1,244 buildings (filtered for non-empty `primaryspaceusage` and $\text{sqm} > 0$).

### Q2: How does Model A (Global Baseline) work?
1. Filters donors in $[T_0 - 672\text{h}, T_0)$ having $\ge 90.02\%$ readings and all 24 hours observed.
2. Normalizes each donor profile to unit mean.
3. Averages normalized profiles into a single 24-hour diurnal template $\bar{P}_{\text{global}}[h]$.
4. Tiles the 24-hour template over the 168-hour forecast horizon, scaled by the target building's mean consumption during calibration.

### Q3: How does Model B ($k\text{NN}$ Transfer) work?
1. Extracts a 168-dimensional weekday-hour template from each eligible donor $[T_0 - 672\text{h}, T_0)$, linearly interpolating small internal gaps $\le 2$ bins.
2. Constructs a normalized calibration vector $\mathbf{v}$ from the target building's sparse history (folded into 168 dimensions for 14-day calibration).
3. Computes composite distance:
   $$D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$$
4. Selects top-$k$ ($k=5$) donors using strict total order `(Distance, Usage Mismatch, building_id)`.
5. Ensembles the top-5 templates by equal weighting and scales by target calibration mean.

---

## 3. Statistical Testing & Evaluation Questions

### Q4: Why paired Wilcoxon signed-rank test instead of paired t-test?
- Energy consumption errors in commercial buildings exhibit heavy tails, skewness, and non-normality due to peak occupancy shocks and weather outliers.
- The paired t-test assumes normally distributed differences. The Wilcoxon signed-rank test is non-parametric, evaluating the median/pseudo-median difference $\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$ without distributional assumptions.

### Q5: How did you handle multiple testing across 16 conditions?
- Evaluating 4 seasons $\times$ 4 calibration lengths yields a simultaneous family of $M = 16$ hypothesis tests.
- Without multiplicity adjustment, the family-wise error rate would inflate to $1 - (1 - 0.05)^{16} \approx 56\%$.
- We applied two complementary corrections:
  1. **Benjamini-Hochberg (BH) FDR ($q < 0.05$):** Controls the false discovery rate. **16/16 conditions reject the null hypothesis.**
  2. **Bonferroni Adjustment ($p \times 16$):** Strict family-wise error rate control ($\le 0.05$). **14/16 conditions reject the null hypothesis** (only Autumn 1d and Spring 1d do not survive Bonferroni, though both survive FDR).

### Q6: What does the 95% Bootstrap Confidence Interval represent?
- We drew $B = 1,000$ bootstrap resamples of entire buildings ($b \in S_{\text{paired}}$) with replacement using NumPy's `PCG64(42)` generator.
- In every one of the 16 conditions, the entire 95% confidence interval for median $\Delta\text{MAE}$ lies strictly below zero (e.g., Summer 7d: $[-1.79, -0.84]$ kWh), proving that the error reduction is robust and not driven by a few leverage buildings.

### Q7: What is the primary methodological limitation?
- **Within-Site Campus Clustering Limitation (Protocol Section 7.5):** All 315 target buildings belong to just 4 geographical sites. Buildings within a campus share local weather shocks, micro-climates, and university academic schedules.
- Observations are therefore not strictly independent. Our statistical claims must be interpreted strictly as **within-sample descriptive statistical summaries**, not proofs of universal cross-site generalization to unobserved institutions.

---

## 4. Master Results Summary Table

| Metric | Model A (Baseline) | Model B ($k\text{NN}$ Transfer) | Winner |
| :--- | :---: | :---: | :---: |
| **Median MAE Range (kWh)** | $13.16 - 17.30$ | $9.49 - 14.98$ | **Model B (all 16 conditions)** |
| **Macro-nMAE Range** | $0.193 - 0.255$ | $0.180 - 0.249$ | **Model B (all 16 conditions)** |
| **Max Median Improvement** | — | **-1.86 kWh** (Autumn 14d) | **Model B** |
| **FDR Significant Conditions** | — | **16 / 16 ($100\%$)** | **Model B** |
| **Bonferroni Significant** | — | **14 / 16 ($87.5\%$)** | **Model B** |

---

## 5. Live Demonstration Commands
- **Streamlit Interactive Benchmark Dashboard:**
  ```powershell
  .venv312\Scripts\streamlit run dashboard/app.py
  ```
- **Run Complete PyTest Verification:**
  ```powershell
  .venv312\Scripts\python -m pytest tests/ -v
  ```
