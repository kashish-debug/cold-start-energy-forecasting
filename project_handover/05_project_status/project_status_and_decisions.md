# PROJECT STATUS, METHODOLOGY & DECISION LOG

**Project Title:** Cold-Start Energy Forecasting for New Buildings  
**Academic Context:** B.Tech Computer Science & Engineering (AI / ML) CA1  
**Current Governance State:** Consolidated Experimental Protocol Version 1.7 (Under Review)  
**Implementation State:** **STRICTLY HALTED** (Protocol & Audit Consolidation Only)  
**Document Purpose:** Complete state-of-project reference for continuing development and research across sessions.

---

## 1. Project Objectives & Core Research Question

When newly constructed or retrofitted commercial buildings are commissioned, historical energy consumption meter readings are either non-existent or limited to a few days or weeks. Standard data-driven time-series forecasting models (e.g., autoregressive models, deep recurrent networks, gradient-boosted trees) fail or overfit under these cold-start conditions because they rely on long historical baselines to capture operational schedules and annual seasonality.

### Core Research Question
> *Can historical energy load profiles transferred from an external, cross-site donor pool of established buildings—selected via static metadata and short-duration shape similarity—statistically outperform an unvarying global-average daily-profile baseline across limited calibration lengths (24h, 72h, 168h, 336h)?*

### Experimental Boundary
- **Forecast Horizon ($H_{\text{fc}}$):** Exactly 168 hours (7 continuous calendar days, Monday 00:00:00 through Sunday 23:00:00).
- **Evaluated Calibration History Lengths ($H_{\text{calib}}$):**
  - **1 Day (24 hours):** $[T_0 - 24\text{h}, T_0)$ (Immediate prior Sunday).
  - **3 Days (72 hours):** $[T_0 - 72\text{h}, T_0)$ (Immediate prior Friday through Sunday).
  - **7 Days (168 hours):** $[T_0 - 168\text{h}, T_0)$ (Immediate prior Monday through Sunday).
  - **14 Days (336 hours):** $[T_0 - 336\text{h}, T_0)$ (Immediate prior two full weeks, folded).
- **Cross-Site Transfer Boundary:** Target buildings and donor buildings reside in strictly disjoint geographical sites. Under no circumstances may a donor building originate from a target campus.

---

## 2. Project Team & Roles

- **Member 1 (Technical Lead / Auditor):**
  - Responsibilities: Protocol formulation, mathematical specifications, empirical technical audits, data integrity validation, script implementation.
  - Review Status: Reviewed and approved Consolidated Experimental Protocol Version 1.7; prepared Version 1.8 Correction Register.
- **Member 2 (Co-Researcher / Reviewer):**
  - Responsibilities: Independent protocol audit, peer review, experimental verification, formal sign-off.
  - Review Status: Formal written sign-off on Protocol Version 1.7 / Version 1.8 pending.

---

## 3. Dataset Description & Cryptographic Provenance

All experimental data derive from the **Building Data Genome Project 2 (BDG2)**:
1. **`electricity_cleaned.csv` (Primary Meter Dataset):**
   - **Dimensions:** 17,544 rows $\times$ 1,579 columns (1 timestamp column + 1,578 building columns).
   - **Total Matrix Cells:** Exactly $17,544 \times 1,578 = 27,684,432$ observation cells.
   - **File Size:** `174,977,911` bytes.
   - **Cryptographic SHA-256:** `b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3`.
   - **Upstream Provenance:** Matches the Git-LFS object identifier in `buds-lab/building-data-genome-project-2` (`master` branch).
2. **`metadata.csv` (Building Static Attributes):**
   - **Dimensions:** 1,636 building records $\times$ 32 attribute columns.
   - **File Size:** `272,024` bytes.
   - **Cryptographic SHA-256:** `992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02`.
   - **Upstream Provenance:** Matches the Git-LFS object identifier in `buds-lab/building-data-genome-project-2` (`master` branch).
3. **Cross-File Matching:**
   - Exactly 1,578 buildings possess `electricity == 'Yes'` in metadata.
   - All 1,578 match bidirectionally with the 1,578 building columns in `electricity_cleaned.csv` with zero set difference.

---

## 4. Geographic Site Definitions & Partitions

The 19 BDG2 campuses comprising 1,578 electricity meters are strictly partitioned into 4 target sites and 15 donor sites:

### Target Sites (4 Campuses, 315 Electricity Buildings Total)
- **`Bull`** ($N = 123$): Commissioned in 2017; completely unmetered (empty) throughout 2016.
- **`Panther`** ($N = 105$): Operational across 2016–2017.
- **`Robin`** ($N = 52$): Operational across 2016–2017.
- **`Bobcat`** ($N = 35$): Operational in 2016; suffered sustained winter meter outages in January 2017.
- *Total Target Pool:* $123 + 105 + 52 + 35 = 315$ buildings.

