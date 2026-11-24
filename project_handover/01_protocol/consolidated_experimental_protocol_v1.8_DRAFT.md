# CONSOLIDATED EXPERIMENTAL PROTOCOL (VERSION 1.8 — FINAL SPECIFICATION DRAFT / REVIEW CANDIDATE)

**Project Title:** Cold-Start Energy Forecasting for New Buildings  
**Academic Context:** B.Tech Computer Science & Engineering (AI / ML) CA1  
**Document Status:** Consolidated Experimental Protocol Version 1.8 (Final Reconciled Specification Draft / Review Candidate)  
**Document Governance State:** **FINAL SPECIFICATION DRAFT (REVIEW CANDIDATE)**. This document synthesizes the ratified Version 1.7 baseline with all evaluator recommendations, Section 8 artifact contracts, and consistency audit decisions. Prepared for formal joint ratification by Member 1 and Member 2.  
**Implementation Constraint:** **STRICTLY HALTED**. Model implementation, eligibility roster generation, prediction loops, metric evaluation, Git commits, and pushes remain strictly unauthorized pending formal joint ratification by Member 1 and Member 2.

---
## 1. Problem Definition and Research Objectives

### 1.1 Problem Statement
When a newly constructed or retrofitted commercial building is commissioned, historical energy consumption meter readings are either absent or limited to a few days or weeks. Standard data-driven time-series models (e.g., autoregressive formulations, recurrent neural networks, gradient-boosted regression trees) typically rely on extensive longitudinal data (months to years) to capture annual seasonality and complex operational schedules. Under these **cold-start** conditions, severely limited historical data make conventional models unreliable or difficult to train effectively without overfitting or generating erratic projections.

### 1.2 Core Research Question
*Can historical energy load profiles transferred from an external, cross-site donor pool of established buildings—selected via static metadata and short-duration shape similarity—statistically outperform an unvarying global-average daily-profile baseline across limited calibration lengths (24h, 72h, 168h, 336h)?*

### 1.3 Experimental Scope
- **Forecast Horizon ($H_{\text{fc}}$):** Exactly 168 hours (7 continuous calendar days, Monday 00:00:00 through Sunday 23:00:00).
- **Evaluated Calibration History Lengths ($H_{\text{calib}}$):**
  - **1 Day (24 hours):** Immediate prior Sunday ($[T_0 - 24\text{h}, T_0)$).
  - **3 Days (72 hours):** Immediate prior Friday through Sunday ($[T_0 - 72\text{h}, T_0)$).
  - **7 Days (168 hours):** Immediate prior Monday through Sunday ($[T_0 - 168\text{h}, T_0)$).
  - **14 Days (336 hours):** Immediate prior two full weeks ($[T_0 - 336\text{h}, T_0)$).
- **Temporal Alignment:** All calibration windows immediately precede the forecast origin $T_0$, such that the calibration interval is $[T_0 - H, T_0)$ and the forecast interval is $[T_0, T_0 + 168\text{h})$.
- **Cross-Site Transfer Boundary:** Donor buildings and target buildings reside in strictly disjoint geographical sites. Under no circumstances may a donor building originate from a target site.

---

## 2. Dataset Context, Missing Readings, and Timestamp Semantics

### 2.1 Dataset Reference & Source Provenance
All experimental data derive from the **Building Data Genome Project 2 (BDG2)** electricity meter readings and associated building metadata:
- **Primary Meter Dataset:** `electricity_cleaned.csv` (174,977,911 bytes; SHA-256: `61d3fae5414e8615c441b8a95610816a70e70a6c6e75d506be130a08e123fa3b`; 17,544 hourly timestamps spanning 2016-01-01 00:00:00 to 2017-12-31 23:00:00 across 1,578 meters).
- **Metadata Reference:** `metadata.csv` (272,024 bytes; SHA-256: `18f886f34563a3d5483eaeb6434d2b27453ff5421eb5cf9d41334690c885fe77`; 1,636 building records detailing `building_id`, `site_id`, `primaryspaceusage`, `sqm`, and coordinates).
- **Meter Filtering:** Analysis is strictly restricted to electricity meters (`meter == 0`). Gas, water, solar, steam, and irrigation meters are entirely excluded.

### 2.2 Missing-Reading Semantics Clause
> [!IMPORTANT]
> **Neutral Unavailable-Observation Semantics:**  
> Missing values in `electricity_cleaned.csv` represent unobserved or filtered sensor readings, instrumentation outages, or holdout intervals. In accordance with Dataset Audit 3 and Protocol Correction Register V1.8, **missing readings must NOT be assumed to have originated from zero-consumption periods**.  
> In all data processing pipelines, missing values are preserved as neutral missing/unavailable indicators (`NaN` in memory, empty field `""` in serialized RFC 4180 CSVs). Imputation of zero or artificial filling is strictly forbidden unless explicitly mandated by internal gap interpolation rules in Section 6.1.

### 2.3 Timestamp Semantics Declaration: UNVERIFIED
> [!WARNING]
> **Operational Assumption on Time Semantics:**  
> The BDG2 publication indicates timestamps reflect local standard time (LST) without daylight saving adjustments. In the absence of independent cross-site instrumentation verification, **this protocol explicitly designates all timestamp semantics as an UNVERIFIED operational assumption**.  
> To eliminate any risk of artificial temporal leakage or phase distortion, **no manual UTC conversion or daylight saving shift is applied**. All calculations utilize raw native timestamps as indexed in `electricity_cleaned.csv`.

---

## 3. Site-Level Partition and Distinct Donor Pools

### 3.1 Strict Site-Level Holdout Split & Verified Donor Inventory
The 19 BDG2 sites comprising 1,578 electricity meters are strictly partitioned into 4 target campuses and 15 donor campuses:
- **Target Sites (4 Campuses, 315 Buildings Total):**
  - `Bull` ($N = 123$)
  - `Panther` ($N = 105$)
  - `Robin` ($N = 52$)
  - `Bobcat` ($N = 35$)
- **Verified Donor Sites (15 Campuses, Exactly 1,263 Electricity Buildings Total):**  
  As verified in Dataset Audit 1, the donor inventory is:
  - `Bear` ($N = 92$)
  - `Cockatoo` ($N = 117$)
  - `Crow` ($N = 5$)
  - `Eagle` ($N = 106$)
  - `Fox` ($N = 137$)
  - `Gator` ($N = 74$)
  - `Hog` ($N = 152$)
  - `Lamb` ($N = 146$)
  - `Moose` ($N = 13$)
  - `Mouse` ($N = 7$)
  - `Peacock` ($N = 45$)
  - `Rat` ($N = 305$)
  - `Shrew` ($N = 9$)
  - `Swan` ($N = 19$)
  - `Wolf` ($N = 36$)  
  *(Note: Erroneous references to phantom site `Tiger` are permanently removed; verified total is exactly $1,263$ across 15 sites).*

### 3.2 Separation of Initial Donor Pools (Model A vs. Model B)
Because Model A does not utilize categorical metadata while Model B requires categorical space usage and floor area, their candidate donor denominators are strictly decoupled:
1. **Model A Initial Donor Pool ($N_{\text{donor, initial, Model A}} = 1,263$ Buildings):**
   - Purely time-series-driven baseline transferring an unweighted global diurnal shape.
   - All 1,263 electricity buildings from the 15 donor sites form the candidate pool.
   - The 19 buildings from site `Swan` lacking space-usage metadata are included and evaluated strictly on meter completeness.
2. **Model B Initial Donor Pool ($N_{\text{donor, initial, Model B}} = 1,244$ Buildings):**
   - Model B computes categorical usage mismatch $d_{\text{usage}}$ and gross floor area distance $d_{\text{area}}$.
   - The initial candidate pool consists of exactly the **1,244 buildings** possessing valid, non-null, non-empty, and non-whitespace `primaryspaceusage` strings across the 15 donor sites (excluding the 19 Swan buildings).
   - Finite positive gross floor area ($\text{sqm} > 0$) is evaluated as an explicit subsequent operational filter; buildings failing this check cannot enter similarity ranking.
   - The initial pool count ($N=1,244$) is strictly distinguished from the actual eligible donor count $N_{\text{donor, eligible, Model B}}(T_0, H)$ that survives all template, vector, and overlap gates at each specific forecast origin.

### 3.3 Usage Metadata Validation Standard
- **Missing Value Rule:** A usage string is declared invalid if it is missing (`NaN`), empty `""`, or contains only whitespace (`s.strip() == ""`).
- **Exact String Matching:** Model B computes usage mismatch using exact string identity:
  $$d_{\text{usage}} = \mathbb{I}(\text{usage}_{\text{target}} \neq \text{usage}_d)$$
  No ad-hoc semantic grouping or manual cross-category pooling is permitted.

### 3.4 Temporal Isolation and Leakage Prevention
For any seasonal forecast origin $T_0$:
- **Target Boundary:** Target building readings are accessible **strictly within the calibration window $[T_0 - H, T_0)$**. Readings at or after $T_0$ are hidden ground truth.
- **Donor Boundary:** Donor building readings are accessible **strictly within the 4-week donor window $W_{\text{donor}} = [T_0 - 672\text{h}, T_0)$**. Readings at or after $T_0$ are completely inaccessible.
- **No Future Information:** Under no circumstance may donor or target data from $t \ge T_0$ inform candidate selection, template construction, scaling, or interpolation. Any attempt to slice data at $t \ge T_0$ triggers a fatal `TemporalLeakageError`.

---

## 4. Seasonal Forecast Origins and Common Target Cohorts

### 4.1 Four Seasonal Forecast Origins
To evaluate operational robustness across varying annual conditions, four mid-season Monday origins are established at 00:00:00:
- **Summer 2016:** `2016-07-18 00:00:00`
- **Autumn 2016:** `2016-10-17 00:00:00`
- **Winter 2017:** `2017-01-16 00:00:00`
- **Spring 2017:** `2017-04-17 00:00:00`

Tentative early-month origins (`2016-07-04`, `2016-10-03`, `2017-01-09`, `2017-04-03`) are permanently discarded.

### 4.2 Target Eligibility and Common Cohort Rules
For a given seasonal origin $T_0$, a target building $b$ is admitted to the **Seasonal Common Target Cohort** if and only if it satisfies all of the following requirements:
1. **Forecast Horizon Ground-Truth Completeness ($\ge 80\%$):** Must possess at least 80% valid (non-null, non-negative, finite) readings in $[T_0, T_0 + 168\text{h})$:
   $$\text{Valid Forecast Readings} \ge \lceil 168 \times 0.80 \rceil = 135 / 168 \quad (80.36\%)$$
2. **Universal Target Calibration Completeness ($\ge 95\%$ across all four history lengths):** Must possess at least 95% valid readings across **all four** calibration lengths simultaneously:
   - **1 Day (24 hours):** $\ge \lceil 24 \times 0.95 \rceil = 23 / 24$ valid readings ($95.83\%$)
   - **3 Days (72 hours):** $\ge \lceil 72 \times 0.95 \rceil = 69 / 72$ valid readings ($95.83\%$)
   - **7 Days (168 hours):** $\ge \lceil 168 \times 0.95 \rceil = 160 / 168$ valid readings ($95.24\%$)
   - **14 Days (336 hours):** $\ge \lceil 336 \times 0.95 \rceil = 320 / 336$ valid readings ($95.24\%$)
3. **Common Cohort Principle:** Target building eligibility is established once per season across all calibration lengths. This guarantees that evaluation comparisons across history lengths within a season are evaluated on an identical cohort and are never confounded by sample composition shifts.

### 4.3 Verified Target Cohort Counts (Denominator: 315 Target Buildings)
Empirical verification against `electricity_cleaned.csv` confirms the following seasonal common target cohorts:

