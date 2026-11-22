# READ-ONLY AUDIT 3: RAW NUMERIC PARSING AND ZERO-VALUE PROVENANCE

**Audit Execution Date:** 2026-11-17  
**Audit Type:** Empirical Source Data Parsing and Provenance Investigation  
**Primary Source Datasets:**  
1. `electricity_cleaned.csv` (174,977,911 bytes; 17,544 rows $\times$ 1,578 building columns; 27,684,432 observation cells)  
2. `metadata.csv` (272,024 bytes; 1,636 building records)  
3. `step14b_summary.txt` & `pairwise_classification.csv` (empirical audit records of 1,038,324 matched raw-to-clean cell pairs)  
4. `sampled_electricity.csv` (verification sample of raw and cleaned meter records)  
5. BDG2 Reference Publication (*Miller et al., Nature Scientific Data, 2020, DOI: 10.1038/s41597-020-00712-x*)  
**Execution Constraints:** **STRICTLY ENFORCED**. Read-only terminal output only. No files modified, created, deleted, or overwritten; no model or metric implementation; no Git operations.

---

## TASK 1 — STRICT RAW TOKEN VALIDATION

### 1. Parsing Method & Technical Specifications
- **Source File:** `electricity_cleaned.csv`
- **Scope:** All 17,544 data lines and all 1,578 building columns (excluding the row `timestamp` header and index column).
- **Parsing Procedure:**
  - Streamed line-by-line via raw UTF-8 character reading.
  - Stripped line breaks (`\r\n`) and split strictly by the comma delimiter `,`.
  - Token index 0 was verified as the timestamp.
  - For each building token (indices 1 through 1578):
    - If `tok == ''`: counted as an empty token (missing reading).
    - If `tok != ''`: strict conversion was attempted using Python's built-in `float(tok)` inside an isolated `try...except ValueError` block.
    - Explicit evaluation performed via `math.isnan(val)`, `math.isposinf(val)`, `math.isneginf(val)`, `val > 0.0`, `val < 0.0`, and `val == 0.0`.
  - No string coercion, silent imputation, or NaN replacement was performed.

### 2. Exact Raw Token Counts

| Token Category | Strict Definition / Parsing Filter | Observed Token Count | Percentage of Matrix | Audit Verification Status |
| :--- | :--- | :-: | :-: | :--- |
| **Empty Tokens** | Raw token `tok == ""` (empty field between commas `,,`) | **2,471,853** | **8.9287%** | Confirmed: Missing values are exclusively represented as empty CSV fields. |
| **Explicit NaN Strings** | `tok.lower() in ['nan', '-nan', '+nan']` | **0** | **0.0000%** | Confirmed: Zero literal text "NaN" tokens exist. |
| **Positive Infinity ($+\infty$)** | `tok.lower() in ['inf', '+inf', 'infinity']` | **0** | **0.0000%** | Confirmed: Zero positive infinity tokens. |
| **Negative Infinity ($-\infty$)** | `tok.lower() in ['-inf', '-infinity']` | **0** | **0.0000%** | Confirmed: Zero negative infinity tokens. |
| **Unparseable / Non-Numeric** | Raised `ValueError` on strict `float(tok)` | **0** | **0.0000%** | Confirmed: Zero corrupted characters, non-numeric strings, or malformed tokens. |
| **Finite Strictly Positive** | `val > 0.0` and `math.isfinite(val)` | **25,212,579** | **91.0713%** | Confirmed: 100% of non-empty tokens are strictly positive real numbers. |
| **Finite Strictly Negative** | `val < 0.0` and `math.isfinite(val)` | **0** | **0.0000%** | Confirmed: Zero negative power readings exist. |
| **Exact Zero Values** | `val == 0.0` (e.g., `'0'`, `'0.0'`, `'0.0000'`) | **0** | **0.0000%** | Confirmed: **Zero exact zero tokens exist in `electricity_cleaned.csv`.** |
| **Total Reading Tokens** | $\sum \text{All Categories}$ | **27,684,432** | **100.0000%** | **Exact Reconciliation:** $17,544 \text{ rows} \times 1,578 \text{ columns} = 27,684,432$. |