### Donor Sites (15 Campuses, 1,263 Electricity Buildings Total)
- `Bear` ($N = 92$), `Cockatoo` ($N = 117$), `Crow` ($N = 5$), `Eagle` ($N = 106$), `Fox` ($N = 137$), `Gator` ($N = 74$), `Hog` ($N = 152$), `Lamb` ($N = 146$), `Moose` ($N = 13$), `Mouse` ($N = 7$), `Peacock` ($N = 45$), `Rat` ($N = 305$), `Shrew` ($N = 9$), `Swan` ($N = 19$), `Wolf` ($N = 36$).
- *Total Donor Pool:* $92 + 117 + 5 + 106 + 137 + 74 + 152 + 146 + 13 + 7 + 45 + 305 + 9 + 19 + 36 = 1,263$ buildings.

---

## 5. Summary of Completed Audits & Key Findings

### Dataset Audit 1: Inventory & Site Reconciliation
- **Delivered:** `project_handover/02_dataset_audits/dataset_audit_1.md`.
- **Key Finding:** Resolved Section 3.1 drafting error where printed counts summed to 975. Verified actual 15-site donor count is 1,263. Identified 1,244 donor buildings with valid `primaryspaceusage` strings, confirming the 19 unassigned donors reside exclusively at `Swan`.

### Dataset Audit 2: Target Usage, Reading Validity, Timestamp Integrity, Cohorts
- **Delivered:** `project_handover/02_dataset_audits/dataset_audit_2.md`.
- **Key Findings:**
  1. Target usage: 315/315 target buildings have valid usage across 11 categories; 315/315 have finite positive floor area ($	ext{sqm} > 0$).
  2. Reading validity: Across all 27.68M matrix cells, exactly 25,212,579 are strictly positive ($> 0$), exactly 2,471,853 are empty (`""`/`NaN`), 0 negative, 0 infinite, and 0 exact zeros.
  3. Timestamp integrity: 17,544 continuous hourly timestamps (2016-01-01 to 2017-12-31); exactly 24 hours per day (no DST shifts); timezone-naive strings.
  4. Seasonal cohorts: Independently verified Common Target Cohorts under 95% calibration criteria:
     - Summer 2016 (`2016-07-18`): **180 / 315** (57.14%)
     - Autumn 2016 (`2016-10-17`): **182 / 315** (57.78%)
     - Winter 2017 (`2017-01-16`): **274 / 315** (86.98%)
     - Spring 2017 (`2017-04-17`): **285 / 315** (90.48%)

### Dataset Audit 3: Raw Numeric Parsing & Zero-Value Provenance
- **Delivered:** `project_handover/02_dataset_audits/dataset_audit_3.md`.
- **Key Findings:**
  1. Token parsing: 100% of non-empty CSV tokens parse natively as float64; missing values are exclusively empty fields between commas (`,,`).
  2. Zero-value provenance: In 1,038,324 sampled matched cell pairs between raw and cleaned data, 58,001 raw `0.0` values became empty clean cells (`NaN`), while non-zeros were preserved identically.
  3. Epistemic boundary (Level C): Complete upstream transformation script is uncommitted; evidence bounds raw-zero conversion to the audited sample without claiming that all missing cells originated from zeros.
  4. Missing-value semantics: Dataset contains no quality flags or error masks; outages, true zeros, and pre-commissioning absence are indistinguishable.

### Model A Seasonal Donor Eligibility Audit
- **Delivered:** `project_handover/03_additional_audits/model_a_seasonal_eligibility_audit.md`.
- **Key Findings:**
  - Audited seasonal Model A donor pool sizes: Summer = **1,146**; Autumn = **1,138**; Winter = **1,160**; Spring = **1,161**.
  - Across all 4 seasons, Gate 1 ($\ge 605/672$) is the binding constraint; zero donors fail Gate 2 alone after passing Gate 1; zero donors fail Gate 3 ($\mu_d > 0$).
  - `Swan` buildings contribute to $ar{P}_{	ext{global}}$ only in Spring 2017 (0 pass in Summer, Autumn, Winter; all 19 pass in Spring).

### Source-File Provenance Verification
- **Delivered:** `project_handover/03_additional_audits/source_file_provenance_verification.md`.
- **Key Findings:** Established SHA-256 cryptographic match between local scratch files and upstream BDG2 Git-LFS pointers. Noted that historical byte identity across earlier audit runs is unproven by hash because Audits 1–3 did not record checksums.

