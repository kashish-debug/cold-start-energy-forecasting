# COMPREHENSIVE TECHNICAL VIVA & ORAL DEFENSE GUIDE
## Project: Cold-Start Energy Forecasting for New Buildings
**Academic Context:** B.Tech Computer Science & Engineering (AI / ML) — Continuous Assessment 1 (CA1)  
**Governance State:** Consolidated Experimental Protocol Version 1.7 (Active Baseline) & Protocol Version 1.8 (Proposed Draft / Partner Review)  
**Operational Status:** Protocol Specification & Empirical Audits Completed; **Model Execution & Forecasting Loops Strictly Halted** Pending Joint Written Ratification.

---

# 1. Executive Summary & Viva Defense Roadmap

This technical viva guide is designed to prepare the research team for oral examination, project defense, and peer review for the **Cold-Start Energy Forecasting for New Buildings** project. 

### Core Defense Roadmap
1. **The Core Dilemma:** When newly constructed or retrofitted buildings are commissioned, energy managers need immediate hourly energy forecasts (e.g., 7 days ahead) for grid interconnection, peak demand forecasting, and operational scheduling. However, standard machine learning and statistical time-series models (e.g., ARIMA, Prophet, LSTM, LightGBM) fail because they require months or years of historical training data to learn diurnal cycles and seasonality.
2. **The Scientific Question:** Can historical load profiles transferred from an external, cross-site donor pool of established buildings—selected via static metadata and short-duration calibration shape similarity—statistically outperform an unvarying global-average daily-profile baseline across limited calibration lengths (24h, 72h, 168h, 336h)?
3. **The Experimental Arena:** 19 real-world university campuses from the Building Data Genome Project 2 (BDG2). Strict spatial partition: 4 Target Campuses (315 electricity meters) and 15 Donor Campuses (1,263 electricity meters). Zero cross-campus contamination.
4. **The Models Compared:**
   - **Model A (Naive Global Baseline):** Aggregates hundreds of eligible donor buildings into a single normalized 24-hour daily profile, scaled strictly by the target building’s short-duration calibration mean.
   - **Model B (Domain-Informed Donor Transfer):** Uses a composite distance metric (50% Space Usage Match + 25% Floor Area Ratio + 25% Calibration Shape Correlation) to pick the Top-5 most representative donor buildings, computes an unweighted average of their historical weekly profiles, and scales this profile by the target building’s calibration mean.
5. **The Statistical Rigor:** Paired building-level evaluation on identical cohorts, evaluating MAE, RMSE, and normalized MAE (nMAE). Hypothesis testing using the two-sided Wilcoxon signed-rank test (`zero_method='wilcox'`, Pratt prohibited, asymptotic continuity correction) and 1,000-iteration building-level block bootstrap confidence intervals, adjusted across all 16 conditions using Benjamini-Hochberg False Discovery Rate (FDR) control.
6. **Current Status:** Pure pre-registration integrity. Full dataset audits, missingness semantics, timestamp continuity, target cohort verification, donor inventory reconciliation, and output schemas are mathematically defined and empirically proven. Model training and inference are strictly paused until joint partner sign-off.

---

# 2. The First-Year Engineering Student Pitch (The 2-Minute Intuitive Walkthrough)

> *“If a professor or external examiner asks you to explain the entire project in 90 seconds without jargon, present this exact explanation:”*

“Imagine you just opened a brand-new university library on campus. The power utility asks: *‘How much electricity will this building consume every single hour over the next 7 days?’*

If this were an old building with 3 years of smart meter history, you could easily feed past data into an AI model. But your building opened just a few days ago! You only have a tiny sliver of meter readings—maybe 24 hours (1 day), 3 days, 1 week, or 2 weeks. This is called the **Cold-Start Problem**.

How do we solve it without guessing?
We use the concept of **Donor Transfer**. We look at other campuses across the world where buildings have been running for years. 

We test two competing strategies:
1. **The Simple Baseline (Model A):** We take hundreds of buildings from other campuses, calculate what an ‘average building’ uses across the 24 hours of a day, and stretch or shrink that universal curve so its overall level matches the few days of data we observed from our new building.
2. **The Smart Neighbor Matcher (Model B):** Instead of averaging everyone, we act like a detective. We ask: *‘Is our new building an office, a lab, or a classroom?’* *‘How large is it in square meters?’* and *‘Does its hourly electrical curve match another building’s curve over the past few days?’* We pick the top 5 closest matching donor buildings from outside campuses, average their past week’s schedule, and scale it to our new building.

We test both models across **4 seasons** (Summer, Autumn, Winter, Spring) and **4 different history lengths** (1 day, 3 days, 7 days, 14 days)—giving 16 test regimes. 

Finally, we don't just look at who got a lower error; we run formal non-parametric statistical tests (Wilcoxon signed-rank test and Bootstrap confidence intervals) with multiple-testing corrections to prove whether Model B's smart transfer is genuinely better than Model A's simple average, or if the extra complexity is unnecessary.”

---

# 3. Complete System Architecture & Theoretical Framework

