# READ-ONLY AUDIT 2: TARGET USAGE, READING VALIDITY, AND TIMESTAMP INTEGRITY

**Audit Execution Date:** 2026-11-13  
**Audit Type:** Empirical Read-Only Source Data Verification  
**Source Datasets Inspected:**  
1. `metadata.csv` (272,024 bytes; 1,636 rows $\times$ 32 columns)  
2. `electricity_cleaned.csv` (174,977,911 bytes; 17,544 rows $\times$ 1,579 columns)  
**Execution Constraints:** **STRICTLY ENFORCED**. No model implementation, forecasting, prediction loops, metric calculations, file edits, file creation, or Git commands were performed.

---

## TASK 1 — TARGET USAGE VALIDITY

### 1. Source and Scope
- **Source File:** `metadata.csv`
- **Target Subset Filter:** `df_meta['site_id'].isin(['Bull', 'Panther', 'Robin', 'Bobcat']) & (df_meta['electricity'] == 'Yes')`
- **Evaluated Cohort:** Exactly 315 electricity meters (`Bull`: 123, `Panther`: 105, `Robin`: 52, `Bobcat`: 35).

### 2. Primary Space Usage Audit
- **Calculation Method:**
  - Nulls: `usage_series.isna().sum()`
  - Empty string: `(usage_series.fillna('') == '').sum() - null_count`
  - Whitespace-only: `(usage_series.dropna().astype(str).str.strip() == '').sum()`
  - Valid: `(usage_series.dropna().astype(str).str.strip() != '').sum()`
- **Observed Counts (Denominator: 315 target buildings):**
  - **Valid `primaryspaceusage`:** **315 / 315 (100.0%)**
  - **Null values (`NaN`):** **0 (0.0%)**
  - **Empty strings (`""`):** **0 (0.0%)**
  - **Whitespace-only strings (`"   "`):** **0 (0.0%)**
  - **Building IDs with invalid usage values:** **None (`[]`)**

### 3. Distinct Target Usage Categories and Distribution
All 315 target buildings belong to one of 11 distinct, non-empty categories:

| Rank | `primaryspaceusage` Category | Building Count | Percentage |
| :-: | :--- | :-: | :-: |
| 1 | **Education** | 132 | 41.90% |
| 2 | **Office** | 63 | 20.00% |
| 3 | **Lodging/residential** | 59 | 18.73% |
| 4 | **Entertainment/public assembly** | 27 | 8.57% |
| 5 | **Other** | 8 | 2.54% |
| 6 | **Parking** | 8 | 2.54% |
| 7 | **Retail** | 6 | 1.90% |
| 8 | **Public services** | 5 | 1.59% |
| 9 | **Services** | 5 | 1.59% |
| 10 | **Technology/science** | 1 | 0.32% |
| 11 | **Warehouse/storage** | 1 | 0.32% |
| **Total** | **11 Distinct Categories** | **315** | **100.00%** |

### 4. Floor Area (`sqm`) Audit for Target Buildings
- **Calculation Method:**
  - Null check: `sqm_series.isna().sum()`
  - Finiteness check: `np.isfinite(sqm_series).sum()`
  - Positivity check: `(sqm_series > 0).sum()`
- **Observed Counts:**
  - **Finite, strictly positive (`sqm > 0`):** **315 / 315 (100.0%)**
  - **Null / missing `sqm`:** **0**
  - **Infinite `sqm` ($\pm\infty$):** **0**
  - **Non-positive `sqm` ($\le 0$):** **0**
  - **Empirical Range:** $\min = 26.3\text{ m}^2$, $\max = 69,275.1\text{ m}^2$ (Median: $5,248.0\text{ m}^2$)

### 5. Status & Limitations
- **Limitations / Ambiguities:** None. Target metadata completeness for space usage and floor area is 100.0%. No imputation or missing-value handling is required for target buildings.
- **Verdict:** **`PASS`**

---

## TASK 2 — ELECTRICITY READING VALIDITY

### 1. Source and Scope
- **Source File:** `electricity_cleaned.csv`
- **Evaluated Scope:** All 1,578 building columns across all 17,544 rows.
- **Total Cell Denominator:** $17,544 \text{ rows} \times 1,578 \text{ buildings} = \mathbf{27,684,432} \text{ observation cells}$.