| Seasonal Origin ($T_0$) | Forecast Horizon ($H_{\text{fc}}$) | Cal 24h ($\ge 23$) | Cal 72h ($\ge 69$) | Cal 168h ($\ge 160$) | Cal 336h ($\ge 320$) | All 4 Cal ($\ge 95\%$) | Forecast GT ($\ge 135$) | **Common Target Cohort** | Cohort Retention |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Summer 2016** (`2016-07-18`) | 2016-07-18 to 2016-07-24 | 303 | 303 | 303 | 180 | 180 | 302 | **180 / 315** | **57.14%** |
| **Autumn 2016** (`2016-10-17`) | 2016-10-17 to 2016-10-23 | 183 | 183 | 182 | 182 | 182 | 305 | **182 / 315** | **57.78%** |
| **Winter 2017** (`2017-01-16`) | 2017-01-16 to 2017-01-22 | 276 | 276 | 276 | 274 | 274 | 276 | **274 / 315** | **86.98%** |
| **Spring 2017** (`2017-04-17`) | 2017-04-17 to 2017-04-23 | 292 | 291 | 287 | 286 | 286 | 293 | **285 / 315** | **90.48%** |

#### Verified Empirical Site-Level Retention Breakdown:
- **Summer 2016 ($N = 180$):** `Panther` 103/105; `Robin` 52/52; `Bobcat` 25/35; `Bull` 0/123 (unmetered in 2016).
- **Autumn 2016 ($N = 182$):** `Panther` 104/105; `Robin` 52/52; `Bobcat` 26/35; `Bull` 0/123 (unmetered in 2016).
- **Winter 2017 ($N = 274$):** `Bull` 119/123; `Panther` 104/105; `Robin` 51/52; `Bobcat` 0/35 (meter outage in Jan 2017).
- **Spring 2017 ($N = 285$):** `Bull` 117/123; `Panther` 103/105; `Robin` 49/52; `Bobcat` 16/35.
- **Total Longitudinal Passing Target Instances:** Exactly **921 building-season instances** ($180 + 182 + 274 + 285 = 921$). Failing instances total exactly **339 instances** ($921 + 339 = 1,260$).

---

## 5. Model A: Global-Average Daily-Profile Baseline

### 5.1 Donor Eligibility Criteria for Model A
A donor building $d$ from the 1,263 initial donor pool is eligible for the Model A donor set $\mathcal{D}_A$ at origin $T_0$ if and only if:
1. **Donor Window Completeness:** Possesses $\ge 605 / 672$ valid readings in $[T_0 - 672\text{h}, T_0)$ ($\ge 90.03\%$).
2. **Diurnal Hourly Coverage:** Must have at least one valid reading for every hour of the day:
   $$|K_{d, h}| \ge 1, \quad \forall h \in \{0, 1, \dots, 23\}$$
   where $K_{d, h}$ is the set of observed timestamps in $[T_0 - 672\text{h}, T_0)$ corresponding to hour-of-day $h$.
3. **Finite Positive Profile Mean:** The unnormalized 24-hour mean profile:
   $$\bar{p}_d[h] = \frac{1}{|K_{d, h}|} \sum_{t \in K_{d, h}} y_d[t]$$
   must have a finite and strictly positive overall mean:
   $$\mu_d = \frac{1}{24} \sum_{h=0}^{23} \bar{p}_d[h] > 0$$
   If $\mu_d \le 0$ or non-finite, donor $d$ is disqualified.

#### Verified Empirical Model A Donor Counts:
Empirical audit confirms the seasonal eligible Model A donor counts ($|\mathcal{D}_A|$):
- **Summer 2016:** **1,146 donors**
- **Autumn 2016:** **1,138 donors**
- **Winter 2017:** **1,160 donors**
- **Spring 2017:** **1,161 donors** (Includes site `Swan` donors, which commissioned in early 2017).

### 5.2 Mathematical Formulation
1. **Individual Donor Normalization:** Each eligible donor's 24-hour profile is normalized to unit mean:
   $$\tilde{p}_d[h] = \frac{\bar{p}_d[h]}{\mu_d}, \quad \forall h \in \{0, \dots, 23\}$$
2. **Global Diurnal Shape Aggregation:** The normalized profiles are averaged across all eligible donors $d \in \mathcal{D}_A$:
   $$\bar{P}_{\text{global}}[h] = \frac{1}{|\mathcal{D}_A|} \sum_{d \in \mathcal{D}_A} \tilde{p}_d[h]$$
   - *Defensive Guard:* If $|\mathcal{D}_A| = 0$, Model A cannot generate a forecast; raise fatal `EmptyDonorPoolError`.
3. **Target Calibration Mean:** For target building $b$ with calibration history length $H \in \{24, 72, 168, 336\}$, compute the target's observed mean:
   $$\mu_{\text{target}, b}^{(H)} = \frac{1}{|\mathcal{T}_{\text{calib}, b}|} \sum_{t \in \mathcal{T}_{\text{calib}, b}} y_b[t]$$
   If $\mu_{\text{target}, b}^{(H)} \le 0$ or non-finite, Model A cannot generate a forecast; the building is declared invalid.
4. **Forecast Generation:** For forecast hour $t \in [T_0, T_0 + 168\text{h})$ with hour-of-day $h(t) \in \{0, \dots, 23\}$:
   $$\hat{y}_{\text{Model A}, b}[t] = \mu_{\text{target}, b}^{(H)} \times \bar{P}_{\text{global}}[h(t)]$$

### 5.3 Baseline Limitations
Model A produces an identical repeated diurnal shape across all 7 days of the forecast horizon. It cannot differentiate weekdays from weekends, nor can it adjust its profile based on space usage, facility size, or short-term operational dynamics.

---

## 6. Model B: Similarity-Based Historical Donor Transfer

### 6.1 Initial Candidate Pool and Prediction Template Construction
- **Initial Candidate Pool Denominator:** Exactly **1,244 donor buildings** from the 15 donor sites with valid, non-null, non-empty, and non-whitespace `primaryspaceusage`.
- **Subsequent Area Filter:** Finite, strictly positive gross floor area ($\text{sqm}_d > 0$) is evaluated as an explicit subsequent operational filter; buildings failing this check cannot enter similarity ranking.
- **Window:** $W_{\text{donor}} = [T_0 - 672\text{h}, T_0)$ (4 weeks, 672 hours).
- **Structure:** 168 weekday-hour bins $(d, h)$ indexed linearly from $k = 0$ (Monday 00:00) to $k = 167$ (Sunday 23:00):
  $$k = 24 \cdot d + h, \quad d \in \{0, \dots, 6\}, \; h \in \{0, \dots, 23\}$$
- **Bin Aggregation:** Arithmetic mean of observed readings:
  $$\hat{y}_d(k) = \frac{1}{|K_k|} \sum_{t \in K_k} y_d[t]$$
- **Completeness & Interpolation Rules:**
  - Donor must have $\ge 605 / 672$ valid readings in $W_{\text{donor}}$ ($\ge 90.03\%$).
  - **Internal Gaps Only:** Linear interpolation is permitted **only for internal gaps of 1 or 2 consecutive missing bins** ($|K_k| = 0$).
  - **Strict Neighbor Requirement:** Both neighboring bins immediately bounding the gap must be valid and non-null.
  - **No Extrapolation:** Extrapolation at sequence edges is strictly prohibited.
  - **Linear Sequence (No Circular Wrapping):** The week is treated as a strictly **linear sequence** from Monday 00:00 ($k=0$) to Sunday 23:00 ($k=167$). **Interpolation across the Sunday-to-Monday boundary is strictly forbidden.** A missing bin at $k=0$ or $k=167$ cannot be interpolated using the other end of the week.
- **Finite Template Values and Positive Mean Requirement:**
  - After aggregation and gap interpolation, **all 168 completed template values $\hat{y}_d[k]$ must be finite** ($\hat{y}_d[k] \in \mathbb{R}$, no NaN, no $\pm\infty$).
  - The weekly template mean:
    $$\mu_{\text{template}, d} = \frac{1}{168} \sum_{k=0}^{167} \hat{y}_d[k]$$
    must be **finite and strictly positive** ($\mu_{\text{template}, d} > 0$).
  - If any slot remains empty or non-finite, or if $\mu_{\text{template}, d} \le 0$, the donor is disqualified.
- **Normalization:** $\hat{\mathbf{y}}_d^{\text{norm}} = \frac{\hat{\mathbf{y}}_d}{\mu_{\text{template}, d}}$.

### 6.2 Similarity-Vector Construction and 336-Hour Folding
Both target building $b$ and candidate donor $d$ extract their similarity vectors $\mathbf{v}^{(H)}$ from **raw time-series observations in the identical temporal interval $[T_0 - H, T_0)$**:
1. **1 Day (24h):** Sunday readings $[T_0 - 24\text{h}, T_0)$, raw hourly sequence ($\text{dim} = 24$).
2. **3 Days (72h):** Friday through Sunday $[T_0 - 72\text{h}, T_0)$, raw hourly sequence ($\text{dim} = 72$).
3. **7 Days (168h):** Full prior week Monday through Sunday $[T_0 - 168\text{h}, T_0)$, raw hourly sequence ($\text{dim} = 168$).
4. **14 Days (336h) — Weekday-Hour Averaging (Folding):**
   - The two-week period $[T_0 - 336\text{h}, T_0)$ is folded into a 168-dimensional weekday-hour vector ($\text{dim} = 168$).
   - For weekday $d \in \{0, \dots, 6\}$ and hour $h \in \{0, \dots, 23\}$, let $t_1$ be the timestamp in Week 1 ($[T_0 - 336\text{h}, T_0 - 168\text{h})$) and $t_2$ be the timestamp in Week 2 ($[T_0 - 168\text{h}, T_0)$).
   - **Strict Folding Rule:**
     $$v[24 \cdot d + h] = \begin{cases} \frac{y[t_1] + y[t_2]}{2}, & \text{if both } y[t_1] \text{ and } y[t_2] \text{ are valid and finite} \\ \text{NaN}, & \text{otherwise} \end{cases}$$
   - **No Single-Week Fallback:** If either week is missing at $(d, h)$, the folded slot is preserved as `NaN`. Single-week substitution is strictly forbidden.
- **Missing Value Handling in Similarity Vectors:** No interpolation or imputation is permitted on similarity vectors. Native missing values (`NaN`) are preserved and handled downstream via pairwise complete observation masks.

### 6.3 Floor-Area and Metadata Eligibility Filter
- **Target Floor Area Gate:** The target building must have a finite, strictly positive gross floor area ($\text{sqm}_{\text{target}} > 0$). If $\text{sqm}_{\text{target}} \le 0$ or missing, floor area distance cannot be computed, and Model B cannot evaluate the target building.
- **Donor Floor Area Gate:** Candidate donor must possess finite, strictly positive gross floor area ($\text{sqm}_d > 0$). If $\text{sqm}_d \le 0$ or missing, the donor is excluded from ranking.

### 6.4 Pairwise Overlap and Distance Calculation
For candidate donor $d$ surviving template and metadata filtering, evaluate pairwise similarity against target building $b$ over dimension $L = \text{dim}(\mathbf{v}^{(H)})$:
1. **Mutual Valid Reading Mask ($\Omega$):**
   $$\Omega = \left\{ i \in \{0, \dots, L-1\} \mid \mathbf{v}_{\text{target}}[i] \text{ is finite} \land \mathbf{v}_d[i] \text{ is finite} \right\}$$
2. **50% Pairwise Overlap Gate:**
   $$\|\Omega\| \ge 0.50 \times L$$
   - 24h: $\|\Omega\| \ge 12$
   - 72h: $\|\Omega\| \ge 36$
   - 168h: $\|\Omega\| \ge 84$
   - 336h: $\|\Omega\| \ge 84$
   If $\|\Omega\| < 0.50 \times L$, donor $d$ is excluded from ranking.
3. **Three-Component Distance Formulation:**
   - **Usage Distance ($w_{\text{usage}} = 0.50$):**
     $$d_{\text{usage}} = \mathbb{I}(\text{usage}_{\text{target}} \neq \text{usage}_d) \in \{0.0, 1.0\}$$
   - **Floor Area Distance ($w_{\text{area}} = 0.25$):**
     $$d_{\text{area}} = \min\left(1.0, \; \frac{|\ln(\text{sqm}_{\text{target}}) - \ln(\text{sqm}_d)|}{\ln(10)}\right)$$
   - **Shape Distance ($w_{\text{shape}} = 0.25$):**
     Pearson correlation $r(\mathbf{v}_{\text{target}, \Omega}, \mathbf{v}_{d, \Omega})$ computed over mutual mask $\Omega$:
     $$d_{\text{shape}} = \begin{cases} \frac{1 - r}{2}, & \text{if } \sigma_{\text{target}, \Omega}^2 > 0 \text{ and } \sigma_{d, \Omega}^2 > 0 \\ 1.0, & \text{if } \sigma_{\text{target}, \Omega}^2 = 0 \text{ or } \sigma_{d, \Omega}^2 = 0 \text{ (zero variance)} \end{cases}$$
   - **Composite Distance:**
     $$D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$$
   *(Cosine similarity and inverse-distance weighting are strictly prohibited).*