```
+----------------------------------------------------------------------------------------------------+
|                                    RAW DATASET (BDG2 Benchmark)                                    |
|   1,578 Electricity Meters across 19 Campuses | 17,544 Hourly Timestamps (2016-01-01 to 2017-12-31)     |
+----------------------------------------------------------------------------------------------------+
                                                  |
                         +------------------------+------------------------+
                         |                                                 |
                         v                                                 v
         +-------------------------------+                 +-------------------------------+
         |     TARGET POOL (4 Sites)     |                 |     DONOR POOL (15 Sites)     |
         |         315 Buildings         |                 |        1,263 Buildings        |
         | Bull (123), Panther (105),    |                 | Bear (92), Cockatoo (117),    |
         | Robin (52), Bobcat (35)       |                 | Fox (137), Hog (152), Rat (305)|
         +-------------------------------+                 | ... [Tiger expunged: N=0]     |
                         |                                 +-------------------------------+
                         v                                                 |
         +-------------------------------+                                 |
         |  SEASONAL COMMON COHORTS      |                                 |
         |  Evaluation Origins (T0):     |                                 |
         |  Summer: 2016-07-18 (N=180)   |                                 |
         |  Autumn: 2016-10-17 (N=182)   |                                 |
         |  Winter: 2017-01-16 (N=274)   |                                 |
         |  Spring: 2017-04-17 (N=285)   |                                 |
         |  Dual Gates:                  |                                 |
         |  - Calib: >=95% across all 4  |                                 |
         |  - Forecast: >=80% (135/168h) |                                 |
         |  (Total 921 Passing Instances)|                                 |
         +-------------------------------+                                 |
                         |                                                 |
         +---------------+---------------+                                 |
         |                               |                                 |
         v                               v                                 v
+-------------------------------+ +-------------------------------+ +-------------------------------+
| CALIBRATION WINDOW [T0 - H, T0)| | FORECAST WINDOW [T0, T0+168)  | | MODEL A DONOR FILTER          |
| H in {24h, 72h, 168h, 336h}   | | 168 Continuous Hourly Hours   | | - Window: >=605/672h (90.03%) |
| Computes: Target Mean mu_b    | | Ground Truth Actuals: y_b(t)  | | - Diurnal Coverage: 24/24 hrs |
| Computes: Target Vector v_b   | | Evaluates Pointwise Errors    | | - Positive Profile Mean > 0   |
+-------------------------------+ +-------------------------------+ +-------------------------------+
         |                               |                                 |
         |                               +------------------------+        v
         |                                                        | +-------------------------------+
         |                                                        | | Global Normalized Profile:    |
         |                                                        | | P_bar[h] = mean(p_d_norm[h])  |
         |                                                        v +-------------------------------+
         |                                               +-----------------+       |
         |                                               | MODEL A FORECAST| <-----+
         |                                               | y_hat = mu * P  |
         |                                               +-----------------+
         |                                                        |
         v                                                        v
+-----------------------------------------------------------------+
| MODEL B: SIMILARITY-BASED HISTORICAL DONOR TRANSFER             |
| 1. Candidate Donors: 1,244 buildings with valid usage metadata  |
| 2. Weekly Template Construction: 168h weekday-hour bins in      |
|    [T0 - 672h, T0) with strict max 2-hour internal gap linear   |
|    interpolation (NO Sunday-Monday boundary wrapping).          |
| 3. Target & Donor Feature Vectors: v_target & v_donor over H.   |
| 4. Overlap Gate: >=50% mutual non-null observations.            |
| 5. Composite Distance: D = 0.50*D_usage + 0.25*D_area +         |
|    0.25*D_shape (Pearson Correlation Distance).                 |
| 6. Deterministic Sort: Top-5 closest donors (Option B).         |
| 7. Forecast Synthesis: Scaled unweighted average of Top-5.      |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| EVALUATION, ERROR METRICS & INFERENTIAL TESTING                 |
| 1. Pointwise Metrics: MAE, RMSE, nMAE = MAE / mean_actual.      |
| 2. Hierarchy Precedence: INVALID_PREDICTION >                   |
|    INSUFFICIENT_FORECAST_COVERAGE > UNDEFINED_NMAE > VALID.     |
| 3. Paired Differences: Delta_b = MAE_B,b - MAE_A,b              |
|    (Delta < 0 => Model B Superior; Delta > 0 => Model A Superior)|
| 4. Two-Sided Wilcoxon Signed-Rank Test: zero_method='wilcox'    |
|    (Pratt prohibited), continuity-corrected asymptotic approx.  |
| 5. Block Bootstrap: B=1,000 resamples of entire buildings,      |
|    linear percentile CI, independent PCG64 seeds (42 + m).      |
| 6. Multiplicity Control: Benjamini-Hochberg FDR across M=16.    |
+-----------------------------------------------------------------+
```

## 3.1 Problem Definition & Cold-Start Framing
- **The Classical Approach:** Time-series forecasting for commercial facilities usually fits building-specific statistical models (SARIMAX) or machine learning architectures (LSTM, Temporal Fusion Transformers, LightGBM) on months or years of historical hourly meter readings.
- **The Failure Mode:** When a building is newly built, retrofitted, or recently equipped with smart meters, historic observations are unavailable. Autoregressive models cannot initialize lags; neural networks overfit; decomposition models fail to extract annual seasonality.
- **The Cold-Start Setting:** We formulate the forecasting problem under strict data scarcity:
  - We observe only a limited calibration window $H \in \{24\text{h}, 72\text{h}, 168\text{h}, 336\text{h}\}$ immediately prior to the forecast origin $T_0$.
  - We must forecast continuous hourly consumption for the entire subsequent week: $H_{\text{fc}} = 168\text{ hours}$ ($[T_0, T_0 + 168\text{h})$).
  - The forecast must be generated without utilizing any future target meter data, without using concurrent weather measurements from the forecast week, and without drawing donors from the target campus.

## 3.2 Dataset Context & Cryptographic Provenance
All experimental data derive from the **Building Data Genome Project 2 (BDG2)** (Miller et al., 2020), an open-access benchmark containing real-world commercial building performance metrics.
- **Primary Energy Matrix (`electricity_cleaned.csv`):**
  - Dimensions: 17,544 rows $\times$ 1,579 columns (1 timestamp column + 1,578 building electricity meter columns).
  - Cell Count: $17,544 \times 1,578 = 27,684,432$ data cells.
  - File Size: `174,977,911 bytes`.
  - Cryptographic Hash (SHA-256): `b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3`.
  - Provenance: Matches upstream Git-LFS pointer on GitHub repository `buds-lab/building-data-genome-project-2`.
- **Metadata Registry (`metadata.csv`):**
  - Dimensions: 1,636 building rows $\times$ 32 attribute columns.
  - File Size: `272,024 bytes`.
  - Cryptographic Hash (SHA-256): `992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02`.
  - Cross-File Validation: Exactly 1,578 buildings have `electricity == 'Yes'`, matching the 1,578 columns in `electricity_cleaned.csv` with 0 set difference.

## 3.3 Site-Level Spatial Partitioning: Target vs. Donor Pools
To strictly evaluate cross-site generalization and prevent geographic leakage, the 19 BDG2 campuses are partitioned into disjoint sets:
1. **Target Pool (4 Campuses, 315 Electricity Buildings Total):**
   - **`Bull`** ($N = 123$): Newly commissioned university campus; completely unmetered (NaN) throughout 2016; operational in 2017.
   - **`Panther`** ($N = 105$): Fully operational throughout 2016–2017.
   - **`Robin`** ($N = 52$): Fully operational throughout 2016–2017.
   - **`Bobcat`** ($N = 35$): Operational in 2016; suffered catastrophic meter hardware outages in January 2017.
   - Total Target Pool Denominator: $123 + 105 + 52 + 35 = 315$ buildings.
2. **Donor Pool (15 Campuses, Exactly 1,263 Electricity Buildings Total):**
   - Campuses: `Bear` (92), `Cockatoo` (117), `Crow` (5), `Eagle` (106), `Fox` (137), `Gator` (74), `Hog` (152), `Lamb` (146), `Moose` (13), `Mouse` (7), `Peacock` (45), `Rat` (305), `Shrew` (9), `Swan` (19), `Wolf` (36).
   - Total Donor Pool: $92+117+5+106+137+74+152+146+13+7+45+305+9+19+36 = 1,263$ buildings.
   - Phantom Site Correction: Early V1.7 drafting incorrectly listed a phantom campus `Tiger` ($N=112$) and stated donor count as 975. Dataset Audit 1 proved `Tiger` does not exist in BDG2, `Rat` has 305 buildings (not 24), `Cockatoo` has 117 (not 5), and `Mouse` (7) was omitted, resolving the true donor total to exactly 1,263.