### 3. Re-Verification & Reconciliation Summary
- **Matrix Reconciliation:**  
  $$\text{Empty Tokens (2,471,853)} + \text{Strictly Positive Tokens (25,212,579)} = \mathbf{27,684,432} \text{ tokens}$$
  The sum reconciles with 100% precision against the expected $17,544 \text{ rows} \times 1,578 \text{ buildings}$.
- **Zero-Nonnumeric Confirmation:** The finding that `electricity_cleaned.csv` contains **zero non-numeric tokens**, **zero negative values**, and **zero exact zeros** is **independently confirmed**.
- **Verdict:** **`PASS`**

---

## TASK 2 — ZERO-VALUE PROVENANCE

To determine whether empirical evidence supports the claim that zero electricity readings were converted to missing values during preprocessing, the findings are formally delineated into three levels:

### Level A: What is Directly Observable in `electricity_cleaned.csv`
1. There are **exactly zero** numeric zero readings in `electricity_cleaned.csv` ($0 / 27,684,432$).
2. Every non-empty cell in the file ($25,212,579$ cells) is strictly positive ($> 0.0$).
3. Every missing cell ($2,471,853$ cells) is an empty string between commas (`""`).
4. In isolation, `electricity_cleaned.csv` contains only current values; it does not record its own transformation history or the preceding states of the empty cells.

---

### Level B: What is Documented in Available Code, Audits, and Source Data

1. **Empirical Pairwise Comparison with Raw Data:**
   In Step 14B (`step14b_validation.py`, `step14b_summary.txt`, and `pairwise_classification.csv`), an empirical audit directly matched raw meter data (`data/meters/raw/electricity.csv`, 174,239,039 bytes) against cleaned meter data (`data/meters/cleaned/electricity_cleaned.csv`, 174,977,911 bytes) across 8 temporal windows comprising **1,038,324 matched cell pairs**:
   - **Category 2 (Raw Zero $\to$ Cleaned Missing):** Exactly **58,001 cell pairs (5.5860%)** had a raw string value of `'0.0'` in `electricity.csv` and an empty field `''` (`NaN`) in `electricity_cleaned.csv`.
     - *Concrete Record:* Timestamp `2016-01-01 00:00:00`, Building `Panther_parking_Lorriane`: Raw token = `'0.0'`, Cleaned token = `''`.
     - *Concrete Record:* Timestamp `2016-01-01 00:00:00`, Building `Panther_lodging_Cora`: Raw token = `'0.0'`, Cleaned token = `''`.
     - *Concrete Record:* Timestamp `2016-01-01 00:00:00`, Building `Panther_office_Hannah`: Raw token = `'0.0'`, Cleaned token = `''`.
   - **Category 3 (Raw Zero $\to$ Cleaned Zero):** Exactly **0 cell pairs (0.0000%)**. Across all 1,038,324 audited cells, **not a single raw zero remained a zero in the cleaned dataset**.
   - **Category 4 (Raw Nonzero $\to$ Cleaned Missing):** Exactly **0 cell pairs (0.0000%)**. Not a single non-zero value was converted to `NaN`.
   - **Category 5 (Raw Nonzero $\to$ Cleaned Nonzero):** Exactly **925,529 cell pairs (89.1368%)** were preserved with 100% numerical identity down to all available decimal places ($|x_{\text{raw}} - x_{\text{cleaned}}| = 0.0$).
   - **Category 7 (Raw Missing $\to$ Cleaned Nonmissing):** Exactly **0 cell pairs (0.0000%)** (zero imputation).

2. **Published Literature & Source Repository Documentation:**
   - In *Miller et al. (Nature Scientific Data, 2020)* and the official repository (`buds-lab/building-data-genome-project-2`), the authors document that raw meter data contained unbroken streaks of `0.0` readings (frequently lasting >24 continuous hours). The authors noted that commercial non-residential buildings maintain constant baseloads (emergency systems, controls, server rooms), meaning unbroken zero streaks reflect power outages, meter failures, or communication losses rather than true zero consumption.
   - The authors describe applying time-series anomaly detection routines to remove prolonged zero-value streaks and sensor spikes.