4. **Distance Finiteness Gate:** All three distance components and composite distance $D(b, d)$ must be finite ($D \in [0.0, 1.0]$). If any component is `NaN` or non-finite, donor $d$ is disqualified from ranking.

### 6.5 Deterministic Top-5 Selection (Option B) & Fewer-Than-Five Rule
1. **Deterministic Tie-Breaking (Option B):**
   Candidate donors surviving all eligibility gates are sorted in ascending order using strict IEEE 754 64-bit float total order without decimal rounding:
   $$\text{Sort Key} = \Big( D(b, d), \; \mathbb{I}(\text{usage}_d \neq \text{usage}_{\text{target}}), \; \text{building\_id}_d \Big)$$
   - Primary: Composite distance $D(b, d)$ (smaller is closer).
   - Secondary: Exact space usage match ($0$ before $1$).
   - Tertiary: Alphanumeric ascending sort on `building_id` string.
2. **Fewer-Than-Five-Donors Rule:**
   - If after applying all template gates, area gates, overlap thresholds, and distance finiteness checks, **fewer than five eligible donors remain** for a target building/season/history combination ($|\mathcal{D}_{\text{eligible, ranked}}| < 5$), **Model B cannot generate a valid forecast**.
   - The prediction for that building is declared **ineligible/invalid**.
   - **Silent reduction of $k$ below 5 is strictly forbidden.**

### 6.6 Forecast Synthesis
Let $\{d_1, \dots, d_5\}$ be the top-5 selected donors.
1. **Ensemble Template Averaging:**
   $$\hat{\mathbf{y}}_{\text{ensemble}}^{\text{norm}}[k] = \frac{1}{5} \sum_{j=1}^5 \hat{\mathbf{y}}_{d_j}^{\text{norm}}[k], \quad \forall k \in \{0, \dots, 167\}$$