## 3.4 Temporal Framing & Four Seasonal Evaluation Origins
To evaluate robustness across changing annual conditions, four mid-season Monday forecast origins ($T_0$) at 00:00:00 are defined:
- **Summer 2016:** `2016-07-18 00:00:00` (Evaluation week: July 18–24, 2016)
- **Autumn 2016:** `2016-10-17 00:00:00` (Evaluation week: October 17–23, 2016)
- **Winter 2017:** `2017-01-16 00:00:00` (Evaluation week: January 16–22, 2017)
- **Spring 2017:** `2017-04-17 00:00:00` (Evaluation week: April 17–23, 2017)
*(Early-month tentative origins e.g. July 4, October 3, January 9, April 3 were formally discarded due to national holiday distortions).*

## 3.5 Target Building Eligibility & Common Cohort Mechanics
To ensure paired statistical fairness, Models A and B must evaluate the exact same set of target buildings. Admission into the **Seasonal Common Target Cohort** requires passing two strict filters:
1. **Forecast Horizon Ground-Truth Completeness ($\ge 80\%$):** Target building must have at least $\lceil 168 \times 0.80 \rceil = 135$ valid readings in $[T_0, T_0 + 168\text{h})$.
2. **Universal Calibration Completeness ($\ge 95\%$ across all four history lengths):**
   - 24h: $\ge 23 / 24$ valid readings ($95.83\%$)
   - 72h: $\ge 69 / 72$ valid readings ($95.83\%$)
   - 168h: $\ge 160 / 168$ valid readings ($95.24\%$)
   - 336h: $\ge 320 / 336$ valid readings ($95.24\%$)
   A building must satisfy **all four calibration gates simultaneously** (`cal_all_pass = True`). This guarantees that the evaluated target population does not change size when comparing a 24h forecast to a 336h forecast!

### Verified Empirical Common Target Cohort Sizes:
- **Summer 2016:** **180 / 315** passing (57.14%) — `Bull` has 0/123 (unmetered in 2016).
- **Autumn 2016:** **182 / 315** passing (57.78%) — `Bull` has 0/123.
- **Winter 2017:** **274 / 315** passing (86.98%) — `Bull` enters (119/123); `Bobcat` has 0/35 (meter outage).
- **Spring 2017:** **285 / 315** passing (90.48%) — Highest retention.
- **Total Longitudinal Passing Instances:** Exactly $180 + 182 + 274 + 285 = 921$ passing building-seasons (339 failing instances out of 1,260 total).

## 3.6 Model A: Global-Average Daily-Profile Baseline
Model A represents an unvarying, domain-agnostic heuristic benchmark:
1. **Donor Set Filter ($\mathcal{D}_A$):** From the 1,263 donor buildings, select those meeting:
   - Window completeness: $\ge 605 / 672$ valid readings in $[T_0 - 672\text{h}, T_0)$ ($\ge 90.03\%$).
   - Diurnal coverage: At least one observation for every hour of the day ($h \in \{0, \dots, 23\}$).
   - Positive mean: Unnormalized diurnal mean $\mu_d > 0$.
   *(Verified seasonal eligible donor counts: Summer: 1,146; Autumn: 1,138; Winter: 1,160; Spring: 1,161).*
2. **Profile Normalization:** Each donor's 24-hour mean profile is normalized by its own mean: $\tilde{p}_d[h] = \bar{p}_d[h] / \mu_d$.
3. **Global Average Aggregation:** Average the normalized curves across all $|\mathcal{D}_A|$ donors:
   $$\bar{P}[h] = \frac{1}{|\mathcal{D}_A|} \sum_{d \in \mathcal{D}_A} \tilde{p}_d[h], \quad \forall h \in \{0, \dots, 23\}$$