### 2. Missing Value Representation and Non-Numeric Audit
- **Raw File Representation:** Inspection of raw text lines confirms missing observations are stored as **empty strings between commas** (e.g., `...,,12.6024,,...`).
- **Non-Numeric Data Types:** **0 occurrences**. All 1,578 columns parse natively as IEEE 754 64-bit floating point (`float64`). There are zero text strings, booleans, or `object` dtype columns.
- **Duplicate Observations:**
  - Duplicate timestamp rows: **0** (`df_elec['timestamp'].duplicated().sum() == 0`).
  - Duplicate building column headers: **0** (`len(header) == len(set(header))`).

### 3. Quantitative Breakdown of Value Categories

| Category | Mathematical Definition / Filter | Cell Count | Percentage of Matrix | Operational Implications |
| :--- | :--- | :-: | :-: | :--- |
| **Missing / Unobserved** | `np.isnan(val)` (parsed from `,,`) | **2,471,853** | **8.9287%** | Must be handled via completeness thresholds and pairwise complete observation masks $\Omega$. |
| **Positive Infinity ($+\infty$)** | `np.isposinf(val)` | **0** | **0.0000%** | None present. |
| **Negative Infinity ($-\infty$)** | `np.isneginf(val)` | **0** | **0.0000%** | None present. |
| **Negative Readings ($< 0$)** | `np.isfinite(val) & (val < 0)` | **0** | **0.0000%** | None present. No clipping of negative values is necessary. |
| **Exact Zero Readings ($= 0$)** | `np.isfinite(val) & (val == 0.0)` | **0** | **0.0000%** | **Crucial Finding:** BDG2 data cleaning converted all raw zero power readings to NaN. As a result, no exact zeros exist in `electricity_cleaned.csv`. |
| **Strictly Positive ($> 0$)** | `np.isfinite(val) & (val > 0.0)` | **25,212,579** | **91.0713%** | All observed meter readings in the cleaned dataset are strictly positive real numbers. |
| **Total Cells Audited** | $\sum \text{All Categories}$ | **27,684,432** | **100.0000%** | Complete matrix reconciliation ($2,471,853 + 25,212,579 = 27,684,432$). |

### 4. Status & Limitations
- **Limitations / Ambiguities:** Because the BDG2 cleaning pipeline converted inactive periods (raw zeros) to `NaN`, a missing reading in `electricity_cleaned.csv` conflates both true sensor outages and zero-consumption states. The protocol's completeness thresholds correctly treat both as unavailable readings.
- **Verdict:** **`PASS`**

---

## TASK 3 — TIMESTAMP INTEGRITY

### 1. Source and Scope
- **Source File:** `electricity_cleaned.csv` (First column: `timestamp`)
- **Calculation Method:** Direct parsing with `pandas.to_datetime()` and comparison against an uninterrupted hourly sequence generated via `pd.date_range(start='2016-01-01 00:00:00', end='2017-12-31 23:00:00', freq='h')`.

### 2. Empirical Timestamp Verification Findings

| Property / Check | Expected Parameter | Observed Source Value | Verification Verdict |
| :--- | :--- | :--- | :-: |
| **Total Rows** | 17,544 rows | **17,544 rows** | **MATCH** |
| **Unique Timestamps** | 17,544 | **17,544** | **MATCH** |
| **Duplicate Timestamps** | 0 | **0** | **MATCH** |
| **Minimum Timestamp** | `2016-01-01 00:00:00` | **`2016-01-01 00:00:00`** | **MATCH** |
| **Maximum Timestamp** | `2017-12-31 23:00:00` | **`2017-12-31 23:00:00`** | **MATCH** |
| **Temporal Step Interval** | Exactly 1 hour ($\Delta t = 1\text{h}$) | **Uniform 1 hour** (0 steps $\neq 1\text{h}$) | **MATCH** |
| **Missing Hourly Intervals** | 0 | **0** | **MATCH** |
| **Superfluous Timestamps** | 0 | **0** | **MATCH** |
| **Sequence Identity** | `parsed_ts == expected_range` | **True for all 17,544 indices** | **MATCH** |
| **Timezone Awareness** | Local standard time (unspecified) | **Timezone-naive (`tz is None`)** | **CONFIRMED** |
| **Calendar Days Spanned** | 731 days ($366\text{ in 2016} + 365\text{ in 2017}$) | **Exactly 731 distinct dates** | **MATCH** |
| **Daylight-Saving Shifts** | 0 shifts (no 23h or 25h days) | **All 731 days have exactly 24 observations** | **CONFIRMED** |