2. **Target Calibration Mean Scaling:**
   Using the observed target calibration mean $\mu_{\text{target}, b}^{(H)}$ over $[T_0 - H, T_0)$:
   $$\hat{y}_{\text{Model B}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \hat{\mathbf{y}}_{\text{ensemble}}^{\text{norm}}[k], \quad \forall k \in \{0, \dots, 167\}$$

---
## 7. Evaluation Metrics and Statistical Testing

### 7.1 Pointwise Performance Metrics
For each evaluated building $b$ over mutual observed forecast hours $t \in \mathcal{T}_{\text{eval}, b}$ ($|\mathcal{T}_{\text{eval}, b}| \ge 135$):
- **Mean Absolute Error (MAE):**
  $$\text{MAE}_b = \frac{1}{|\mathcal{T}_{\text{eval}, b}|} \sum_{t \in \mathcal{T}_{\text{eval}, b}} |y_b[t] - \hat{y}_b[t]|$$
- **Root Mean Squared Error (RMSE):**
  $$\text{RMSE}_b = \sqrt{\frac{1}{|\mathcal{T}_{\text{eval}, b}|} \sum_{t \in \mathcal{T}_{\text{eval}, b}} (y_b[t] - \hat{y}_b[t])^2}$$

### 7.2 Exact nMAE Formulation & Edge-Case Handling
- **Building-Level Mean Actual Consumption:**
  $$\bar{y}_b = \frac{1}{|\mathcal{T}_{\text{eval}, b}|} \sum_{t \in \mathcal{T}_{\text{eval}, b}} y_b[t]$$
  computed over the *exact same valid forecast timestamps* $\mathcal{T}_{\text{eval}, b}$ used for $\text{MAE}_b$.
- **Building-Level Normalized MAE (nMAE):**
  $$\text{nMAE}_b = \frac{\text{MAE}_b}{\bar{y}_b}$$
- **Comparative Cohort Macro-Averaged nMAE:**
  To ensure consistent, unbiased comparative performance evaluation between models, macro-averaged nMAE for both Model A and Model B is calculated across the identical actual paired cohort $S_{\text{paired}}$:
  $$\overline{\text{nMAE}}_{\text{Model A}} = \frac{1}{|S_{\text{valid, nMAE}}|} \sum_{b \in S_{\text{valid, nMAE}}} \text{nMAE}_{\text{Model A}, b}, \quad \overline{\text{nMAE}}_{\text{Model B}} = \frac{1}{|S_{\text{valid, nMAE}}|} \sum_{b \in S_{\text{valid, nMAE}}} \text{nMAE}_{\text{Model B}, b}$$
  where $S_{\text{valid, nMAE}} = \{b \in S_{\text{paired}} \mid \bar{y}_b > 0 \text{ and } \bar{y}_b \text{ is finite}\}$. If $|S_{\text{valid, nMAE}}| = 0$, macro-averaged nMAE is reported as `NaN`.
- **Zero / Non-Positive Actual Mean Handling:**
  If $\bar{y}_b \le 0.0$ or is non-finite, $\text{nMAE}_b$ is **mathematically undefined**. Division by zero, adding arbitrary small constants ($\epsilon$), or silent clipping is strictly prohibited. Any such building in $S_{\text{paired}}$ is assigned metric status `UNDEFINED_NMAE`, reported with `nmae = NaN`, and excluded from the macro-average denominator (tracked via `n_undef_nmae` in the condition summary). However, its MAE and RMSE remain fully valid, finite, and included in paired comparisons.

### 7.3 Paired Evaluation Cohort Definition & Three-Level Eligibility Distinction
To ensure scientific validity and eliminate ambiguity, this protocol establishes a strict three-level eligibility hierarchy:

1. **Level 1 — Forecast-Generation Eligibility (Pre-Execution Preconditions):**
   Determines whether a model can emit a forecast for a target building $b$ at forecast origin $T_0$ with calibration history length $H$:
   - **Model A:** Target calibration mean must be strictly positive and finite ($\mu_{\text{target}, b}^{(H)} > 0$).
   - **Model B:** Target building must possess a valid, non-empty space usage string, positive floor area ($\text{sqm}_{\text{target}} > 0$), and retain at least five eligible ranked donors ($|\mathcal{D}_{\text{eligible, ranked}}| \ge 5$) after all template, area, and overlap gates.
   - *Failure Consequence:* If Level 1 criteria fail, the model cannot generate a forecast. The pipeline must emit all 168 hourly rows with `predicted = NaN`, assigned diagnostic status `INVALID_PREDICTION`.

2. **Level 2 — Forecast-Metric Validity (Post-Prediction Evaluation):**
   Determines whether generated forecasts contain sufficient mutual overlap with ground-truth actual observations:
   - Requires at least 135 mutual valid forecast hours ($|\mathcal{T}_{\text{eval}, b}| \ge 135$, the 80% coverage threshold).
   - If $|\mathcal{T}_{\text{eval}, b}| < 135$, metrics are undefined; assigned diagnostic status `INSUFFICIENT_FORECAST_COVERAGE` (or `INVALID_PREDICTION` if all 168 predictions were unavailable), and `mae`, `rmse`, `nmae`, and `mean_actual` are serialized as `NaN`.
   - If $|\mathcal{T}_{\text{eval}, b}| \ge 135$ and $\bar{y}_b > 0$, assigned diagnostic status `VALID` (all metrics finite).
   - If $|\mathcal{T}_{\text{eval}, b}| \ge 135$ and $\bar{y}_b \le 0$, assigned diagnostic status `UNDEFINED_NMAE` (`mae` and `rmse` finite, `nmae = NaN`).

3. **Level 3 — Statistical Paired-Evaluation Eligibility (Cross-Model Inference):**
   Determines whether target building $b$ qualifies for paired comparative evaluation between Model A and Model B in condition $(s, H)$:
   - **Qualification Criterion:** A target building qualifies for paired statistical evaluation in condition $(s, H)$ if and only if **both Model A and Model B produce finite MAE** (i.e. both models attain diagnostic metric status in `{'VALID', 'UNDEFINED_NMAE'}`).
   - **Paired Cohort Formulation:**
     $$S_{\text{paired}} = S_{\text{valid, Model A}} \cap S_{\text{valid, Model B}} = \{ b \in S_{\text{target, common}} \mid \text{isfinite}(\text{MAE}_{\text{Model A}, b}) \land \text{isfinite}(\text{MAE}_{\text{Model B}, b}) \}$$
   - **Independent Reporting Rule:** The protocol **does not assume** that $S_{\text{paired}}$ is identical to $S_{\text{target, common}}$. The actual paired count $N_{\text{paired}} = |S_{\text{paired}}|$ must be tracked and reported independently for every season and history length in `n_paired`.
   - **Strict Cohort Symmetry:** All comparative summary metrics for both models—specifically comparative mean MAE, median MAE, mean RMSE, median RMSE, and macro-averaged nMAE—must be calculated strictly over the **exact same actual paired cohort $S_{\text{paired}}$**. Calculating one model's comparative performance metrics over an unshared cohort or an unmatched building subset is strictly prohibited.

### 7.4 Statistical Testing & Multiple Comparisons Correction

1. **Common Timestamp Mask:**  
   For every building $b \in S_{\text{paired}}$, Model A and Model B forecasts are evaluated against ground truth $y_b[t]$ using the **identical timestamp mask**:
   $$\mathcal{T}_{\text{eval}, b} = \{ t \in \{0, \dots, 167\} \mid \text{valid}(y_b[t]) \land \text{valid}(\hat{y}_{\text{Model A}, b}[t]) \land \text{valid}(\hat{y}_{\text{Model B}, b}[t]) \}$$
   where $\text{valid}(x) \iff \text{isfinite}(x) \land x \ge 0.0$. This guarantees that paired error differences reflect model algorithmic differences rather than disparate evaluation windows.

2. **Deterministic Paired Wilcoxon Signed-Rank Test:**  
   Evaluated on building-level paired MAE differences across $S_{\text{paired}}$:
   $$\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$$
   tested at significance level $\alpha = 0.05$.
   - **Directional Interpretation:** $\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$. A negative difference ($\Delta_b < 0$) indicates Model B has lower MAE (Model B superior). A positive difference ($\Delta_b > 0$) indicates Model A has lower MAE (Model A superior).
   - **Hypothesis Formulation & Symmetry Assumption:** Evaluates null hypothesis $H_0: \theta = 0$ versus two-sided alternative $H_1: \theta \neq 0$, where $\theta$ is the median of Walsh averages, under the assumption that the distribution of $\Delta_b$ is symmetric about zero.
   - **Zero Differences Handling:** Zero paired differences ($\Delta_b = 0.0$) are discarded per the original Wilcoxon (1945) method (`zero_method='wilcox'`), reducing the effective sample size to $N_r = N_{\text{paired}} - n_{\text{zero}}$. Pratt's zero-handling method (`zero_method='pratt'`) is strictly prohibited.
   - **Tied Differences Handling:** Absolute differences $|\Delta_b|$ are ranked in ascending order. Ties in $|\Delta_b|$ are assigned average ranks.
   - **Sample Size Edge Cases & Method Specification:**
     - **Empty Paired Cohort ($N_{\text{paired}} = 0$):** No paired test can be performed. The test statistic and $p$-value are reported as **undefined (`NaN`)** (`wilcoxon_stat = NaN, p_raw = NaN`). No bootstrap CI is computed (reported as `[NaN, NaN]`).
     - **All-Zero Differences ($N_{\text{paired}} > 0$ and $N_r = 0$):** If all paired differences in a non-empty cohort are exactly zero, no rank test is computed, and the test reports **$W = 0.0, p = 1.0$**. The bootstrap median-difference interval is $[0.0, 0.0]$.
     - **Non-Zero Effective Sample Size ($N_r \ge 1$):** Always use asymptotic normal approximation with continuity correction:
       ```python
       deltas = mae_model_b - mae_model_a
       scipy.stats.wilcoxon(
           deltas,
           alternative='two-sided',
           zero_method='wilcox',
           correction=True,
           method='approx'
       )
       ```
     - **Academic Caveat on Normal Approximation:** It is formally acknowledged that the normal approximation can be inaccurate for small sample sizes, particularly when ties occur. The resulting $p$-values are asymptotic normal approximations and are not described as exact.
     - **Pinned Dependencies:** `scipy==1.11.4`, `numpy==1.26.4`.

3. **Reproducible Non-Parametric Bootstrap Confidence Intervals:**  
   Confidence intervals (95%) for median paired differences are computed by resampling entire buildings with replacement:
   - **Resampling Unit:** Entire buildings $b \in S_{\text{paired}}$ are resampled with replacement. Resampling individual hourly readings is strictly forbidden.
   - **RNG Specification:** Independent Generator per experimental condition initialized with PCG64:
     ```python
     rng = np.random.Generator(np.random.PCG64(42 + condition_index))
     ```
   - **Iterations & Sampling Procedure:** Exactly $B = 1,000$ bootstrap iterations. In each iteration $k \in \{1, \dots, 1000\}$, draw a sample of $N_{\text{paired}}$ building indices with replacement using `rng.choice(N_paired, size=N_paired, replace=True)`, and compute the median paired MAE difference $\hat{\theta}^*_k = \text{median}(\Delta_b^*)$.
   - **Percentile Calculation Convention:** Empirical 2.5th and 97.5th percentiles of the 1,000 bootstrap replicate medians are calculated using standard **linear interpolation** (`method='linear'` in NumPy $\ge 1.22.0$, corresponding to Hyndman & Fan Type 7):
     $$\text{CI}_{95\%} = \Big[ \text{np.percentile}(\hat{\boldsymbol{\theta}}^*, 2.5, \text{method='linear'}), \; \text{np.percentile}(\hat{\boldsymbol{\theta}}^*, 97.5, \text{method='linear'}) \Big]$$
   - BCa (Bias-Corrected and Accelerated) bootstrap is permanently rejected.

4. **Multiple Testing Correction Across the Complete 16-Comparison Family:**  
   The experimental matrix comprises a complete family of exactly $M = 16$ planned pairwise hypothesis tests (4 seasons $\times$ 4 calibration lengths).
   - **Handling Unavailable Comparisons ($N_{\text{paired}} = 0$):**  
     If $N_{\text{paired}} = 0$, $p_{\text{raw}} = \text{NaN}$. For multiplicity adjustment across the fixed $M = 16$ family, this unavailable comparison receives a conservative placeholder of $p = 1.0$, resulting in reported adjusted values:
     $$p_{\text{BH}} = 1.0, \quad p_{\text{Bonf}} = 1.0$$
   - **Bonferroni Adjustment ($N_{\text{paired}} > 0$):**  
     $$p_{\text{Bonf}} = \min(1.0, \; 16 \times p_{\text{raw}})$$
   - **Benjamini-Hochberg (BH) False Discovery Rate (FDR) Adjustment:**  
     BH adjustment is computed across all 16 family members simultaneously:
     1. Construct family vector $\{p_1, \dots, p_{16}\}$ (unavailable tests take $1.0$).
     2. Sort all 16 values in ascending order: $p_{(1)} \le p_{(2)} \le \dots \le p_{(16)}$.
     3. Compute unconstrained values: $q_{(i)} = \min\left(1.0, \; \frac{16}{i} p_{(i)}\right)$.
     4. Enforce step-up monotonicity: $p_{\text{BH}, (i)} = \min_{j \ge i} q_{(j)}$.
     5. Map $p_{\text{BH}, (i)}$ back to respective conditions. Monotonicity holds strictly in rank-sorted order, not chronological row order.

### 7.5 Formal Statistical Clustering and Dependence Limitations
> [!WARNING]
> **Within-Site Clustering & Dependence Limitation:**  
> All 315 target buildings are clustered within only four geographic campuses (`Bull`, `Panther`, `Robin`, `Bobcat`). Shared weather shocks, campus operational calendars, and local utility dynamics induce cross-building correlation among facilities situated on the same campus.  
> 
> This spatial and institutional clustering directly impacts both inferential procedures:
> 1. **Building-Level Wilcoxon Test:** Positive within-site correlation inflates effective precision, which can lead to anti-conservative test statistics and understated $p$-values.
> 2. **Building-Level Bootstrap CIs:** Resampling entire buildings preserves intra-building temporal autocorrelation, but does not account for cross-building within-site correlation.
> 
> **Scientific Interpretation Boundary:** Neither the Wilcoxon $p$-values nor the bootstrap confidence intervals should be interpreted as definitive evidence of independent cross-site generalizability. Both must be strictly interpreted as descriptive within-sample comparisons across the four evaluated campus cohorts.

---
## 8. Data Interface Contracts and File-Level Schemas (Amended for V1.8)

### 8.0 Canonical Artifact Inventory, Path Authority, and Interface Responsibilities
This protocol establishes the canonical output paths, artifact granularities, and interface boundaries for all generated artifacts. The directory paths defined below are the supreme authoritative specifications for the project; implementation scripts must conform to these paths and responsibilities.

#### Canonical Artifact Inventory:
| Artifact Name | Canonical File Path | Expected Row Count | Granularity / Entity | Interface Responsibility |
| :--- | :--- | :---: | :--- | :--- |
| **Building Eligibility Roster** | `artifacts/eligibility/building_eligibility_roster.csv` | **1,260** | One row per `(building_id, season)` | Target cohort filtering and seasonal admission flags |
| **Hourly Forecast Predictions** | `outputs/predictions/predictions.csv` | **1,237,824** | One row per `(season, history_days, model, building_id, timestamp)` | Hourly point forecasts and ground-truth consumption across Common Target Cohort |
| **Building-Level Performance Metrics** | `outputs/metrics/metrics.csv` | **7,368** | One row per `(season, history_days, model, building_id)` | Granular error metrics, sample coverage, and four-tier diagnostic status flags |
| **Condition-Level Statistical Tests** | `outputs/metrics/statistical_tests.csv` | **16** | One row per `(season, history_days)` | Condition summaries, paired Wilcoxon signed-rank tests, bootstrap CIs, and multiplicity adjustments |
| **Operational Failure Log** | `outputs/logs/pipeline_failures.log` | *Dynamic* | Execution events / stack traces | Runtime exceptions, pipeline faults, and unhandled batch errors |

#### Architectural Authority & CLI Interface Responsibilities:
- **Protocol Precedence:** The canonical directory hierarchy (`artifacts/eligibility/`, `outputs/predictions/`, `outputs/metrics/`, `outputs/logs/`) defined in this protocol is authoritative and binding for all final publications, verification audits, and reproducibility evaluations.
- **Separation of Metric Responsibilities:**
  - `outputs/metrics/metrics.csv` records granular **building-level** evaluation results across all 7,368 evaluated instances ($921 \text{ admitted target buildings} \times 4 \text{ histories} \times 2 \text{ models}$).
  - `outputs/metrics/statistical_tests.csv` records aggregate **condition-level** hypothesis test statistics across the fixed family of 16 experimental conditions ($4 \text{ seasons} \times 4 \text{ histories}$).
  - These two artifacts serve fundamentally different analytical purposes and must NOT be conflated into a single file or directory destination.
- **Implementation Alignment Note:** Existing implementation scripts (`src/pipeline.py` and `evaluation/evaluator.py`) historically directed summary condition metrics to `evaluation/metrics.csv` and predictions to `evaluation/predictions.csv`. Existing code does NOT yet conform to this canonical separation. In post-ratification Phase 2 (code refinement), pipeline and evaluator CLI arguments must be updated or invoked with explicit path flags to produce both discrete metric artifacts at their canonical locations.

### 8.1 Long-Format Building Eligibility Roster (`artifacts/eligibility/building_eligibility_roster.csv`)
- **Dimensions:** Exactly 1,260 data rows (315 target buildings $\times$ 4 seasonal forecast origins) $\times$ 18 columns.
- **Primary Key:** Composite `(building_id, season)`.
- **Columns (18):**
  1. `building_id` (`string`, mandatory): Unique BDG2 building identifier.
  2. `site_id` (`string`, mandatory): Target campus holdout site (`Bull`, `Panther`, `Robin`, `Bobcat`).
  3. `season` (`string`, mandatory): `'Summer_2016'`, `'Autumn_2016'`, `'Winter_2017'`, `'Spring_2017'`.
  4. `forecast_origin` (`string`, mandatory): Origin timestamp in ISO 8601 (`YYYY-MM-DD HH:MM:SS`).
  5. `cal24_valid_count` (`int64`, mandatory): Valid hours in $[T_0 - 24\text{h}, T_0)$ (integer $0 \dots 24$).
  6. `cal24_pass` (`bool`, mandatory): True if `cal24_valid_count` $\ge 23$.
  7. `cal72_valid_count` (`int64`, mandatory): Valid hours in $[T_0 - 72\text{h}, T_0)$ (integer $0 \dots 72$).
  8. `cal72_pass` (`bool`, mandatory): True if `cal72_valid_count` $\ge 69$.
  9. `cal168_valid_count` (`int64`, mandatory): Valid hours in $[T_0 - 168\text{h}, T_0)$ (integer $0 \dots 168$).
  10. `cal168_pass` (`bool`, mandatory): True if `cal168_valid_count` $\ge 160$.
  11. `cal336_valid_count` (`int64`, mandatory): Valid hours in $[T_0 - 336\text{h}, T_0)$ (integer $0 \dots 336$).
  12. `cal336_pass` (`bool`, mandatory): True if `cal336_valid_count` $\ge 320$.
  13. `cal_all_pass` (`bool`, mandatory): True if all four calibration passes are True.
  14. `fc168_valid_count` (`int64`, mandatory): Valid ground-truth hours in $[T_0, T_0 + 168\text{h})$ ($0 \dots 168$).
  15. `fc168_pass` (`bool`, mandatory): True if `fc168_valid_count` $\ge 135$.
  16. `cohort_pass` (`bool`, mandatory): Final inclusion flag (`cal_all_pass` and `fc168_pass`). Must equal True for exactly 921 rows across the four seasons ($180 + 182 + 274 + 285$).
  17. `exclusion_reason` (`string`, nullable): Explanatory reason if `cohort_pass` is False; `"NONE"` if True.
  18. `primaryspaceusage` (`string`, nullable): Primary building function from metadata.

### 8.2 Hourly Predictions Interface (`outputs/predictions/predictions.csv`)
- **Dimensions:** Exactly 1,237,824 data rows ($921 \text{ admitted target buildings} \times 4 \text{ calibration lengths} \times 2 \text{ models} \times 168 \text{ forecast hours}$) $\times$ 9 columns.
- **Primary Key:** Composite `(season, history_days, model, building_id, timestamp)`.
- **Columns (9):**
  1. `season` (`string`, mandatory): Evaluation season.
  2. `forecast_start` (`string`, mandatory): Canonical origin timestamp in ISO 8601 (`YYYY-MM-DD HH:MM:SS`).
  3. `building_id` (`string`, mandatory): Unique target building ID.
  4. `site_id` (`string`, mandatory): Target campus (`Bull`, `Panther`, `Robin`, `Bobcat`).
  5. `history_days` (`int64`, mandatory): Evaluated history length (`1`, `3`, `7`, `14`).
  6. `model` (`string`, mandatory): Canonical model identifier: `'Model A'`, `'Model B'`.
  7. `timestamp` (`string`, mandatory): Pointwise forecast hour in ISO 8601.
  8. `actual` (`float64`, nullable): Observed consumption in kWh. NaN if meter reading unavailable.
  9. `predicted` (`float64`, nullable): Model forecast in kWh. NaN if unavailable or ineligible.
- **Retained-NaN Policy for Predictions:**
  If a target building cannot generate a forecast under a given model (e.g. Model B has $<5$ eligible donors, or Model A has $\mu_{\text{target}} \le 0$), the pipeline must still emit all 168 hourly rows with `predicted = NaN`. Slices must never be dropped or omitted.
- **Operational Failure Log (`outputs/logs/pipeline_failures.log`):**
  Unrecoverable batch exceptions or pipeline faults must be appended to this log with an ISO 8601 timestamp, condition identifier, error class, and full traceback.

### 8.3 Building-Level Performance Metrics (`outputs/metrics/metrics.csv`)
- **Granularity:** One row per `(season, history_days, model, building_id)`.
- **Expected Evaluated Rows:** Exactly **7,368 rows** ($921 \text{ admitted target instances} \times 4 \text{ history lengths} \times 2 \text{ models}$).
- **Mathematical Justification of Row Count:**  
  The Common Target Cohort contains exactly 921 admitted seasonal instances across the four seasons (Summer 2016: 180, Autumn 2016: 182, Winter 2017: 274, Spring 2017: 285). Each admitted instance is evaluated across exactly 4 calibration history lengths (1, 3, 7, 14 days) and exactly 2 models (`Model A`, `Model B`). Therefore, the total row count is:
  $$\text{Total Rows} = 921 \times 4 \times 2 = 7,368 \text{ rows}$$
- **Columns (12):**
  1. `season` (`string`, mandatory): Evaluation season.
  2. `forecast_start` (`string`, mandatory): ISO 8601 timestamp.
  3. `building_id` (`string`, mandatory): Unique target ID.
  4. `site_id` (`string`, mandatory): Target campus.
  5. `history_days` (`int64`, mandatory): `1`, `3`, `7`, `14`.
  6. `model` (`string`, mandatory): Canonical model identifier: `'Model A'`, `'Model B'`.
  7. `valid_forecast_hours` (`int64`, mandatory): Count of evaluated mutual hours ($|\mathcal{T}_{\text{eval}, b}|$). An evaluated mutual hour requires both a valid prediction (finite float $\ge 0.0$) and a valid observed actual reading (finite float $\ge 0.0$) at the identical timestamp. Strictly $0 \le |\mathcal{T}_{\text{eval}, b}| \le 168$. Equals $0$ when all predictions are unavailable or when zero observed actuals overlap.
  8. `mean_actual` (`float64`, nullable): Ground truth mean $\bar{y}_b = \frac{1}{|\mathcal{T}_{\text{eval}, b}|} \sum_{t \in \mathcal{T}_{\text{eval}, b}} y_t$ computed strictly over the evaluated mutual window $\mathcal{T}_{\text{eval}, b}$ when $|\mathcal{T}_{\text{eval}, b}| \ge 135$. Serialized as `"NaN"` whenever fewer than 135 mutually valid forecast hours exist (strictly enforced for both `INVALID_PREDICTION` and `INSUFFICIENT_FORECAST_COVERAGE`).
  9. `mae` (`float64`, nullable): Pointwise MAE over $\mathcal{T}_{\text{eval}, b}$ when $|\mathcal{T}_{\text{eval}, b}| \ge 135$. Serialized as `"NaN"` if $|\mathcal{T}_{\text{eval}, b}| < 135$.
  10. `rmse` (`float64`, nullable): Pointwise RMSE over $\mathcal{T}_{\text{eval}, b}$ when $|\mathcal{T}_{\text{eval}, b}| \ge 135$. Serialized as `"NaN"` if $|\mathcal{T}_{\text{eval}, b}| < 135$ ($\text{RMSE} \ge \text{MAE}$).
  11. `nmae` (`float64`, nullable): Normalized MAE ($\text{MAE} / \bar{y}_b$) when $|\mathcal{T}_{\text{eval}, b}| \ge 135$ and $\bar{y}_b > 0$. Serialized as `"NaN"` if $|\mathcal{T}_{\text{eval}, b}| < 135$ or $\bar{y}_b \le 0$.
  12. `metric_status` (`string`, mandatory): Diagnostic evaluation status flag.
- **Definition of Valid Hourly Prediction:**
  An individual hourly prediction is valid under this protocol if and only if it is finite and strictly non-negative ($\hat{y} \ge 0.0$ and $\text{isfinite}(\hat{y})$). A non-null entry that is negative, infinite, or `NaN` does not constitute a valid prediction.
- **Four-Tier `metric_status` Precedence Hierarchy:**
  1. **Precedence 1 (Highest):** `'INVALID_PREDICTION'` — Triggered when all 168 hourly predictions for the building-condition instance are unavailable (e.g. target building failed model eligibility gates such as Model B $< 5$ ranked donors, Model A baseline mean $\mu_{\text{target}} \le 0$, or all 168 predictions are `NaN`). Under this status:
     - `valid_forecast_hours = 0`
     - `mean_actual = NaN`
     - `mae = NaN`, `rmse = NaN`, `nmae = NaN`
  2. **Precedence 2:** `'INSUFFICIENT_FORECAST_COVERAGE'` — Triggered when at least one valid prediction ($\ge 0.0$ and finite) exists in the 168-hour window, but fewer than 135 mutually valid prediction/actual timestamps remain ($|\mathcal{T}_{\text{eval}, b}| < 135$). Under this status:
     - `valid_forecast_hours` records the exact count of mutual timestamps ($0 \le n \le 134$).
     - `mean_actual = NaN` (explicitly undefined because forecast coverage fails the 80% threshold).
     - `mae = NaN`, `rmse = NaN`, `nmae = NaN`.
     - *Explicit Coverage Cases Governed by Precedence 2:*
       - *Zero-Overlap Case ($|\mathcal{T}_{\text{eval}, b}| = 0$):* Model produced valid predictions, but zero valid actual observations overlap in the forecast window (e.g. total meter failure or complete outage during forecast week). Because valid predictions exist, this is categorized as coverage insufficiency, NOT invalid prediction. Output: `valid_forecast_hours = 0`, `mean_actual = NaN`, and all error metrics are `NaN`.
       - *Partial-Overlap Case ($1 \le |\mathcal{T}_{\text{eval}, b}| \le 134$):* Model produced valid predictions and some ground-truth actuals exist, but mutual overlap fails the 80% threshold ($< 135$ hours). Output: `valid_forecast_hours = n` ($1 \le n \le 134$), `mean_actual = NaN`, and all error metrics are `NaN`.
  3. **Precedence 3:** `'UNDEFINED_NMAE'` — Sufficient Overlap Case ($|\mathcal{T}_{\text{eval}, b}| \ge 135$) with Non-Positive Ground Truth: Triggered when at least 135 mutually valid hours exist, MAE and RMSE are valid finite non-negative floats, but the ground-truth mean actual consumption is finite and non-positive ($\bar{y}_b \le 0.0$). Under this status:
     - `valid_forecast_hours = n` ($135 \le n \le 168$)
     - `mean_actual = \bar{y}_b \le 0.0`
     - `mae = float`, `rmse = float`
     - `nmae = NaN`
  4. **Precedence 4 (Lowest):** `'VALID'` — Sufficient Overlap Case ($|\mathcal{T}_{\text{eval}, b}| \ge 135$) with Positive Ground Truth: Triggered when all evaluation criteria pass. Under this status:
     - `valid_forecast_hours = n` ($135 \le n \le 168$)
     - `mean_actual = \bar{y}_b > 0.0`
     - `mae = float`, `rmse = float`, `nmae = float` (all finite, non-negative floats with $\text{RMSE} \ge \text{MAE}$).

### 8.4 Condition-Level Statistical Evaluation Table (`outputs/metrics/statistical_tests.csv`)
- **Dimensions:** Exactly 16 data rows (4 seasons $\times$ 4 calibration history lengths) $\times$ 18 columns.
- **Columns (18):**
  1. `season` (`string`, mandatory): Evaluation season (`'Summer_2016'`, `'Autumn_2016'`, `'Winter_2017'`, `'Spring_2017'`).
  2. `history_days` (`int64`, mandatory): `1`, `3`, `7`, `14`.
  3. `n_target` (`int64`, mandatory): Common Target Cohort size ($180, 182, 274, 285$).
  4. `n_model_a` (`int64`, mandatory): Target buildings with valid Model A forecast ($\mu_{\text{target}} > 0$).
  5. `n_model_b` (`int64`, mandatory): Target buildings with valid Model B forecast ($|\mathcal{D}_{\text{eligible, ranked}}| \ge 5$).
  6. `n_paired` (`int64`, mandatory): Actual paired evaluation cohort count ($N_{\text{paired}} = |S_{\text{valid, Model A}} \cap S_{\text{valid, Model B}}|$).
  7. `n_undef_nmae` (`int64`, mandatory): Buildings in $S_{\text{paired}}$ with $\bar{y}_b \le 0.0$.
  8. `mean_mae_model_a` (`float64`, nullable): Arithmetic mean of Model A MAE evaluated strictly over $S_{\text{paired}}$. `"NaN"` if $N_{\text{paired}} = 0$.
  9. `mean_mae_model_b` (`float64`, nullable): Arithmetic mean of Model B MAE evaluated strictly over $S_{\text{paired}}$. `"NaN"` if $N_{\text{paired}} = 0$.
  10. `macro_nmae_model_a` (`float64`, nullable): Macro-averaged nMAE for Model A evaluated strictly over $S_{\text{valid, nMAE}}$. `"NaN"` if $|S_{\text{valid, nMAE}}| = 0$.
  11. `macro_nmae_model_b` (`float64`, nullable): Macro-averaged nMAE for Model B evaluated strictly over $S_{\text{valid, nMAE}}$. `"NaN"` if $|S_{\text{valid, nMAE}}| = 0$.
  12. `median_paired_diff` (`float64`, nullable): $\text{Median}(\{\text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}\})$ over $S_{\text{paired}}$. Explicit interpretation: $\Delta = \text{MAE}_B - \text{MAE}_A$; $\Delta < 0$ means Model B has lower MAE (Model B superior); $\Delta > 0$ means Model A has lower MAE (Model A superior). `"NaN"` if $N_{\text{paired}} = 0$; `0.0` if $N_r = 0$.
  13. `ci_95_low` (`float64`, nullable): 2.5th percentile of 1,000 bootstrap replicate medians. `"NaN"` if $N_{\text{paired}} = 0$; `0.0` if $N_r = 0$.
  14. `ci_95_high` (`float64`, nullable): 97.5th percentile of 1,000 bootstrap replicate medians. `"NaN"` if $N_{\text{paired}} = 0$; `0.0` if $N_r = 0$.
  15. `wilcoxon_stat` (`float64`, nullable): Test statistic $W$ (`scipy.stats.wilcoxon`). `"NaN"` if $N_{\text{paired}} = 0$; `0.0` if $N_r = 0$.
  16. `p_raw` (`float64`, nullable): Two-sided continuity-corrected asymptotic normal approximation $p$-value (`method='approx'`). `"NaN"` if $N_{\text{paired}} = 0$; `1.0` if $N_r = 0$.
  17. `p_bh` (`float64`, mandatory): Benjamini-Hochberg FDR-adjusted $p$-value across fixed $M=16$ family ($1.0$ if $N_{\text{paired}} = 0$).
  18. `p_bonf` (`float64`, mandatory): Bonferroni-adjusted $p$-value: $\min(1.0, 16 \times p_{\text{raw}})$ ($1.0$ if $N_{\text{paired}} = 0$).