---

## 6. Model Architectures & Methodological Contract

### Model A: Global-Average Daily-Profile Baseline
1. **Candidate Pool:** All 1,263 electricity donor buildings across 15 sites (includes Swan).
2. **Eligibility Gates (per origin $T_0$):**
   - Window: $W_{	ext{donor}} = [T_0 - 672	ext{h}, T_0)$.
   - Completeness: $\ge 605 / 672$ valid readings ($\ge 90.03\%$).
   - Diurnal coverage: $|K_{d,h}| \ge 1$ for all $h \in \{0, \dots, 23\}$.
   - Finite positive profile mean: $\mu_d = rac{1}{24}\sum_{h=0}^{23} ar{p}_d[h] > 0$.
3. **Aggregation:**
   - Unit-mean donor normalization: $	ilde{p}_d[h] = ar{p}_d[h] / \mu_d$.
   - Global diurnal shape: $ar{P}_{	ext{global}}[h] = rac{1}{|\mathcal{D}_A|}\sum_{d \in \mathcal{D}_A} 	ilde{p}_d[h]$.
   - Defensive guard: If $|\mathcal{D}_A| = 0$, prediction declared invalid.
4. **Target Forecast Synthesis:**
   - Target calibration mean: $\mu_{	ext{target}, b}^{(H)} = rac{1}{|\mathcal{T}_{	ext{calib}, b}^{(H)}|} \sum_{t \in \mathcal{T}_{	ext{calib}, b}^{(H)}} y_b[t]$.
   - Point forecast: $\hat{y}_{	ext{Model A}, b}[t] = \mu_{	ext{target}, b}^{(H)} 	imes ar{P}_{	ext{global}}[h(t)]$ for $t \in [T_0, T_0 + 168	ext{h})$.

### Model B: Multi-Criteria Similarity-Based Donor Transfer
1. **Candidate Pool:** Initial pool of 1,244 donor buildings with valid `primaryspaceusage` (excludes 19 Swan buildings).
2. **Donor Prediction Template:**
   - Linear 168 weekday-hour bins from Monday 00:00 ($k=0$) to Sunday 23:00 ($k=167$).
   - Completeness: $\ge 605 / 672$ valid readings ($\ge 90.03\%$).
   - Gap interpolation: Internal gaps of $\le 2$ consecutive bins bounded by valid observations. No boundary extrapolation; strictly no Sunday-to-Monday circular wrapping.
   - All 168 template values must be finite; template mean $\mu_{	ext{template}, d} > 0$.
   - Unit-mean normalization: $\hat{\mathbf{y}}_d^{	ext{norm}} = \hat{\mathbf{y}}_d / \mu_{	ext{template}, d}$.
3. **Similarity Vectors & 336h Folding:**
   - 24h, 72h, 168h: Raw hourly sequence.
   - 336h: Folded into 168-dim weekday-hour vector: $rac{y[t_1] + y[t_2]}{2}$ if both valid; otherwise `NaN` (no single-week fallback).
   - Native NaNs preserved; zero vector interpolation.
4. **Pairwise Overlap & Distance:**
   - Mutual valid reading mask $\Omega = \{i \mid \mathbf{v}_{	ext{target}}[i] \in \mathbb{R} \land \mathbf{v}_d[i] \in \mathbb{R}\}$.
   - 50% overlap gate: $\|\Omega\| \ge 0.50 	imes L$ (24h: 12; 72h: 36; 168h/336h: 84).
   - Three-component composite distance:
     $$D(b, d) = 0.50 \cdot d_{	ext{usage}} + 0.25 \cdot d_{	ext{area}} + 0.25 \cdot d_{	ext{shape}}$$
     where $d_{	ext{usage}} = \mathbb{I}(	ext{usage}_t 
eq 	ext{usage}_d) \in \{0, 1\}$, $d_{	ext{area}} = \min(1, rac{|\ln 	ext{sqm}_t - \ln 	ext{sqm}_d|}{\ln 10})$, $d_{	ext{shape}} = rac{1-r}{2}$ (or $1.0$ if zero variance).
5. **Deterministic Top-5 Selection (Option B):**
   - Total order sort key: `(D(b, d), usage_mismatch, building_id)`.
   - Fewer-than-five rule: If $|\mathcal{D}_{	ext{eligible, ranked}}| < 5$, prediction rejected (never reduce $k$).