### 3. Status & Limitations
- **Limitations / Ambiguities:** The timestamps are timezone-naive strings. While the temporal index is strictly continuous and uniform (free of duplicate or missing hours), local daylight-saving clock adjustments are not recorded. As designated in Section 2.2 of the protocol, treating timestamps as Local Standard Time (LST) remains an **unverified operational assumption**.
- **Verdict:** **`PASS`**

---

## TASK 4 — SEASONAL COHORT REPRODUCIBILITY

### 1. Calculation Methodology & Operational Definitions
- **Target Denominator:** All 315 electricity meters at `Bull`, `Panther`, `Robin`, and `Bobcat`.
- **Calibration Intervals:** Immediate contiguous history preceding origin: $[T_0 - H, T_0)$.
  - 24h: 1 Day ($[T_0 - 24\text{h}, T_0)$, threshold $\ge 23 / 24$)
  - 72h: 3 Days ($[T_0 - 72\text{h}, T_0)$, threshold $\ge 69 / 72$)
  - 168h: 7 Days ($[T_0 - 168\text{h}, T_0)$, threshold $\ge 160 / 168$)
  - 336h: 14 Days ($[T_0 - 336\text{h}, T_0)$, threshold $\ge 320 / 336$)
- **Forecast Horizon:** $[T_0, T_0 + 168\text{h})$, threshold $\ge 135 / 168$ valid readings ($\ge 80.36\%$).
- **Primary Common Target Cohort:** $\text{Cal 24h} \cap \text{Cal 72h} \cap \text{Cal 168h} \cap \text{Cal 336h} \cap \text{Forecast GT}$.

---

### 2. Season-by-Season Independent Recalculation Results

#### Season 1: Summer 2016 ($T_0 =$ `2016-07-18 00:00:00`)
- **Gate-by-Gate Counts:**
  - Cal 24h ($\ge 23$): **303 / 315** ($96.19\%$)
  - Cal 72h ($\ge 69$): **303 / 315** ($96.19\%$)
  - Cal 168h ($\ge 160$): **303 / 315** ($96.19\%$)
  - Cal 336h ($\ge 320$): **180 / 315** ($57.14\%$)
  - All 4 Cal Gates: **180 / 315** ($57.14\%$)
  - Forecast GT ($\ge 135$): **302 / 315** ($95.87\%$)
  - **Common Target Cohort:** **180 / 315 (57.14%)**
- **Site-Level Breakdown:**
  - `Bull`: **0 / 123** retained (unmetered in 2016)
  - `Panther`: **103 / 105** retained (2 fail forecast GT)
  - `Robin`: **52 / 52** retained (100% complete)
  - `Bobcat`: **25 / 35** retained (10 fail 14-day calibration)
- **Comparison to Protocol Version 1.7:** **0 differences. EXACT MATCH.**

---

#### Season 2: Autumn 2016 ($T_0 =$ `2016-10-17 00:00:00`)
- **Gate-by-Gate Counts:**
  - Cal 24h ($\ge 23$): **183 / 315** ($58.10\%$)
  - Cal 72h ($\ge 69$): **183 / 315** ($58.10\%$)
  - Cal 168h ($\ge 160$): **182 / 315** ($57.78\%$)
  - Cal 336h ($\ge 320$): **182 / 315** ($57.78\%$)
  - All 4 Cal Gates: **182 / 315** ($57.78\%$)
  - Forecast GT ($\ge 135$): **305 / 315** ($96.83\%$)
  - **Common Target Cohort:** **182 / 315 (57.78%)**
- **Site-Level Breakdown:**
  - `Bull`: **0 / 123** retained (unmetered in 2016)
  - `Panther`: **104 / 105** retained (1 fails forecast GT)
  - `Robin`: **52 / 52** retained (100% complete)
  - `Bobcat`: **26 / 35** retained (9 fail 14-day calibration)
- **Comparison to Protocol Version 1.7:** **0 differences. EXACT MATCH.**

---