### 8.5 Condition-Independent Bootstrap PRNG Seed Policy & Canonical Mapping
To eliminate race conditions and order-dependence, the random number generator for condition $m \in \{0, \dots, 15\}$ is initialized independently using a derived seed:
$$\text{canonical\_index}(s, H) = 4 \times \text{season\_idx}(s) + \text{history\_idx}(H) \in \{0, \dots, 15\}$$
$$\text{seed}_m = 42 + \text{canonical\_index}(s, H)$$
```python
rng = np.random.Generator(np.random.PCG64(42 + condition_index))
```

#### Authoritative Canonical Condition Index Mapping Table:
- **Summer 2016** (`season_idx = 0`):
  - $m = 0$: 24h (1d) $\implies \text{Seed } 42$
  - $m = 1$: 72h (3d) $\implies \text{Seed } 43$
  - $m = 2$: 168h (7d) $\implies \text{Seed } 44$
  - $m = 3$: 336h (14d) $\implies \text{Seed } 45$
- **Autumn 2016** (`season_idx = 1`):
  - $m = 4$: 24h (1d) $\implies \text{Seed } 46$
  - $m = 5$: 72h (3d) $\implies \text{Seed } 47$
  - $m = 6$: 168h (7d) $\implies \text{Seed } 48$
  - $m = 7$: 336h (14d) $\implies \text{Seed } 49$