4. **Forecast Synthesis:** The 168-hour forecast repeats $\bar{P}[h]$ across 7 days, scaled by the target building's observed calibration mean $\mu_{\text{target}, b}^{(H)}$ over $[T_0 - H, T_0)$:
   $$\hat{y}_{\text{Model A}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \bar{P}[k \pmod{24}], \quad k \in \{0, \dots, 167\}$$

## 3.7 Model B: Similarity-Based Historical Donor Transfer
Model B tests whether transferring patterns from specific "similar" buildings outperforms the global average:
1. **Candidate Pool:** 1,244 donor buildings having non-null, valid `primaryspaceusage` strings (19 `Swan` buildings have missing metadata and are excluded).
2. **Weekly Prediction Template ($\hat{\mathbf{y}}_d$):**
   - Extracted from donor readings in $[T_0 - 672\text{h}, T_0)$ across 168 weekday-hour bins ($k = 24 \cdot d + h$, Monday 00:00 to Sunday 23:00).
   - Completeness: Requires $\ge 605/672$ readings.
   - Gap Interpolation: Linear interpolation allowed ONLY for internal gaps of 1 or 2 consecutive hours where both boundaries exist. **No circular interpolation across Sunday 23:00 to Monday 00:00.**
   - Normalized by weekly mean: $\hat{\mathbf{y}}_d^{\text{norm}} = \hat{\mathbf{y}}_d / \mu_{\text{template}, d}$.
3. **Similarity Feature Vectors ($\mathbf{v}^{(H)}$):**
   - 24h: Sunday readings $[T_0 - 24\text{h}, T_0)$ ($\text{dim} = 24$).
   - 72h: Friday–Sunday readings $[T_0 - 72\text{h}, T_0)$ ($\text{dim} = 72$).
   - 168h: Prior week Monday–Sunday $[T_0 - 168\text{h}, T_0)$ ($\text{dim} = 168$).
   - 336h: Two prior weeks folded into a 168-dimensional weekday-hour average ($v[k] = (y[t_1] + y[t_2])/2$). If either week is missing at slot $k$, the folded slot is set to `NaN` (no single-week fallback).
4. **Pairwise Overlap Gate:** Donor and target must share at least 50% valid mutual readings over vector dimension $L$: $\|\Omega\| \ge 0.50 \times L$.
5. **Three-Component Composite Distance:**
   $$D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$$
   - **Usage Distance ($d_{\text{usage}} \in \{0.0, 1.0\}$):** Exact categorical match: $\mathbb{I}(\text{usage}_{\text{target}} \neq \text{usage}_d)$.
   - **Floor Area Distance ($d_{\text{area}} \in [0.0, 1.0]$):** Normalized logarithmic difference:
     $$d_{\text{area}} = \min\left(1.0, \; \frac{|\ln(\text{sqm}_{\text{target}}) - \ln(\text{sqm}_d)|}{\ln(10)}\right)$$
   - **Shape Distance ($d_{\text{shape}} \in [0.0, 1.0]$):** Pearson correlation $r(\mathbf{v}_{\text{target}, \Omega}, \mathbf{v}_{d, \Omega})$ computed over mutual mask $\Omega$:
     $$d_{\text{shape}} = \begin{cases} \frac{1 - r}{2}, & \text{if } \sigma_{\text{target}, \Omega}^2 > 0 \text{ and } \sigma_{d, \Omega}^2 > 0 \\ 1.0, & \text{if zero variance} \end{cases}$$
6. **Deterministic Top-5 Selection (Option B):** Candidates are sorted by:
   $$\text{Key} = \Big( D(b, d), \; \mathbb{I}(\text{usage}_d \neq \text{usage}_{\text{target}}), \; \text{building\_id}_d \Big)$$
   Tie-breaking is strictly deterministic without rounding. If fewer than 5 eligible donors survive, the forecast is declared invalid (no silent reduction of $K$).
7. **Forecast Synthesis:** Unweighted arithmetic mean of the Top-5 normalized weekly templates, scaled by the target's calibration mean:
   $$\hat{y}_{\text{Model B}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \left( \frac{1}{5} \sum_{j=1}^5 \hat{\mathbf{y}}_{d_j}^{\text{norm}}[k] \right)$$

## 3.8 Evaluation Metrics & Statistical Inferential Framework
1. **Pointwise Metrics (Evaluated over mutual valid hours $\mathcal{T}_{\text{eval}, b}$, requires $|\mathcal{T}_{\text{eval}, b}| \ge 135$):**
   - **Mean Absolute Error (MAE):** $\text{MAE}_b = \frac{1}{|\mathcal{T}_{\text{eval}, b}|} \sum_{t \in \mathcal{T}_{\text{eval}, b}} |y_b[t] - \hat{y}_b[t]|$.
   - **Root Mean Squared Error (RMSE):** $\text{RMSE}_b = \sqrt{\frac{1}{|\mathcal{T}_{\text{eval}, b}|} \sum_{t} (y_b[t] - \hat{y}_b[t])^2}$.
   - **Normalized MAE (nMAE):** $\text{nMAE}_b = \text{MAE}_b / \bar{y}_b$. If $\bar{y}_b \le 0$, nMAE is mathematically undefined (`NaN`).
2. **Four-Tier Metric Status Precedence:**
   - Tier 1: `INVALID_PREDICTION` (Highest precedence; model failed donor gates or calibration mean $\le 0$).
   - Tier 2: `INSUFFICIENT_FORECAST_COVERAGE` (Valid mutual hours $< 135$).
   - Tier 3: `UNDEFINED_NMAE` (Coverage $\ge 135$, MAE/RMSE valid, but ground truth mean $\bar{y}_b \le 0$).
   - Tier 4: `VALID` (All metrics valid and finite).
3. **Paired Differences:**
   $$\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$$
   - **Directional Interpretation:** $\Delta_b < 0$ means Model B has lower MAE (**Model B superior**); $\Delta_b > 0$ means Model A has lower MAE (**Model A superior**).
4. **Hypothesis Testing (Wilcoxon Signed-Rank Test):**
   - Evaluates whether the median difference $\theta$ equals zero ($H_0: \theta = 0$ vs. $H_1: \theta \neq 0$).
   - Zero-difference handling: Strict adherence to original Wilcoxon (1945) method discarding zeros (`zero_method='wilcox'`). **Pratt's method (`zero_method='pratt'`) is strictly prohibited.**
   - SciPy execution: `scipy.stats.wilcoxon(deltas, alternative='two-sided', zero_method='wilcox', correction=True, method='approx')`.
5. **Confidence Intervals (Block Bootstrap):**
   - $B = 1,000$ iterations resampling entire target buildings $b \in S_{\text{paired}}$ with replacement.
   - Empirical percentiles: 2.5th and 97.5th percentiles via linear interpolation (`method='linear'`).
   - BCa bootstrap is explicitly rejected due to erratic jackknife acceleration under heavy-tailed distributions.
   - Independent PRNG seeds: `seed_m = 42 + m` using NumPy `PCG64` generator across the 16 conditions.
6. **Multiple Testing Correction (FDR):**
   - Benjamini-Hochberg (BH) procedure applied across all $M = 16$ regimes simultaneously at $\alpha = 0.05$.
   - Monotonicity enforced in rank-sorted order: $p_{\text{raw}} \le p_{\text{BH}} \le p_{\text{Bonf}} \le 1.0$.

---

# 4. Rationale Behind Key Methodological Decisions (The "Why" Matrix)

| Design Choice | What We Did | What Was Rejected | Why We Made This Decision (Academic Justification) |
| :--- | :--- | :--- | :--- |
| **Spatial Partition** | Strictly cross-site holdout (4 target sites, 15 donor sites). | Random building holdout across all campuses. | Random splitting causes spatial leakage. Buildings on the same campus share micro-climates, utility billing schedules, and campus-wide academic calendars. Cross-site testing tests true out-of-distribution cold-start transfer. |
| **Forecast Origins** | Restored mid-season Mondays (`2016-07-18`, `2016-10-17`, `2017-01-16`, `2017-04-17`). | Early-month tentative Mondays (`2016-07-04`, `2016-10-03`, `2017-01-09`, `2017-04-03`). | Early-month dates are contaminated by national holidays (e.g., July 4th US Independence Day, New Year holidays), which artificially depress commercial building energy use. Mid-season Mondays represent clean operational schedules. |
| **Calibration Threshold** | Universal 95% threshold across all 4 history lengths simultaneously. | Independent threshold per history length. | If a building qualified for 24h calibration but failed 336h calibration, the evaluated target cohort would change size across horizons. Requiring universal compliance locks the cohort size, enabling paired statistical comparisons across history lengths. |
| **Model B Donor Weighting** | Unweighted arithmetic mean of Top-5. | Inverse-distance weighting ($1/D$) or softmax weighting. | Under data scarcity, estimated similarity distances are noisy. Distance-weighted averaging overfits to small differences in estimated Pearson correlation. Equal weighting of top candidates provides robust regularization against selection noise. |
| **Shape Metric** | Pearson correlation coefficient on unnormalized vectors over mutual mask. | Cosine similarity or Euclidean distance on normalized vectors. | Energy consumption profiles have arbitrary offsets and scales based on building size. Pearson correlation measures pure diurnal schedule co-movement invariant to linear shifts ($y = ax + b$). Cosine similarity is sensitive to vertical offsets unless mean-centered. |
| **Sunday-Monday Interpolation** | Linear interpolation strictly prohibited across the Sunday 23:00 to Monday 00:00 boundary. | Circular interpolation wrapping Sunday night to Monday morning. | Commercial buildings exhibit sharp step-changes in occupancy between Sunday night and Monday morning. Interpolating across this boundary introduces false ramping artifacts. The week must be treated as a linear sequence. |
| **Wilcoxon Zero Method** | Discard zero differences (`zero_method='wilcox'`). | Pratt zero-handling (`zero_method='pratt'`). | Pratt assigns ranks to zero differences and modifies the test statistic, which assumes zeros contain ranking information. Wilcoxon's original 1945 method reduces effective sample size ($N_r = N - n_{\text{zero}}$), which is mathematically conservative and standard for engineering parity tests. |
| **Bootstrap Interval** | Percentile method (2.5th and 97.5th percentiles via linear interpolation). | Bias-Corrected and Accelerated (BCa) bootstrap. | BCa requires empirical jackknife estimation of acceleration $a$. In skewed commercial building energy distributions with outliers, jackknife values become unstable, leading to erratic interval endpoints. Empirical percentiles are robust. |
| **Multiplicity Correction** | Benjamini-Hochberg FDR control across all 16 test conditions. | Uncorrected testing or strict Bonferroni across conditions. | Testing 16 conditions at $\alpha=0.05$ without correction inflates Family-Wise Error Rate to $1 - (1-0.05)^{16} \approx 56\%$. Bonferroni is overly conservative and assumes independent hypotheses; BH FDR provides rigorous protection while maintaining statistical power. |
| **Prediction Interface** | Retained 168 rows with `predicted = NaN` for unavailable forecasts. | Dropping unavailable rows from `predictions.csv`. | Retaining all 168 rows preserves an invariant file dimension ($1,237,824$ rows). Dropping rows masks pipeline crashes and prevents automated validation suites from verifying slice-level completeness. |

---

# 5. Current Implementation State vs. Planned/Unapproved V1.8 Architecture

> [!IMPORTANT]
> **A CRITICAL DISTINCTION FOR YOUR DEFENSE:**
> Examiners frequently ask: *"Did you run the models? Show me the final MAE numbers."*  
> You must clearly explain the distinction between **Completed Pre-Registration Audits** and **Halted Execution**:

### What Is Fully Implemented & Cryptographically Audited:
1. **Dataset Integrity Audits 1, 2, and 3:**
   - 100% verification of `electricity_cleaned.csv` and `metadata.csv` dimensions, cell counts, and SHA-256 hashes against GitHub Git-LFS pointers.
   - Proof that raw zeros were transformed to clean empty fields upstream without quality flags.
   - Proof that phantom site `Tiger` ($N=112$) was a drafting error in early literature and that true donor pool is 1,263 buildings.
2. **Common Target Cohort Verification:**
   - Exact mathematical proof and script-based verification of the 921 passing target instances across the four seasonal origins under the 95% calibration rule.
3. **Model A Seasonal Donor Pool Verification:**
   - Exact calculation of eligible donors meeting $\ge 605/672$ and diurnal coverage: Summer (1,146), Autumn (1,138), Winter (1,160), Spring (1,161).
4. **Data Contract & Interface Schemas:**
   - Exact column schemas, data types, null serializations, and IEEE 754 handling for `building_eligibility_roster.csv` (1,260 rows), `predictions.csv` (1,237,824 rows), `metrics.csv` (7,368 rows), and `statistical_tests.csv` (16 rows).
5. **Mathematical Formulations & Edge Case Logic:**
   - Formulations for Pearson shape distance, folding, tie-breaking, Wilcoxon approximations, independent PCG64 seed schedules ($42+m$), and BH rank-sorted monotonicity.

### What Is Strictly Halted (Pending Written Joint Ratification):
1. **Code Execution of Model A and Model B:**
   - Neither Model A nor Model B has been executed over the full dataset to generate final forecasts.
2. **Physical Generation of Prediction & Metrics Artifacts:**
   - Neither `predictions.csv` nor `metrics.csv` has been generated or populated with empirical forecast values.
3. **Execution of Hypothesis Testing:**
   - No $p$-values, Wilcoxon statistics, or bootstrap intervals have been calculated from model outputs.
4. **Physical Export of Eligibility Roster:**
   - `building_eligibility_roster.csv` is fully specified but unexported.

**The Academic Defense Answer:**  
*"In accordance with strict scientific pre-registration principles and experimental governance, our protocol and validation interfaces are locked prior to running code. This prevents p-hacking, data dredging, and post-hoc parameter tweaking. We have proven the dataset properties, mathematical contracts, and cohort mechanics; execution begins only after formal joint ratification."*

---

# 6. 40 Likely Viva Examination Questions & Model Answers

### Category 1: Problem Formulation & Domain Context (Q1–Q8)

#### Q1: What is the "Cold-Start" problem in building energy forecasting, and why is it important?
**Answer:** The cold-start problem occurs when a building is newly constructed, retrofitted, or recently metered, meaning there is insufficient historical consumption data to train standard statistical or machine learning models. It is critical because building commissioning, utility interconnection, and initial operational optimization occur right at startup, exactly when accurate load expectations are most needed.

#### Q2: Why can’t we simply train an LSTM, GRU, or Transformer model for this task?
**Answer:** Deep recurrent and transformer architectures are highly parameterized and require thousands of hours of historical readings to learn diurnal patterns, weekday-vs-weekend dynamics, and seasonal trends without overfitting. In cold-start regimes with only 24 to 336 hours of data, these models suffer from severe sample inefficiency, parameter underdetermination, and catastrophic overfitting.

#### Q3: What is the exact forecast horizon evaluated in this project?
**Answer:** The forecast horizon is exactly 168 continuous hours (7 calendar days, Monday 00:00:00 through Sunday 23:00:00) immediately following the forecast origin $T_0$.

#### Q4: What four calibration history lengths are tested, and why were they chosen?
**Answer:** The calibration lengths are 24 hours (1 day), 72 hours (3 days), 168 hours (7 days), and 336 hours (14 days). They span the operational spectrum of early data availability: 1 day captures immediate base level; 3 days introduces weekend dynamics (Friday–Sunday); 7 days captures a full weekly cycle; 14 days allows weekly pattern folding.

#### Q5: What is the core research hypothesis being tested?
**Answer:** The hypothesis is that a domain-informed donor transfer model (Model B)—selecting similar external buildings via space usage, floor area, and short-term calibration shape correlation—statistically outperforms an unvarying global-average daily-profile baseline (Model A) across limited calibration lengths.

#### Q6: Why are target buildings and donor buildings located at different geographic campuses?
**Answer:** To strictly enforce out-of-distribution spatial transfer. Buildings located on the same university campus share identical weather variations, utility rate schedules, and academic calendars. Allowing donor selection from the target campus would induce spatial data leakage and inflate transfer performance.

#### Q7: What dataset is used, and what does it represent?
**Answer:** The Building Data Genome Project 2 (BDG2). It comprises 1,578 non-residential building electricity meters across 19 global sites, recorded at hourly intervals across a two-year longitudinal window (2016–2017).

#### Q8: What are the four seasonal forecast origins, and why were mid-season Mondays chosen?
**Answer:** Summer 2016 (`2016-07-18`), Autumn 2016 (`2016-10-17`), Winter 2017 (`2017-01-16`), and Spring 2017 (`2017-04-17`). Mid-season Mondays avoid atypical holiday energy patterns (e.g., US July 4th or New Year closures) and ensure forecasts begin synchronously at Monday 00:00:00.

---

### Category 2: Dataset, Provenance & Data Cleaning (Q9–Q16)

#### Q9: How many target campuses and target buildings exist in the experimental setup?
**Answer:** Exactly 4 target campuses comprising 315 electricity buildings: `Bull` (123), `Panther` (105), `Robin` (52), and `Bobcat` (35).

#### Q10: How many donor campuses and donor buildings exist?
**Answer:** Exactly 15 donor campuses comprising 1,263 electricity buildings. 1,244 of these possess valid `primaryspaceusage` metadata and form the candidate pool for Model B.

#### Q11: What was the "Tiger Campus" controversy in early literature, and how did your team resolve it?
**Answer:** Early drafts of Protocol V1.7 listed a donor site named `Tiger` with 112 buildings, giving a donor total of 975. Our Dataset Audit 1 performed an exhaustive census of BDG2 and proved that `Tiger` does not exist. The discrepancy arose from typographical errors in early BDG2 tables where `Rat` (305 buildings) was misprinted as 24, `Cockatoo` (117) was misprinted as 5, and `Mouse` (7) was omitted. Correcting these yields $(305 - 24) + (117 - 5) + 7 - 112 = 281 + 112 + 7 - 112 = 288$ net additional buildings, and $975 + 288 = 1,263$, resolving the true donor total to exactly 1,263.

#### Q12: How are missing values encoded in the raw BDG2 CSV, and how does your protocol handle them?
**Answer:** Missing values are encoded exclusively as empty fields between commas (`,,`) without quality flags. Our Dataset Audit 3 proved that missing values represent unobserved readings, not zero consumption. Protocol V1.8 strictly prohibits imputing missing values with zeros during ground truth evaluation.

#### Q13: What did Dataset Audit 3 discover regarding raw-to-clean zero conversion?
**Answer:** In a matched sample of 1,038,324 cell pairs between raw and cleaned BDG2 files, 58,001 raw `0.0` values were transformed into empty clean cells (`NaN`), while positive values were preserved identically. This proves clean empty cells originate partially from zero-filtering, but per scientific boundaries (Level C), we do not assume all empty cells were zeros.

#### Q14: Are there any daylight saving time (DST) shifts or negative values in `electricity_cleaned.csv`?
**Answer:** No. Dataset Audit 2 verified all 17,544 rows are strictly monotonic hourly increments with exactly 24 hours per day (no DST duplicate or skipped hours). Furthermore, all 25.21 million populated readings are strictly positive ($> 0$), with zero negative or zero values.

#### Q15: What are the target building eligibility requirements for admission into a seasonal cohort?
**Answer:** A building must satisfy two criteria: (1) Calibration completeness: $\ge 95\%$ valid readings across all four history lengths simultaneously (23/24h, 69/72h, 160/168h, 320/336h); and (2) Forecast completeness: $\ge 80\%$ valid readings (135/168h) in the evaluation window.

#### Q16: Why did campus `Bull` have zero passing buildings in Summer and Autumn 2016?
**Answer:** Campus `Bull` was commissioned in 2017. Throughout the entire calendar year 2016, all 123 `Bull` building meters have 100% missing readings (NaN). They enter the cohort in Winter 2017 when the meters went live.

---

### Category 3: Model A & Model B Mathematical Mechanics (Q17–Q26)

#### Q17: Walk me through the exact mathematical steps of Model A.
**Answer:**
1. Filter donor pool to buildings having $\ge 605/672$ valid readings in $[T_0 - 672\text{h}, T_0)$, diurnal coverage across all 24 hours, and mean $\mu_d > 0$.
2. Normalize each donor’s 24-hour mean profile: $\tilde{p}_d[h] = \bar{p}_d[h] / \mu_d$.
3. Compute the unvarying global profile: $\bar{P}[h] = \frac{1}{|\mathcal{D}_A|} \sum_d \tilde{p}_d[h]$.
4. Scale $\bar{P}[h]$ by the target building’s calibration mean: $\hat{y}_{\text{Model A}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \bar{P}[k \pmod{24}]$.

#### Q18: What is the physical meaning of the Model A formulation?
**Answer:** It assumes all commercial buildings share a universal normalized diurnal shape (ramping up in the morning, peaking in afternoon, dropping at night), and that the only building-specific parameter is the overall level of consumption ($\mu_{\text{target}}$).

#### Q19: What three components make up the Model B composite distance function?
**Answer:**
$$D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$$
Where $d_{\text{usage}}$ is categorical space usage mismatch, $d_{\text{area}}$ is normalized log-floor area difference, and $d_{\text{shape}}$ is Pearson correlation distance.

#### Q20: Why is space usage weighted at 50% while area and shape are 25% each?
**Answer:** Primary space usage dictates fundamental operational schedules (e.g., a hospital operates 24/7, while a primary school is unoccupied on weekends). Matching schedule type is the single most critical prerequisite before comparing scale or hourly correlation.

#### Q21: How is the Model B prediction template constructed for each donor?
**Answer:** It is a 168-dimensional weekday-hour profile extracted from the donor’s readings in $[T_0 - 672\text{h}, T_0)$. Hourly bins are averaged. Gaps of 1 or 2 hours are linearly interpolated. The entire template is normalized by its weekly mean $\mu_{\text{template}, d}$.

#### Q22: Why is linear interpolation forbidden between Sunday 23:00 and Monday 00:00?
**Answer:** Because the weekly template is a linear sequence, not a circular loop. Commercial buildings undergo a discontinuous operational shift between Sunday night shutdown and Monday morning startup. Interpolating across the weekend boundary would fabricate artificial intermediate values.

#### Q23: How does Model B handle the 336-hour (14-day) calibration vector?
**Answer:** It folds the 336 hours into a 168-hour vector by taking the arithmetic mean of corresponding weekday-hours across Week 1 and Week 2: $v[k] = (y[t_1] + y[t_2])/2$. If either week is missing at slot $k$, the slot is set to `NaN` (no single-week fallback).

#### Q24: What is the "Fewer-Than-Five-Donors Rule" in Model B?
**Answer:** Model B strictly requires $K = 5$ donors. If after applying space usage, floor area, 50% overlap, and distance finiteness gates, fewer than 5 eligible donors survive, Model B cannot generate a valid forecast and outputs `predicted = NaN`. Silently reducing $K$ to 4, 3, or 2 is strictly forbidden.

#### Q25: Why does Model B use an unweighted Top-5 average instead of inverse-distance weighting?
**Answer:** Because distance estimates derived from short calibration windows (especially 24h and 72h) are noisy. Weighting by inverse distance overfits to random fluctuations in the similarity score. Unweighted averaging acts as an ensemble regularizer.

#### Q26: What happens if a target building has zero or negative calibration mean ($\mu_{\text{target}} \le 0$)?
**Answer:** The building cannot be scaled. It fails the scaling gate, and the model outputs 168 rows of `predicted = NaN` (classified under `INVALID_PREDICTION`).

---

### Category 4: Metrics, Status Precedence & Null Serialization (Q27–Q33)

#### Q27: How is normalized MAE (nMAE) calculated, and when is it undefined?
**Answer:** $\text{nMAE}_b = \text{MAE}_b / \bar{y}_b$, where $\bar{y}_b$ is the mean of observed ground-truth readings in the forecast window. If $\bar{y}_b \le 0$ or non-finite, division by zero occurs and nMAE is assigned IEEE 754 `NaN`.

#### Q28: What are the four levels of the `metric_status` hierarchy, and what is their precedence?
**Answer:**
1. `INVALID_PREDICTION` (Highest precedence: model failed donor gates or scaling).
2. `INSUFFICIENT_FORECAST_COVERAGE` (Valid evaluation hours $< 135$).
3. `UNDEFINED_NMAE` (Evaluation hours $\ge 135$, MAE/RMSE valid, but ground truth mean $\le 0$).
4. `VALID` (Lowest precedence: all metrics valid and finite).

#### Q29: What is the exact row count of `outputs/predictions/predictions.csv` and how is it derived?
**Answer:** Exactly 1,237,824 rows. Derived as:
$$921 \text{ passing target instances} \times 4 \text{ histories} \times 2 \text{ models} \times 168 \text{ hours} = 1,237,824$$

#### Q30: What is the exact row count of `outputs/metrics/metrics.csv`?
**Answer:** Exactly 7,368 rows. Derived as:
$$921 \text{ passing target instances} \times 4 \text{ histories} \times 2 \text{ models} = 7,368$$

#### Q31: What is the "Retained-NaN" policy for unavailable predictions?
**Answer:** When an admitted target building cannot be forecasted (e.g., Model B finds $< 5$ donors), the pipeline must retain all 168 hourly rows with `predicted = NaN`. Dropping rows is forbidden to preserve fixed array dimensions.

#### Q32: How are missing ground-truth actuals serialized in `predictions.csv` versus invalid floats?
**Answer:** Missing ground truth actuals are serialized as RFC 4180 empty strings (`""`), whereas invalid or missing predicted values are serialized as explicit `"NaN"` strings.

#### Q33: Why does `INVALID_PREDICTION` enforce `mean_actual = NaN` in `metrics.csv`?
**Answer:** Under `INVALID_PREDICTION`, no valid pointwise evaluation took place ($\text{valid\_forecast\_hours} = 0$). To prevent confusion where an invalid prediction row appears to have valid ground truth summary statistics, all metric and actual summary columns are set to `NaN`.

---

### Category 5: Statistical Testing, Bootstrap & Multiplicity (Q34–Q40)

#### Q34: What is the sign convention for paired differences, and how do you interpret a negative difference?
**Answer:**
$$\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$$
A negative difference ($\Delta_b < 0$) indicates Model B achieved lower MAE, which represents **Model B superiority**. A positive difference indicates Model A superiority.

#### Q35: Why is the Wilcoxon signed-rank test preferred over a paired Student's t-test?
**Answer:** Building energy forecasting errors are heavily skewed, non-normal, and exhibit extreme outliers. The Student's t-test assumes normality of differences. The Wilcoxon signed-rank test is a non-parametric test comparing median Walsh averages, making it robust to heavy tails.

#### Q36: What Wilcoxon zero-handling method is used, and why is Pratt’s method prohibited?
**Answer:** The original Wilcoxon (1945) method is used (`zero_method='wilcox'`), which discards zero differences and reduces effective sample size ($N_r = N_{\text{paired}} - n_{\text{zero}}$). Pratt’s method (`zero_method='pratt'`) ranks zeros and includes them in the signed-rank sum, which distorts the test statistic when models produce identical forecasts.

#### Q37: How are confidence intervals calculated for the median paired difference?
**Answer:** Via a block bootstrap resampling entire buildings with replacement ($B = 1,000$ iterations). The 95% confidence interval is determined using the 2.5th and 97.5th empirical percentiles of the bootstrap medians via linear interpolation.

#### Q38: Why was the Bias-Corrected and Accelerated (BCa) bootstrap rejected?
**Answer:** BCa estimates an acceleration parameter $a$ using leave-one-out jackknife resampling. When applied to skewed commercial energy error distributions with leverage points, the jackknife variance explodes, causing erratic and unstable confidence bounds.

#### Q39: How is reproducibility guaranteed in the bootstrap resampling?
**Answer:** Each of the 16 experimental conditions uses an independent NumPy `PCG64` generator initialized with a deterministic seed schedule: $\text{seed}_m = 42 + m$, where $m \in \{0, \dots, 15\}$.

#### Q40: What multiple-testing correction is applied, and why across 16 tests?
**Answer:** The Benjamini-Hochberg (BH) procedure controlling the False Discovery Rate (FDR) at $\alpha = 0.05$. We evaluate 16 distinct conditions (4 seasons $\times$ 4 histories). Without multiplicity control, the probability of at least one false positive would exceed $56\%$.

---

# 7. 10 Advanced & Challenging Defense Questions (The Tough Grilling)

> *“These are the tough questions designed to test whether you truly understand experimental validity, potential flaws, and statistical subtleties:”*

#### Q41: All 315 target buildings are located on only 4 campuses. Doesn't within-campus clustering violate the independence assumption of the Wilcoxon test and bootstrap?
**Answer:** **Yes, absolutely.** This is the primary statistical limitation of our study, formally documented in Section 7.5 of our protocol. Buildings situated on the same campus share micro-climates, utility rates, and institutional academic calendars, inducing positive intra-cluster correlation. Positive correlation inflates the effective sample size and can make Wilcoxon $p$-values anti-conservative. Therefore, our protocol explicitly bounds the scientific conclusions: our tests must be interpreted as **descriptive within-sample comparisons** across the evaluated cohorts, not as independent proofs of universal cross-site generalizability.

#### Q42: Why do you evaluate 4 history lengths if all target buildings must pass the 14-day (336h) completeness test anyway? Doesn't that defeat the purpose of testing short histories?
**Answer:** No. Requiring 336h completeness ensures **cohort invariance**. If we allowed buildings with only 24h of data into the 24h test, the 24h cohort would have 303 buildings while the 336h cohort would have 180 buildings. If Model B outperformed Model A at 24h but lost at 336h, we wouldn't know if the difference was due to the history length or the changing sample of buildings! By locking the cohort to the 180 buildings having all histories, any change in performance is purely attributable to calibration length.

Crucially, **the model receives only the specific calibration window $[T_0 - H, T_0)$**. When evaluating a 24-hour cold-start ($H=24\text{h}$), the data loader strictly truncates the target series to $[T_0 - 24\text{h}, T_0)$, and the model is strictly blinded to the remaining 312 hours of historical meter readings, even though they exist on disk. The model cannot use readings outside $[T_0 - H, T_0)$, simulating an authentic operational cold-start deployment at each calibration horizon.

#### Q43: Model B uses gross floor area (`sqm`) in its distance metric. What if building floor areas in metadata are inaccurate or missing?
**Answer:** Metadata floor area is strictly audited. In Dataset Audit 2, we proved that 100% of the 315 target buildings have verified, finite, positive gross floor area ($> 0$). For donors, any donor building with missing or non-positive floor area is disqualified by the floor area gate before ranking.

#### Q44: If all raw meter readings of 0.0 were stripped out upstream, how do you know a building wasn't genuinely consuming 0.0 kWh (e.g. during a shutdown)?
**Answer:** We don't—and that is why our protocol adopted the **Level C Epistemic Boundary** established in Dataset Audit 3. Upstream cleaning scripts converted 0.0 values to empty fields without recording flags. If a building had genuine zero consumption, it appears as an empty field and is treated as missing. We do not attempt to retroactively re-impute zeros because doing so would fabricate data without evidence.

#### Q45: In Model B, what happens if two candidate donors have the exact same composite distance $D(b, d)$?
**Answer:** We enforce strict deterministic tie-breaking (Option B):
1. Primary key: Composite distance $D(b, d)$ (ascending).
2. Secondary key: Space usage match ($\mathbb{I}(\text{usage}_d \neq \text{usage}_{\text{target}})$) (matching usage sorted first).
3. Tertiary key: Lexicographical sort on `building_id` string (e.g., `'Bear_education_Abby' < 'Bear_education_Adam'`).
This completely eliminates random non-deterministic tie-breaks across different operating systems or Python runs.

#### Q46: If a building's ground truth mean $\bar{y}_b = 0$, why can't you calculate nMAE by adding a small epsilon ($\epsilon = 10^{-6}$) to the denominator?
**Answer:** Adding an arbitrary epsilon introduces arbitrary scale distortion. If $\bar{y}_b = 0$ or negative, nMAE is physically and mathematically undefined. Fabricating an epsilon changes the metric value depending on the choice of epsilon. Our protocol strictly adheres to IEEE 754 standards: division by zero outputs `NaN`, classified under the status `UNDEFINED_NMAE`.

#### Q47: What happens to the Wilcoxon test and bootstrap if every single target building has $\Delta_b = 0.0$ ($N_r = 0$)?
**Answer:** This is our audited statistical edge case for zero effective sample size ($N_{\text{paired}} > 0, N_r = 0$), which must be strictly distinguished from assertion `STAT-2`:
- **`STAT-2` (Zero Paired Buildings, $N_{\text{paired}} = 0$):** Occurs when no target buildings survive mutual model/coverage filters. Here, no test can be conducted; the test statistic $W$, raw $p$-value, and bootstrap CI evaluate to IEEE 754 `NaN`, while $p_{\text{BH}} = 1.0$ and $p_{\text{Bonf}} = 1.0$.
- **All-Zero-Differences Edge Case ($N_{\text{paired}} > 0, N_r = 0$):** Occurs when paired buildings exist, but every paired difference is exactly zero ($\Delta_b = 0.0$). Because zero differences are discarded per the Wilcoxon 1945 method, the effective non-zero sample size is $N_r = 0$. In this case, no rank test is computed, and the pipeline outputs $W = 0.0$, $p_{\text{raw}} = 1.0$, $p_{\text{BH}} = 1.0$, $p_{\text{Bonf}} = 1.0$, with the bootstrap median-difference confidence interval evaluating to $[0.0, 0.0]$.

#### Q48: Why did you choose Benjamini-Hochberg FDR instead of the more famous Bonferroni correction?
**Answer:** Bonferroni controls the Family-Wise Error Rate (FWER)—the probability of even one false positive. While mathematically simple, Bonferroni assumes test independence and becomes severely conservative when test conditions are correlated. The 16 conditions in our study (the same buildings tested across 4 history lengths) are strongly correlated. BH controls the False Discovery Rate (FDR)—the expected proportion of false discoveries among rejected hypotheses—providing much higher statistical power while maintaining rigorous false-positive control.

#### Q49: Does Model A utilize weather data? Does Model B utilize weather data?
**Answer:** Neither model utilizes concurrent weather data during the forecast week. Model A relies purely on historical donor diurnal averages; Model B relies on donor historical load profiles and static metadata. This was a deliberate experimental boundary: in real-world cold-start deployments, local weather forecasts are often noisy, unavailable, or require complex third-party API integrations. Testing whether metadata-driven donor transfer works *without* weather models establishes the true baseline capability of load-profile transfer.

#### Q50: How do you mathematically guarantee that Benjamini-Hochberg adjusted p-values are monotonic?
**Answer:** In standard BH step-up, raw $p$-values are sorted in ascending order: $p_{(1)} \le p_{(2)} \le \dots \le p_{(M)}$. Adjusted $p$-values are computed backward:
$$p_{\text{BH}, (i)} = \min\left(1.0, \; \min_{k \ge i} \left\{ \frac{M}{k} p_{(k)} \right\} \right)$$
Enforcing the cumulative minimum over $k \ge i$ guarantees that $p_{\text{BH}, (i)}$ is monotonically non-decreasing with respect to the sorted rank $i$. In our automated pipeline assertions (`STAT-3`), we explicitly sort by $p_{\text{raw}}$ ascending before asserting monotonicity.

---

# 8. Defense Cheat-Sheet & Formula Reference Table

### Core Mathematical Formulas

| Concept | Mathematical Formulation | Operational Boundary / Code Parameter |
| :--- | :--- | :--- |
| **Model A Synthesis** | $\hat{y}_{\text{Model A}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \bar{P}[k \pmod{24}]$ | $\bar{P}[h] = \frac{1}{|\mathcal{D}_A|} \sum \frac{\bar{p}_d[h]}{\mu_d}$ |
| **Model B Distance** | $D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$ | $D \in [0.0, 1.0]$. Pearson correlation over mask $\Omega$. |
| **Model B Synthesis** | $\hat{y}_{\text{Model B}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \left( \frac{1}{5} \sum_{j=1}^5 \hat{\mathbf{y}}_{d_j}^{\text{norm}}[k] \right)$ | Scaled unweighted average of Top-5. |
| **Paired Difference** | $\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$ | $\Delta < 0 \implies \text{Model B Superior}$. |
| **Wilcoxon Parameterization**| Asymptotic approximation with continuity correction | `scipy.stats.wilcoxon(deltas, zero_method='wilcox', correction=True, method='approx')` |
| **Bootstrap PRNG** | Independent PCG64 per condition index $m \in \{0, \dots, 15\}$ | `np.random.Generator(np.random.PCG64(42 + m))` |
| **Bootstrap CI** | Linear interpolation over 1,000 resampled building medians | 2.5th and 97.5th percentiles (`method='linear'`). |
| **Multiple Testing** | Benjamini-Hochberg Step-Up across $M=16$ | Monotonic rank-sorted order: $p_{\text{raw}} \le p_{\text{BH}} \le p_{\text{Bonf}} \le 1.0$. |

### Target Campus Retention Breakdown

| Campus | Total Buildings | Summer 2016 Passing | Autumn 2016 Passing | Winter 2017 Passing | Spring 2017 Passing | Operational Cause |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`Bull`** | 123 | 0 | 0 | 119 | 117 | Commissioned in 2017; completely unmetered in 2016. |
| **`Panther`** | 105 | 103 | 104 | 104 | 103 | Continuous operation across all seasons. |
| **`Robin`** | 52 | 52 | 52 | 51 | 49 | High reliability; near 100% completeness. |
| **`Bobcat`** | 35 | 25 | 26 | 0 | 16 | Sustained hardware meter outage in Jan 2017. |
| **Total** | **315** | **180** | **182** | **274** | **285** | **Total Longitudinal Instances: 921** |