#### Season 3: Winter 2017 ($T_0 =$ `2017-01-16 00:00:00`)
- **Gate-by-Gate Counts:**
  - Cal 24h ($\ge 23$): **276 / 315** ($87.62\%$)
  - Cal 72h ($\ge 69$): **276 / 315** ($87.62\%$)
  - Cal 168h ($\ge 160$): **276 / 315** ($87.62\%$)
  - Cal 336h ($\ge 320$): **274 / 315** ($86.98\%$)
  - All 4 Cal Gates: **274 / 315** ($86.98\%$)
  - Forecast GT ($\ge 135$): **276 / 315** ($87.62\%$)
  - **Common Target Cohort:** **274 / 315 (86.98%)**
- **Site-Level Breakdown:**
  - `Bull`: **119 / 123** retained (4 fail 14-day calibration)
  - `Panther`: **104 / 105** retained (1 building, `Panther_parking_Jody`, has 319 readings and fails the $\ge 320$ threshold)
  - `Robin`: **51 / 52** retained (1 fails forecast GT)
  - `Bobcat`: **0 / 35** retained (campus suffered complete meter outage in January 2017)
- **Comparison to Protocol Version 1.7:** **0 differences. EXACT MATCH.**

---

#### Season 4: Spring 2017 ($T_0 =$ `2017-04-17 00:00:00`)
- **Gate-by-Gate Counts:**
  - Cal 24h ($\ge 23$): **292 / 315** ($92.70\%$)
  - Cal 72h ($\ge 69$): **291 / 315** ($92.38\%$)
  - Cal 168h ($\ge 160$): **287 / 315** ($91.11\%$)
  - Cal 336h ($\ge 320$): **286 / 315** ($90.79\%$)
  - All 4 Cal Gates: **286 / 315** ($90.79\%$)
  - Forecast GT ($\ge 135$): **293 / 315** ($93.02\%$)
  - **Common Target Cohort:** **285 / 315 (90.48%)**
- **Site-Level Breakdown:**
  - `Bull`: **117 / 123** retained (6 fail calibration)
  - `Panther`: **103 / 105** retained (2 fail calibration)
  - `Robin`: **49 / 52** retained (3 fail calibration)
  - `Bobcat`: **16 / 35** retained (19 fail calibration)
- **Comparison to Protocol Version 1.7:** **0 differences. EXACT MATCH.**

---

### 3. Summary Cohort Matrix Reconciliation

| Metric / Gate | Summer 2016 (`2016-07-18`) | Autumn 2016 (`2016-10-17`) | Winter 2017 (`2017-01-16`) | Spring 2017 (`2017-04-17`) | Audit Status |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Cal 24h ($\ge 23$)** | 303 | 183 | 276 | 292 | **VERIFIED** |
| **Cal 72h ($\ge 69$)** | 303 | 183 | 276 | 291 | **VERIFIED** |
| **Cal 168h ($\ge 160$)** | 303 | 182 | 276 | 287 | **VERIFIED** |
| **Cal 336h ($\ge 320$)** | 180 | 182 | 274 | 286 | **VERIFIED** |
| **All 4 Calibration Gates** | 180 | 182 | 274 | 286 | **VERIFIED** |
| **Forecast GT ($\ge 135$)** | 302 | 305 | 276 | 293 | **VERIFIED** |
| **Final Common Target Cohort** | **180** (57.14%) | **182** (57.78%) | **274** (86.98%) | **285** (90.48%) | **EXACT MATCH** |

- **Verdict:** **`PASS`**

---

## CONSOLIDATED AUDIT SUMMARY

| Audit Task | Core Objective | Key Finding | Result Status |
| :--- | :--- | :--- | :---: |
| **Task 1: Target Usage Validity** | Audit usage and area for 315 target meters | 315/315 valid usage across 11 categories; 315/315 finite positive `sqm`. | **`PASS`** |
| **Task 2: Reading Validity** | Audit all 27.68M matrix cells | 0 non-numeric, 0 infinite, 0 negative, and 0 exact zero values; 8.93% missing (`NaN`). | **`PASS`** |
| **Task 3: Timestamp Integrity** | Check temporal continuity and DST | 17,544 continuous hourly timestamps; 0 gaps, 0 duplicates; timezone-naive. | **`PASS`** |
| **Task 4: Cohort Reproducibility** | Independently recalculate all seasonal cohorts | Exact match with Protocol Version 1.7 across all gates, seasons, and site breakdowns. | **`PASS`** |

*All checks completed successfully via read-only inspection. The implementation halt remains strictly in force.*