- **Winter 2017** (`season_idx = 2`):
  - $m = 8$: 24h (1d) $\implies \text{Seed } 50$
  - $m = 9$: 72h (3d) $\implies \text{Seed } 51$
  - $m = 10$: 168h (7d) $\implies \text{Seed } 52$
  - $m = 11$: 336h (14d) $\implies \text{Seed } 53$
- **Spring 2017** (`season_idx = 3`):
  - $m = 12$: 24h (1d) $\implies \text{Seed } 54$
  - $m = 13$: 72h (3d) $\implies \text{Seed } 55$
  - $m = 14$: 168h (7d) $\implies \text{Seed } 56$
  - $m = 15$: 336h (14d) $\implies \text{Seed } 57$

### 8.6 Pipeline Architecture & DEC-05 Automated Validation Assertions
The forecasting pipeline enforces strict contract boundaries across five modules:
1. `DataLoader` $\to$ Slices historical data without temporal leakage.
2. `ModelA_Predictor` & `ModelB_Predictor` $\to$ Emit point forecasts or intentional NaNs.
3. `PredictionsWriter` $\to$ Writes `predictions.csv` (1,237,824 rows).
4. `Evaluator` $\to$ Evaluates mutual masks and outputs `metrics.csv`.
5. `StatisticalTester` $\to$ Executes Wilcoxon, bootstrap CIs, and multiplicity adjustments.