6. **Target Forecast Synthesis:**
   - Unweighted top-5 template averaging: $\hat{\mathbf{y}}_{	ext{ensemble}}^{	ext{norm}} = rac{1}{5}\sum_{j=1}^5 \hat{\mathbf{y}}_{d_j}^{	ext{norm}}$.
   - Point forecast: $\hat{y}_{	ext{Model B}, b}[T_0 + k] = \mu_{	ext{target}, b}^{(H)} 	imes \hat{\mathbf{y}}_{	ext{ensemble}}^{	ext{norm}}[k]$.

---

## 7. Evaluation & Statistical Hypothesis Testing Methodology

1. **Pointwise Metrics:** Building-level MAE, RMSE, and Normalized MAE ($	ext{nMAE}_b = 	ext{MAE}_b / ar{y}_b$). Undefined if $ar{y}_b \le 0$ ($N_{	ext{undef, nMAE}}$ tracked).
2. **Comparative Summary Cohort:** Macro-averaged nMAE, mean/median MAE, and mean/median RMSE calculated strictly across the **identical actual paired cohort $S_{	ext{paired}} = S_{	ext{valid, Model A}} \cap S_{	ext{valid, Model B}}$**.
3. **Identical Forecast-Hour Masks:** Model A and Model B evaluated against ground truth over the identical observed timestamp set $\mathcal{T}_{	ext{eval}, b}$ ($|\mathcal{T}_{	ext{eval}, b}| \ge 135$).
4. **Deterministic Paired Wilcoxon Signed-Rank Test:**
   - Paired difference: $\Delta_b = 	ext{MAE}_{	ext{Model B}, b} - 	ext{MAE}_{	ext{Model A}, b}$.
   - Null hypothesis: Distribution of $\Delta_b$ is symmetric about zero with location zero ($H_0: 	heta = 0$).
   - Method: Two-sided, `zero_method='wilcox'`, unconditional asymptotic normal approximation (`method='approx'`, `correction=True`) pinned to `scipy==1.11.4`, `numpy==1.26.4`. Academic caveat explicitly acknowledged regarding asymptotic approximation for small samples.
   - Edge cases: $N_{	ext{paired}} = 0 	o p_{	ext{raw}} = 	ext{NaN}$; all-zero differences ($N_r = 0$) $	o p_{	ext{raw}} = 1.0$.
5. **Reproducible Bootstrap Confidence Intervals:** Resampling entire buildings ($B = 1,000$) with `np.random.Generator(np.random.PCG64(42))`; 95% CI via linear percentile interpolation (`method='linear'`).
6. **Multiple Testing Correction:** Fixed planned family of $M = 16$ hypothesis tests (4 seasons $	imes$ 4 histories). Unavailable tests take placeholder $p = 1.0$, resulting in adjusted $p_{	ext{BH}} = 1.0, p_{	ext{Bonf}} = 1.0$. Bonferroni multiplies available tests by 16; Benjamini-Hochberg ranks all 16 values simultaneously.
7. **Spatial Clustering Limitation:** Because all 315 target buildings reside on only 4 campuses, unobserved campus-level weather and schedule correlation violates mutual independence. **Neither Wilcoxon $p$-values nor bootstrap CIs constitute definitive evidence of independent cross-site generalizability**; both are strictly within-sample descriptive comparisons.

---

## 8. Current Implementation Status & Outstanding Items

### Current State: STRICTLY HALTED
- No forecasting pipelines, model training code, prediction loops, or evaluation scripts have been authorized or executed.
- No artifacts or CSV prediction files exist in the repository.

### Outstanding Items
1. **Model B Seasonal Eligible Donor Counts ($\|\mathcal{D}_{	ext{eligible, ranked}}(T_0, H)\|$):**  
   While Model A seasonal donor counts are fully audited ($1,146; 1,138; 1,160; 1,161$), Model B seasonal donor counts across the 16 conditions remain **`UNRESOLVED`**. They must be computed deterministically during the first authorized pipeline run.
2. **Dedicated 315-Row Building Eligibility Roster CSV:**  
   The individual building-level eligibility CSV (`building_id, cal24_pass, cal72_pass, cal168_pass, cal336_pass, fc80_pass, cohort_pass`) has not been exported to disk. It remains classified as a **`PENDING EMPIRICAL ARTIFACT`**.

---

## 9. Recommended Next Actions

1. **Member 2 Review:** Co-researcher reviews the preserved documentation package, the technical audits, and `pending_member_2_signoff.md`.
2. **Protocol Version 1.8 Drafting:** Incorporate the approved corrections from `protocol_v1.8_correction_register.md` into the formal protocol text.
3. **Formal Dual Sign-Off:** Execute written sign-off on Protocol Version 1.8 by both Member 1 and Member 2.
4. **Stage-Gated Implementation:** Upon dual sign-off, authorize Phase 1 implementation (data loader, eligibility roster export, Model A baseline execution).