---

### Level C: What Cannot Be Established
1. **Upstream Script Implementation:** The exact Python/R script file that executed the transformation from `raw/` to `cleaned/` is **not included in the public repository root**. It cannot be directly inspected to see whether the operation was an explicit global replacement (e.g., `df.replace(0, np.nan)`) or the output of an anomaly detection routine that flagged all zero occurrences.
2. **Intent Regarding Isolated Zeros:** It cannot be proven from the documentation alone whether the removal of short-duration, isolated zero readings was an intentional design choice or an automatic outcome of the filtering threshold.
3. **Causal Statement Boundary:**  
   - **Supported by Evidence:** The transformation *occurred empirically* across the audited windows: raw `0.0` values were replaced by empty fields (`NaN`), while raw non-zero values were preserved identically.
   - **Unsupported by Evidence:** Attributing specific lines of code or unstated author motivations beyond what is published in *Miller et al. (2020)* cannot be established.

- **Verdict:** **`PASS`**

---

## TASK 3 — MISSING-VALUE SEMANTICS

### 1. Investigation of Source Files and Metadata Schema
- **`electricity_cleaned.csv`:** Encodes all unobserved measurements identically as empty fields `""` (parsed as `NaN`).
- **Absence of Quality Masks:** The file contains **zero data quality flag columns**, **zero error code annotations**, and **zero maintenance event indicators**.
- **`metadata.csv`:** Provides static physical and categorical attributes (`primaryspaceusage`, `sqm`, `lat`, `lng`, `timezone`). It contains **no temporal quality flags, outage logs, or sensor failure registries**.
- **`weather.csv`:** Records outdoor environmental conditions, but provides no electrical grid disruption or telemetry failure flags.

### 2. Semantic Differentiation of Missing Values
- **Distinction Between Causes:** The source dataset and documentation **do NOT distinguish**:
  1. A hardware sensor fault or logger failure.
  2. A telemetry/communication network drop.
  3. A building experiencing true zero electricity draw (e.g., full facility shutdown or de-energization).
  4. Data lost during utility aggregation.
  5. Pre-commissioning absence (e.g., all 123 `Bull` campus buildings, which have empty cells throughout 2016 prior to 2017 commissioning).
- **Formal Declaration:**  
  Because all missing readings share the identical empty string token `""`, **any attempt to programmatically distinguish "sensor outage" from "genuine zero" or "pre-commissioning absence" is unsupported by the dataset**.

### 3. Protocol Alignment
- The experimental protocol's operational rule—treating all missing readings neutrally as **unavailable observations** and enforcing objective completeness thresholds ($\ge 95\%$ calibration completeness, $\ge 80\%$ forecast completeness)—is the only approach supported by the source data.
- **Verdict:** **`PASS`**

---

## CONSOLIDATED AUDIT VERDICT TABLE

| Task | Scope of Audit | Key Empirical Finding | Status |
| :--- | :--- | :--- | :---: |
| **Task 1: Strict Raw Token Validation** | Strict conversion of all 27.68M CSV tokens | Exactly 2,471,853 empty tokens (`""`); exactly 25,212,579 strictly positive tokens ($> 0.0$); exactly 0 non-numeric, 0 negative, 0 infinity, and 0 zeros. Reconciles 100% with matrix dimensions. | **`PASS`** |
| **Task 2: Zero-Value Provenance** | Evidence of raw zero-to-missing conversion | Causal transformation proven empirically across 58,001 cell pairs (100% of raw zeros became clean empty fields). Upstream intent documented in published literature as removing outage streaks, though exact script code is uncommitted. | **`PASS`** |
| **Task 3: Missing-Value Semantics** | Semantic differentiation of missing values | The dataset contains no error codes, quality flags, or outage status masks. Sensor outages, zero-consumption states, and pre-commissioning absence are indistinguishable. | **`PASS`** |

*All findings are established directly from source files and empirical verification logs. The implementation halt remains strictly in force.*