#### Automated Artifact Validation Assertions (Pre-Commit / Pipeline Exit):
```python
import numpy as np
import pandas as pd
from pathlib import Path

# Execution Contract: Formal Post-Implementation Artifact Verification Contract
# All paths are relative to the repository working directory root.
# NOTE: Current implementation code does not yet export building-level metrics (outputs/metrics/metrics.csv).
# This verification harness represents the post-implementation compliance contract for Phase 2.
REPO_ROOT = Path('.')
ROSTER_PATH = REPO_ROOT / 'artifacts/eligibility/building_eligibility_roster.csv'
PRED_PATH = REPO_ROOT / 'outputs/predictions/predictions.csv'
METR_PATH = REPO_ROOT / 'outputs/metrics/metrics.csv'
STAT_PATH = REPO_ROOT / 'outputs/metrics/statistical_tests.csv'

# Check artifact presence and load dataframes when executing post-implementation suite
# In pre-implementation / specification verification, confirm file path alignment:
assert ROSTER_PATH == Path('artifacts/eligibility/building_eligibility_roster.csv')
assert PRED_PATH == Path('outputs/predictions/predictions.csv')
assert METR_PATH == Path('outputs/metrics/metrics.csv')
assert STAT_PATH == Path('outputs/metrics/statistical_tests.csv')

# VAL-PRED-1: Prediction Schema Integrity
assert list(df_pred.columns) == ['season', 'forecast_start', 'building_id', 'site_id', 
                                 'history_days', 'model', 'timestamp', 'actual', 'predicted']

# VAL-PRED-2: Primary Key Uniqueness
pk_pred = ['season', 'history_days', 'model', 'building_id', 'timestamp']
assert df_pred.duplicated(subset=pk_pred).sum() == 0, "Duplicate primary keys found in predictions"

# VAL-PRED-3: Exact Row Cardinality & Uniform Slice Size
assert len(df_pred) == 1237824, f"Expected 1,237,824 rows, got {len(df_pred)}"
slice_sizes = df_pred.groupby(['season', 'history_days', 'model', 'building_id']).size()
assert (slice_sizes == 168).all(), "Every building-history-model slice must have exactly 168 rows"

# VAL-PRED-4: Canonical Forecast Origins & Continuous Hourly Timestamps (Order-Independent)
CANONICAL_ORIGINS = {
    'Summer_2016': '2016-07-18 00:00:00',
    'Autumn_2016': '2016-10-17 00:00:00',
    'Winter_2017': '2017-01-16 00:00:00',
    'Spring_2017': '2017-04-17 00:00:00'
}
for season_name, expected_origin in CANONICAL_ORIGINS.items():
    season_starts = df_pred[df_pred['season'] == season_name]['forecast_start'].unique()
    assert len(season_starts) == 1 and season_starts[0] == expected_origin, (
        f"Forecast origin misaligned for {season_name}. Expected {expected_origin}, got {season_starts}"
    )
    grp = df_pred[(df_pred['season'] == season_name) & (df_pred['forecast_start'] == expected_origin)]
    expected_ts = pd.date_range(start=expected_origin, periods=168, freq='1h')
    
    actual_unique_ts = pd.DatetimeIndex(
        pd.to_datetime(grp['timestamp'], errors='raise').unique()
    ).sort_values()
    assert len(actual_unique_ts) == 168, f"Expected 168 unique timestamps in {season_name}, got {len(actual_unique_ts)}"
    assert actual_unique_ts.equals(expected_ts), f"Timestamp sequence misaligned in {season_name}"

# VAL-PRED-5: Non-Negative Finite Predictions
valid_p = df_pred['predicted'].dropna()
assert (valid_p >= 0.0).all() and np.isfinite(valid_p).all(), "Predictions must be non-negative and finite"

# VAL-PRED-6: Retained-NaN Verification
unavail_slices = df_pred[df_pred['predicted'].isna()].groupby(['season', 'history_days', 'model', 'building_id']).size()
assert (unavail_slices == 168).all(), "Unavailable predictions must retain all 168 hourly rows with NaN"

# VAL-PRED-7: Cross-Model Ground-Truth Parity
act_a = df_pred[df_pred['model']=='Model A'].set_index(['season','history_days','building_id','timestamp'])['actual']
act_b = df_pred[df_pred['model']=='Model B'].set_index(['season','history_days','building_id','timestamp'])['actual']
assert act_a.equals(act_b), "Cross-model ground truth actual values must be bit-for-bit identical"

# VAL-PRED-8: Roster-to-Prediction Common Target Cohort Parity & Roster Integrity
ROSTER_EXPECTED_COLUMNS = [
    'building_id', 'site_id', 'season', 'forecast_origin',
    'cal24_valid_count', 'cal24_pass', 'cal72_valid_count', 'cal72_pass',
    'cal168_valid_count', 'cal168_pass', 'cal336_valid_count', 'cal336_pass',
    'cal_all_pass', 'fc168_valid_count', 'fc168_pass', 'cohort_pass',
    'exclusion_reason', 'primaryspaceusage'
]
assert list(df_roster.columns) == ROSTER_EXPECTED_COLUMNS, "df_roster schema mismatch or column ordering violation"
assert len(df_roster) == 1260, f"Expected 1,260 eligibility roster rows, got {len(df_roster)}"

# Enforce primary key null rejection and uniqueness on raw roster before filtering
assert df_roster[['season', 'building_id']].notna().all().all(), (
    "Null values detected in roster primary keys"
)
assert df_roster.duplicated(subset=['season', 'building_id']).sum() == 0, (
    "Duplicate primary keys (season, building_id) detected in raw df_roster"
)

# Strict pandas boolean dtype check and rejection of nulls
assert pd.api.types.is_bool_dtype(df_roster['cohort_pass']), "cohort_pass column must have strict boolean dtype"
assert df_roster['cohort_pass'].notna().all(), "cohort_pass column contains null values"

# Filter admitted cohort without drop_duplicates
roster_admitted = df_roster[df_roster['cohort_pass'] == True][['season', 'building_id']]
assert len(roster_admitted) == 921, f"Expected exactly 921 passing target instances in roster, got {len(roster_admitted)}"

# Exact Common Target Cohort parity with df_pred
pred_cohort = df_pred[['season', 'building_id']].drop_duplicates()
assert len(pred_cohort) == 921, f"Expected exactly 921 unique target instances in df_pred, got {len(pred_cohort)}"
assert set(map(tuple, roster_admitted.values)) == set(map(tuple, pred_cohort.values)), (
    "Common Target Cohort (season, building_id) instances in df_pred must exactly match admitted roster instances"
)

# VAL-METR-1: Metrics Schema Integrity, Exact Cardinality, and Status Domain
assert list(df_metr.columns) == ['season', 'forecast_start', 'building_id', 'site_id', 
                                 'history_days', 'model', 'valid_forecast_hours', 'mean_actual', 
                                 'mae', 'rmse', 'nmae', 'metric_status']
assert len(df_metr) == 7368, f"Expected 7,368 metric rows, got {len(df_metr)}"

ALLOWED_METRIC_STATUSES = {
    'VALID',
    'UNDEFINED_NMAE',
    'INVALID_PREDICTION',
    'INSUFFICIENT_FORECAST_COVERAGE',
}
assert set(df_metr['metric_status'].unique()).issubset(ALLOWED_METRIC_STATUSES), (
    f"Unexpected metric_status values found: {set(df_metr['metric_status'].unique()) - ALLOWED_METRIC_STATUSES}"
)

# Verify that the four status categories form an exhaustive partition of all 7,368 rows
n_valid = (df_metr['metric_status'] == 'VALID').sum()
n_undef_nmae = (df_metr['metric_status'] == 'UNDEFINED_NMAE').sum()
n_inv = (df_metr['metric_status'] == 'INVALID_PREDICTION').sum()
n_ins = (df_metr['metric_status'] == 'INSUFFICIENT_FORECAST_COVERAGE').sum()
assert n_valid + n_undef_nmae + n_inv + n_ins == 7368, "Status partition is not exhaustive across all 7,368 rows"

# VAL-METR-2: Error Metric Ordering & Status Integrity (Scale-Aware Numerical Tolerance)
# Mathematically RMSE >= MAE (Jensen's inequality). When error is constant across all hours,
# RMSE == MAE mathematically, but IEEE 754 floating-point sqrt() rounding can yield RMSE < MAE
# on the order of machine epsilon. We enforce RMSE >= MAE with a scale-aware tolerance of 1e-12.
valid_m = df_metr[df_metr['metric_status'] == 'VALID']
assert (valid_m['valid_forecast_hours'] >= 135).all(), "Valid metrics must have >= 135 evaluation hours"
assert np.isfinite(valid_m['mean_actual']).all() and (valid_m['mean_actual'] > 0.0).all(), (
    "VALID status requires strictly positive finite mean_actual"
)
assert np.isfinite(valid_m['mae']).all() and (valid_m['mae'] >= 0.0).all(), "Valid MAE must be finite and >= 0.0"
assert np.isfinite(valid_m['rmse']).all() and (valid_m['rmse'] >= 0.0).all(), "Valid RMSE must be finite and >= 0.0"
assert np.isfinite(valid_m['nmae']).all() and (valid_m['nmae'] >= 0.0).all(), "Valid nMAE must be finite and >= 0.0"

# Scale-aware Jensen inequality assertion
scale_tol = 1e-12 * np.maximum(1.0, valid_m['mae'])
assert (valid_m['rmse'] >= valid_m['mae'] - scale_tol).all(), (
    f"RMSE < MAE violation beyond numerical tolerance detected in VALID metrics. "
    f"Max violation: {(valid_m['mae'] - valid_m['rmse']).max()}"
)

# VAL-METR-3A: Composite Key Completeness & Slice Dimension Verification
COMPOSITE_KEYS = ['season', 'history_days', 'model', 'building_id']
assert df_pred[COMPOSITE_KEYS].notna().all().all(), "Null values detected in df_pred composite keys"
assert df_metr[COMPOSITE_KEYS].notna().all().all(), "Null values detected in df_metr composite keys"

pred_key_counts = df_pred.groupby(COMPOSITE_KEYS).size()
assert list(pred_key_counts.index.names) == COMPOSITE_KEYS, "pred_key_counts index names mismatch"
assert (pred_key_counts == 168).all(), "Every composite key in df_pred must contain exactly 168 rows"

# VAL-METR-3B: INVALID_PREDICTION Cross-Validation
# Verify that all 168 predictions are unavailable and all metrics are NaN
inv_pred_keys = df_metr[df_metr['metric_status'] == 'INVALID_PREDICTION'][COMPOSITE_KEYS]
if len(inv_pred_keys) > 0:
    inv_pred_merge = df_pred.merge(inv_pred_keys, on=COMPOSITE_KEYS, how='inner')
    assert (df_metr[df_metr['metric_status'] == 'INVALID_PREDICTION']['valid_forecast_hours'] == 0).all(), (
        "INVALID_PREDICTION must have valid_forecast_hours == 0"
    )
    assert inv_pred_merge['predicted'].isna().all(), (
        "INVALID_PREDICTION requires all 168 prediction values to be NaN"
    )
    assert df_metr[df_metr['metric_status'] == 'INVALID_PREDICTION']['mean_actual'].isna().all(), (
        "INVALID_PREDICTION must have mean_actual == NaN"
    )
    assert df_metr[df_metr['metric_status'] == 'INVALID_PREDICTION']['mae'].isna().all(), (
        "INVALID_PREDICTION must have mae == NaN"
    )
    assert df_metr[df_metr['metric_status'] == 'INVALID_PREDICTION']['rmse'].isna().all(), (
        "INVALID_PREDICTION must have rmse == NaN"
    )
    assert df_metr[df_metr['metric_status'] == 'INVALID_PREDICTION']['nmae'].isna().all(), (
        "INVALID_PREDICTION must have nmae == NaN"
    )

# VAL-METR-3C: INSUFFICIENT_FORECAST_COVERAGE Cross-Validation
# Verify at least one valid prediction exists, valid_forecast_hours in [0, 134], and metrics are NaN
ins_pred_keys = df_metr[df_metr['metric_status'] == 'INSUFFICIENT_FORECAST_COVERAGE'][COMPOSITE_KEYS]
if len(ins_pred_keys) > 0:
    ins_pred_merge = df_pred.merge(ins_pred_keys, on=COMPOSITE_KEYS, how='inner')
    ins_pred_vals = ins_pred_merge['predicted'].dropna()
    assert (
        ins_pred_merge['predicted'].isna()
        | (np.isfinite(ins_pred_merge['predicted']) & (ins_pred_merge['predicted'] >= 0.0))
    ).all(), "Predictions in INSUFFICIENT_FORECAST_COVERAGE slices must be NaN or finite and >= 0.0"
    
    ins_valid_counts = (
        ins_pred_merge[np.isfinite(ins_pred_merge['predicted']) & (ins_pred_merge['predicted'] >= 0.0)]
        .groupby(COMPOSITE_KEYS).size()
    )
    assert (ins_valid_counts >= 1).all() and len(ins_valid_counts) == len(ins_pred_keys), (
        "INSUFFICIENT_FORECAST_COVERAGE requires at least one valid prediction per slice"
    )
    ins_hours = df_metr[df_metr['metric_status'] == 'INSUFFICIENT_FORECAST_COVERAGE']['valid_forecast_hours']
    assert ((ins_hours >= 0) & (ins_hours <= 134)).all(), (
        "INSUFFICIENT_FORECAST_COVERAGE valid_forecast_hours must be between 0 and 134"
    )
    assert df_metr[df_metr['metric_status'] == 'INSUFFICIENT_FORECAST_COVERAGE']['mean_actual'].isna().all(), (
        "INSUFFICIENT_FORECAST_COVERAGE must have mean_actual == NaN"
    )
    assert df_metr[df_metr['metric_status'] == 'INSUFFICIENT_FORECAST_COVERAGE']['mae'].isna().all(), (
        "INSUFFICIENT_FORECAST_COVERAGE must have mae == NaN"
    )
    assert df_metr[df_metr['metric_status'] == 'INSUFFICIENT_FORECAST_COVERAGE']['rmse'].isna().all(), (
        "INSUFFICIENT_FORECAST_COVERAGE must have rmse == NaN"
    )
    assert df_metr[df_metr['metric_status'] == 'INSUFFICIENT_FORECAST_COVERAGE']['nmae'].isna().all(), (
        "INSUFFICIENT_FORECAST_COVERAGE must have nmae == NaN"
    )

# VAL-METR-4: UNDEFINED_NMAE Status Integrity
undef_nmae_m = df_metr[df_metr['metric_status'] == 'UNDEFINED_NMAE']
if len(undef_nmae_m) > 0:
    assert (undef_nmae_m['valid_forecast_hours'] >= 135).all(), "UNDEFINED_NMAE must have >= 135 valid hours"
    assert (
        np.isfinite(undef_nmae_m['mean_actual'])
        & (undef_nmae_m['mean_actual'] <= 0.0)
    ).all(), "UNDEFINED_NMAE requires finite mean_actual <= 0.0"
    assert np.isfinite(undef_nmae_m['mae']).all() and (undef_nmae_m['mae'] >= 0.0).all(), "UNDEFINED_NMAE requires finite MAE >= 0.0"
    assert np.isfinite(undef_nmae_m['rmse']).all() and (undef_nmae_m['rmse'] >= 0.0).all(), "UNDEFINED_NMAE requires finite RMSE >= 0.0"
    assert undef_nmae_m['nmae'].isna().all(), "UNDEFINED_NMAE requires nMAE to be NaN"

# VAL-METR-5: Cross-Table Mutual Forecast Hours Verification
# Verify composite-key uniqueness and complete bi-directional key-set equality between predictions and metrics
pred_keys = set(pred_key_counts.index)
assert len(df_metr.set_index(COMPOSITE_KEYS).index) == 7368, "df_metr row count mismatch"
assert df_metr.duplicated(subset=COMPOSITE_KEYS).sum() == 0, "Duplicate composite keys in df_metr"
metr_keys = set(df_metr.set_index(COMPOSITE_KEYS).index)
assert pred_keys == metr_keys, "Composite key set mismatch between df_pred and df_metr"

# Recompute mutual valid forecast hours: both actual and predicted must be finite and >= 0.0
valid_actual = (df_pred['actual'] >= 0.0) & np.isfinite(df_pred['actual'])
valid_pred = (df_pred['predicted'] >= 0.0) & np.isfinite(df_pred['predicted'])
df_pred_work = df_pred.copy()
df_pred_work['mutual_valid'] = valid_actual & valid_pred

# Group and count valid hours per composite key; reindex across all keys (filling zero-overlap groups with 0)
computed_hours = (
    df_pred_work.groupby(COMPOSITE_KEYS)['mutual_valid']
    .sum()
    .astype(int)
    .reindex(df_metr.set_index(COMPOSITE_KEYS).index, fill_value=0)
)
assert (df_metr.set_index(COMPOSITE_KEYS)['valid_forecast_hours'].values == computed_hours.values).all(), (
    "Discrepancy detected between df_metr['valid_forecast_hours'] and mutual valid prediction/actual count"
)

# VAL-STAT-SCHEMA: Statistical Tests Table Schema Integrity
STAT_EXPECTED_COLUMNS = [
    'season', 'history_days', 'n_target', 'n_model_a', 'n_model_b', 'n_paired', 'n_undef_nmae',
    'mean_mae_model_a', 'mean_mae_model_b', 'macro_nmae_model_a', 'macro_nmae_model_b',
    'median_paired_diff', 'ci_95_low', 'ci_95_high', 'wilcoxon_stat', 'p_raw', 'p_bh', 'p_bonf'
]
assert list(df_stat.columns) == STAT_EXPECTED_COLUMNS, (
    f"df_stat columns mismatch.\nExpected: {STAT_EXPECTED_COLUMNS}\nActual: {list(df_stat.columns)}"
)
assert len(df_stat) == 16, f"Expected exactly 16 statistical test rows, got {len(df_stat)}"

# STAT-PAIRED-1: Statistical Table N_paired Cross-Table Consistency
for (s_name, h_val), grp in df_metr.groupby(['season', 'history_days']):
    valid_a_bldgs = set(grp[
        (grp['model'] == 'Model A') &
        grp['metric_status'].isin(['VALID', 'UNDEFINED_NMAE']) &
        np.isfinite(grp['mae'])
    ]['building_id'])
    valid_b_bldgs = set(grp[
        (grp['model'] == 'Model B') &
        grp['metric_status'].isin(['VALID', 'UNDEFINED_NMAE']) &
        np.isfinite(grp['mae'])
    ]['building_id'])
    computed_n_paired = len(valid_a_bldgs.intersection(valid_b_bldgs))
    stat_row = df_stat[(df_stat['season'] == s_name) & (df_stat['history_days'] == h_val)]
    assert len(stat_row) == 1, f"Expected 1 stat row for ({s_name}, {h_val}), got {len(stat_row)}"
    assert stat_row['n_paired'].iloc[0] == computed_n_paired, (
        f"n_paired mismatch for condition ({s_name}, {h_val}): df_stat has {stat_row['n_paired'].iloc[0]}, recomputed {computed_n_paired}"
    )

# STAT-1: Tier 1 Available Tests (Domain & Hierarchy, N_paired > 0)
avail = df_stat[df_stat['n_paired'] > 0]
assert (avail['p_raw'] >= 0.0).all() and (avail['p_raw'] <= 1.0).all()
assert (avail['p_raw'] <= avail['p_bh']).all() and (avail['p_bh'] <= avail['p_bonf']).all() and (avail['p_bonf'] <= 1.0).all()

# STAT-2: Tier 2 Unavailable Tests Policy Compliance (N_paired == 0)
unavail = df_stat[df_stat['n_paired'] == 0]
if len(unavail) > 0:
    assert unavail['p_raw'].isna().all() and (unavail['p_bh'] == 1.0).all() and (unavail['p_bonf'] == 1.0).all()
    assert unavail['wilcoxon_stat'].isna().all() and unavail['ci_95_low'].isna().all() and unavail['ci_95_high'].isna().all()

# STAT-3: Tier 3 Monotonicity in Rank-Sorted Order
sorted_stat = df_stat.sort_values(by='p_raw', ascending=True, na_position='last')
p_bh_seq = sorted_stat['p_bh'].values
assert np.all(p_bh_seq[:-1] <= p_bh_seq[1:]), "BH adjusted p-values must be monotonic in rank-sorted order"

# Edge Case Assertion: All-Zero Differences (N_paired > 0, N_r == 0)
zero_diff_conditions = df_stat[(df_stat['n_paired'] > 0) & (df_stat['wilcoxon_stat'] == 0.0)]
for idx, row in zero_diff_conditions.iterrows():
    assert row['p_raw'] == 1.0, f"Expected p_raw == 1.0 for all-zero difference condition, got {row['p_raw']}"
    assert row['ci_95_low'] == 0.0 and row['ci_95_high'] == 0.0, "Expected CI == [0.0, 0.0] for all-zero differences"
```

#### Distinction Between Specification Approval and Implementation Testing:
- **Decoupled Governance:** Joint approval of this Protocol Version 1.8 constitutes formal agreement on the **written artifact schemas, data structures, and programmatic assertions**.
- **Execution Sequencing:** Execution of these assertions against pipeline artifacts belongs to **Phase 2 Implementation Verification**, after pipeline model code and artifact exporters are refined.
- **Pre-Commit Verification:** Once artifacts are generated, running this assertion suite serves as an automated pre-commit and pipeline-exit gate. Any assertion failure indicates a regression or contract breach that blocks pipeline sign-off.

---
## 9. Master Numerical and Edge-Case Register

| Scenario / Parameter | Mathematical Rule / Boundary | Operational Action |
| :--- | :--- | :--- |
| **Seasonal Forecast Origins** | Mondays: 2016-07-18, 2016-10-17, 2017-01-16, 2017-04-17 | **Restored approved origin dates; early tentative dates discarded.** |
| **Target Calibration Completeness** | $\ge 95\%$ valid readings across all four history lengths | **Exact approved cutoffs: 23/24, 69/72, 160/168, 320/336.** |
| **Forecast Ground-Truth Completeness**| $\ge 80\%$ valid readings in $[T_0, T_0 + 168\text{h})$ | **Exact integer cutoff: $\ge 135 / 168$ valid readings.** |
| **Target Common Cohort Counts** | Empirically verified across 315 target meters | **Summer: 180, Autumn: 182, Winter: 274, Spring: 285 (Total 921 passing).** |
| **Model A Initial Donor Pool** | 15 donor sites | **All 1,263 buildings (includes 19 Swan nulls).** |
| **Model B Initial Donor Pool** | 15 donor sites with valid usage metadata | **1,244 buildings (excludes 19 Swan nulls).** |
| **Model B Area Eligibility Filter** | $\text{sqm}_d \le 0$ or non-finite | Exclude donor from Model B similarity pool. |
| **Usage Metadata String** | Null, `""`, or whitespace-only (`s.strip() == ""`) | Invalid; exclude building from Model B. |
| **Target Calibration Mean** | $\mu_{\text{target}}^{(H)} \le 0$ or non-finite | Ineligible; retain 168 rows with `predicted = NaN`. |
| **Model A Donor Diurnal Mean** | $\mu_d \le 0$ or non-finite | Exclude donor from Model A global profile. |
| **Model A Hour Coverage** | $|K_{d, h}| = 0$ for any $h \in \{0, \dots, 23\}$ | Exclude donor from Model A global profile. |
| **Target Building Floor Area** | $\text{sqm}_{\text{target}} \le 0$ or non-finite | Exclude target; $d_{\text{area}}$ cannot be computed. |
| **Prediction Template Interpolation** | Gap $> 2$ bins, or gap at boundary ($k=0$ or $k=167$) | Ineligible; donor prediction template rejected. |
| **Prediction Template Boundary** | Sunday 23:00 to Monday 00:00 | **Linear sequence only; NO circular wrapping.** |
| **Prediction Template Normalization** | Any slot non-finite, or template mean $\mu_{\text{template}} \le 0$ | Disqualify donor; do not normalize. |
| **336-Hour Similarity Folding** | Week 1 or Week 2 observation is NaN | **Set folded slot to NaN (no single-week fallback).** |
| **Similarity Vector Interpolation** | Any missing reading in similarity vector | **Interpolation forbidden; keep native NaN.** |
| **Pairwise Overlap Gate** | $\|\Omega\| < 0.50 \times \text{dim}(\mathbf{v}^{(H)})$ | Exclude donor from pairwise comparison. |
| **Shape Zero Variance** | $\sigma_{\text{target}, \Omega}^2 = 0$ or $\sigma_{d, \Omega}^2 = 0$ | Set maximum penalty: $d_{\text{shape}} = 1.0$. |
| **Distance Finiteness Gate** | Any component or $D$ is non-finite | **Reject candidate donor; do not rank.** |
| **Eligible Donors for Model B** | $\|\mathcal{D}_{\text{eligible, ranked}}\| < 5$ | **Reject forecast; retain 168 rows with `predicted = NaN`. NEVER reduce $k$.** |
| **Top-5 Tie-Breaking** | Equal distance $D$, then usage, then ID | **Option B: Strict IEEE 754 float total order, unrounded.** |
| **Canonical Model Identifiers** | Consistency across pipeline, evaluator, and protocol | **`Model A` and `Model B` (space-delimited string literals).** |
| **Building-Level Metrics Cardinality**| $921 \text{ admitted instances} \times 4 \text{ histories} \times 2 \text{ models}$ | **Exactly 7,368 evaluated rows in `outputs/metrics/metrics.csv`.** |
| **Statistical Table Cardinality** | $4 \text{ seasons} \times 4 \text{ history lengths}$ | **Exactly 16 summary rows in `outputs/metrics/statistical_tests.csv`.** |
| **Paired Evaluation Cohort** | Both models have finite MAE | **$S_{\text{paired}} = S_{\text{valid, Model A}} \cap S_{\text{valid, Model B}}$, evaluated over identical timestamp mask $\mathcal{T}_{\text{eval}, b}$.** |
| **nMAE Actual Mean** | $\bar{y}_b \le 0$ or non-finite | **Flag as `UNDEFINED_NMAE`; exclude from macro denominator ($N_{\text{undef, nMAE}}$).** |
| **Empty Paired Cohort ($N_{\text{paired}} = 0$)** | Statistical comparison unavailable | **Report $p_{\text{raw}} = \text{NaN}$, $W = \text{NaN}$, $\text{CI} = [\text{NaN}, \text{NaN}]$, $p_{\text{BH}} = 1.0$, $p_{\text{Bonf}} = 1.0$.** |
| **Wilcoxon All-Zero Edge Case** | $N_{\text{paired}} > 0$ and $N_r = 0$ | **Report $W = 0.0$, $p_{\text{raw}} = 1.0$, $\text{CI} = [0.0, 0.0]$, $p_{\text{BH}} = 1.0$, $p_{\text{Bonf}} = 1.0$.** |
| **Wilcoxon SciPy Method** | $N_r \ge 1$ (all non-zero sample sizes) | **Always `method='approx'`, `correction=True`, `zero_method='wilcox'` (Pratt zero-handling strictly prohibited).** |
| **Wilcoxon Null Hypothesis** | Center of symmetry under symmetry assumption | **Evaluates zero location ($H_0: \theta = 0$); "continuous" descriptor removed.** |
| **Clustering Limitation** | 4 target campuses induce within-site dependence | **Affects both Wilcoxon $p$-values and bootstrap CIs; not cross-site generalizable.** |
| **Multiple Testing Family** | Fixed family of $M = 16$ comparisons | **Bonferroni ($\times 16$) & BH across 16 values (1.0 placeholder for $N_{\text{paired}}=0$).** |
| **Bootstrap RNG & Percentile** | Resampling buildings ($B=1,000$) | **Independent $\text{seed}_m = 42 + m$ (`PCG64`), percentile `method='linear'`. BCa rejected.** |
| **Pinned Python Dependencies** | Execution environment standard | **`numpy==1.26.4`, `scipy==1.11.4`.** |
| **Predictions Table Cardinality** | Retained-`NaN` for unavailable predictions | **Exactly 1,237,824 rows ($921 \text{ instances} \times 4 \text{ histories} \times 2 \text{ models} \times 168 \text{ hours}$).** |
| **Metrics Status Precedence** | Diagnostic status for evaluation validity | **`INVALID_PREDICTION` > `INSUFFICIENT_FORECAST_COVERAGE` > `UNDEFINED_NMAE` > `VALID`.** |

---
## 10. Protocol Version 1.8 Change Log

| Section | Topic | Protocol Version 1.7 | Protocol Version 1.8 (Final Specification Draft) | Rationale |
| :---: | :--- | :--- | :--- | :--- |
| **2.2** | Missing-Reading Semantics | Unspecified in V1.7 body | Added explicit neutral unavailable-reading clause; prohibited assuming missing readings are zero. | Reconciled with Dataset Audit 3 and Correction Register. |
| **3.1** | Donor Site Inventory | Listed phantom site `Tiger` ($N=112$) and incorrect site counts | Corrected donor counts across 15 sites totaling exactly 1,263 buildings (`Cockatoo` 117, `Rat` 305, `Mouse` 7; removed `Tiger`). | Reconciled with Dataset Audit 1 evidence. |
| **5.1, 6.1** | Percentage Precision | Stated $90.02\%$ | Corrected percentage to **$90.03\%$** ($605 / 672 = 0.9002976\dots$). | Mathematical precision correction. |
| **5.1** | Model A Seasonal Donors | Unspecified in V1.7 body | Documented verified donor counts: Summer (1,146), Autumn (1,138), Winter (1,160), Spring (1,161; includes Swan). | Reconciled with Seasonal Eligibility Audit. |
| **5.2** | Empty Donor Pool Guard | Unspecified | Added defensive check: if $|\mathcal{D}_A| = 0$, raise fatal `EmptyDonorPoolError`. | Defensive programming standard. |
| **6.2** | Model B Symmetry | Ambiguous donor vector source | Clarified that target and donor similarity vectors both derive from $[T_0 - H, T_0)$. | Reconciled with Clarification Audit Investigation A. |
| **7.3** | Eligibility Hierarchy | Blended forecast eligibility and evaluation validity | Formulated strict three-level hierarchy: Level 1 (generation), Level 2 (metric validity), Level 3 (paired evaluation). | Evaluator recommendation & governance audit. |
| **7.3, 7.4**| Common Timestamp Mask | Evaluated pointwise on individual model masks | Mandated identical timestamp mask $\mathcal{T}_{\text{eval}, b}$ for both models over $S_{\text{paired}}$. | Evaluator recommendation & consistency audit. |
| **7.4** | Bootstrap RNG Policy | Shared single generator `PCG64(42)` | Adopted condition-independent seeds $\text{seed}_m = 42 + m$ with canonical index $m = 0 \dots 15$. | Reconciled with Clarification Audit Investigation B and DEC-04. |
| **8.0** | Canonical Artifact Inventory | Unspecified in V1.7 body | Established 5 canonical artifact paths, explicit separation between building-level metrics and condition summaries. | Reconciled with Architecture & Path Authority Review. |
| **8.1** | Eligibility Roster Schema | Classified as UNRESOLVED in Section 9 | Formalized 18-column long-format schema for 1,260-row `building_eligibility_roster.csv`. | Reconciled with Clarification Audit Investigation C and DEC-01. |
| **8.2** | Predictions CSV Schema | Unspecified in V1.7 body | Formalized 9-column schema, retained-`NaN` policy, 1,237,824 row expectation, and failure log. Canonical `'Model A'` / `'Model B'`. | Reconciled with Interface Addendum Section 2 and DEC-02. |
| **8.3** | Building Metrics Schema | Unspecified in V1.7 body | Formalized 12-column schema, 7,368 row expectation, mathematical justification ($921 \times 4 \times 2$), and 4-tier status precedence. | Reconciled with Interface Addendum Section 3 and DEC-03. |
| **8.4** | Statistical Tests Schema | 11-column text table in Section 7.6 | Formalized 18-column long-format schema for 16-row `statistical_tests.csv`. | Reconciled with Interface Addendum Section 4. |
| **8.6** | Automated Assertions | Unspecified in V1.7 body | Codified full execution contract and assertion suite (VAL-PRED-1 to 8, VAL-METR-1 to 5, and STAT-1 to STAT-PAIRED-1). | Reconciled with Consistency Audit Check 10, DEC-05, and technical refinements. |
| **Document**| Canonical Model Identifiers | Inconsistent (`Model_A` vs `Model A`) | Standardized throughout as space-delimited string literals: `'Model A'` and `'Model B'`. | Harmonized with pipeline and evaluator codebase. |

---
## 11. Governance Status, Outstanding Confirmations, and Implementation Hold

### 11.1 Authoritative Governance Status
- **Document State:** This document represents the **Consolidated Experimental Protocol Version 1.8 (Final Reconciled Specification Draft / Review Candidate)**.
- **Member 2 Review Status:** Member 2 reviewed the interface specifications on 2026-11-19, approving DEC-01 (roster), DEC-02 (predictions), DEC-03 (metrics status), DEC-04 (bootstrap seeds and mapping), and approving DEC-05 with clarifications. All evaluator recommendations and technical refinements from subsequent read-only audits have been fully incorporated.
- **Joint Ratification Requirement:** Full adoption of Protocol Version 1.8 requires execution of `joint_v1.8_ratification.md` signed jointly by Member 1 and Member 2.

### 11.2 Outstanding Matters for Final Joint Ratification
1. Joint execution of `joint_v1.8_ratification.md` confirming adoption of this final specification draft.
2. Formal adoption of the DEC-05 specification approval decoupling (approving the written assertion specifications while deferring automated suite execution to Phase 2).
3. Authorization to lift the implementation halt upon execution of the joint ratification document to commence Phase 2 implementation alignment.

### 11.3 Implementation Halt Reaffirmed
**ALL PROJECT IMPLEMENTATION REMAINS STRICTLY HALTED.**  
- No model code training or forecasting execution is authorized.
- No eligibility roster generation (`building_eligibility_roster.csv`) is authorized.
- No predictions calculation (`predictions.csv`) is authorized.
- No metric evaluations or statistical test scripts are authorized.
- No Git staging, commits, or branch pushes are authorized.

---

*Final reconciled specification draft compiled for formal team review. Implementation remains strictly halted pending joint sign-off.*
