# FORMAL MEMBER 2 DECISION RECORD: PROTOCOL V1.8 INTERFACE SPECIFICATION

**Document Title:** Member 2 Formal Review & Decision Record on Protocol V1.8 Interface Addendum  
**Initial Review Date:** 2026-11-19  
**Supplementary Confirmation Date:** 2026-11-19 (Evening Written Review)  
**Reviewing Member:** Member 2 (Project Co-Lead / Independent Verifier)  
**Target Specifications & Audits Under Review:**
1. `project_handover/05_project_status/v1.8_interface_specification_addendum.md`
2. `project_handover/05_project_status/v1.8_interface_consistency_audit.md`
3. `project_handover/05_project_status/v1.8_final_reconciliation_audit.md`
4. `project_handover/01_protocol/consolidated_experimental_protocol_v1.7.md`

**Document Governance Status:** **MEMBER 2 INDIVIDUAL RESPONSE RECORD ONLY**. This document formally records Member 2's review, conditions, clarifications, and approval states. **It does NOT constitute final joint project approval**, which requires a unified sign-off document executed jointly by Member 1 and Member 2.  
**Protocol Status:** **Protocol Version 1.7 remains strictly unchanged and in force.**  
**Implementation Authority:** **STRICTLY UNAUTHORIZED / HALTED.** No model code, roster generation, prediction calculation, evaluation metrics, or Git commits are authorized by this document.

---

## 1. Executive Summary & Review Scope

On 2026-11-19, Member 2 completed a rigorous technical review of the interface specifications, consistency audits, and reconciliation reports prepared for the proposed Consolidated Experimental Protocol Version 1.8.

The review evaluated five specific architectural and methodological decisions (DEC-01 through DEC-05). Member 2 has determined:
- **DEC-01:** **APPROVED** (Unconditional).
- **DEC-02:** **APPROVED WITH CONDITIONS** (**NOT FULLY CLOSED**).
- **DEC-03:** **CONDITIONAL APPROVAL** (**NOT FULLY CLOSED**).
- **DEC-04:** **APPROVED** (Unconditional principle; mapping table pending confirmation).
- **DEC-05:** **APPROVED WITH CLARIFICATIONS** (**NOT FULLY CLOSED**).

Because DEC-02, DEC-03, and DEC-05 contain open conditions and require technical confirmations, **they are not fully closed**. Full authorization to draft Protocol V1.8 and begin Phase 1 implementation remains withheld pending the final joint ratification of the outstanding items specified in Section 3.

---

## 2. Individual Decision Records (Initial Morning Review)

### DEC-01: Adoption of 1,260-Row Long-Format Eligibility Roster Artifact
- **Decision Status:** **APPROVED** (Fully Closed for Member 2).
- **Specification Evaluated:**  
  Generation of `artifacts/eligibility/building_eligibility_roster.csv` containing exactly 1,260 data rows (315 target buildings $\times$ 4 seasonal origins) and 18 columns, capturing calibration counts, forecast counts, boolean gate flags, and explicit exclusion reason codes.
- **Member 2 Findings & Rationale:**
  - Replacing the unexported single-season 315-row roster with a comprehensive multi-seasonal 1,260-row artifact is scientifically necessary to provide complete longitudinal transparency across all four forecast origins.
  - The 18-column schema defined in `v1.8_clarification_audit.md` Section 4.2 correctly captures all operational gates (24h, 72h, 168h, 336h calibration gates at $\ge 95\%$, and forecast ground truth at $\ge 80\% / 135\text{h}$).
  - Reconciliation against Dataset Audit 2 confirms the seasonal passing cohort counts: Summer = 180, Autumn = 182, Winter = 274, Spring = 285, totaling exactly 921 passing building-season instances and 339 failing instances ($921 + 339 = 1,260$).
- **Action Authorized:** Approved for inclusion in Section 9 of Protocol V1.8.

---

### DEC-02: Adoption of Retained-`NaN` Prediction Interface (1,237,824 Rows)
- **Decision Status:** **APPROVED WITH CONDITIONS** (**NOT FULLY CLOSED**).
- **Specification Evaluated:**  
  Export of `outputs/predictions/predictions.csv` with exactly 1,237,824 rows ($921 \text{ passing target instances} \times 4 \text{ histories} \times 2 \text{ models} \times 168 \text{ hours}$), retaining all 168 hourly rows with `predicted = NaN` for admitted target buildings that fail model-specific donor gates.
- **Member 2 Conditions & Technical Requirements:**
  1. **Strict Distinction Between Cohort Rows and Successful Predictions:** The documentation and pipeline validation suite must strictly maintain that $1,237,824$ rows represents **admitted target cohort cardinality**, not forecast success. A successful prediction row must satisfy $\text{predicted} \in \mathbb{R}$ ($\ge 0.0$ and finite). Model forecast success must be tracked and reported independently by counting non-null predictions.
  2. **Data Leakage & Downstream Aggregation Guard:** The pipeline evaluator must be defensively constructed so that retained `NaN` values cannot accidentally propagate into arithmetic sums or be coerced to $0.0$ by automated DataFrame operations.
  3. **Null Serialization Standard:** Missing actuals and unpredicted values must strictly adhere to RFC 4180 format (empty field `,,` or explicit `"NaN"` for predicted values; empty field `,,` for unobserved actuals).
  4. **Closure Condition:** DEC-02 will be considered fully closed only after Member 1 and Member 2 jointly sign off on the exact automated pre-commit validation script verifying that no `predicted = NaN` row leaks into error metric denominators.

---

### DEC-03: Four-Value `metric_status` Precedence Hierarchy
- **Decision Status:** **CONDITIONAL APPROVAL** (**NOT FULLY CLOSED**).
- **Specification Evaluated:**  
  Adoption of a four-tier diagnostic status enumeration in `outputs/metrics/metrics.csv` (`INVALID_PREDICTION`, `INSUFFICIENT_FORECAST_COVERAGE`, `UNDEFINED_NMAE`, `VALID`) governed by a top-to-bottom precedence hierarchy.
- **Member 2 Technical Clarifications & Conditions:**
  1. **Exact Precedence Hierarchy:**
     - **Precedence 1 (Highest):** `INVALID_PREDICTION` — Model produced no forecast (all 168 predicted values are `NaN`). In this case, $\text{valid\_forecast\_hours} = 0$, `mae = NaN`, `rmse = NaN`, `nmae = NaN`.
     - **Precedence 2:** `INSUFFICIENT_FORECAST_COVERAGE` — Model generated predictions, but mutual valid observed hours $|\mathcal{T}_{\text{eval}, b}| < 135$. Error metrics are set to `NaN`.
     - **Precedence 3:** `UNDEFINED_NMAE` — Model generated valid forecast, mutual hours $|\mathcal{T}_{\text{eval}, b}| \ge 135$, MAE and RMSE are valid finite floats, but mean actual consumption $\bar{y}_b \le 0$ or non-finite. In this case, `nmae = NaN`.
     - **Precedence 4 (Lowest):** `VALID` — All evaluation criteria met; MAE, RMSE, and nMAE are all valid finite floats.
  2. **Pending Confirmation on `mean_actual` for Invalid Predictions:** Member 2 notes the tension between Addendum Section 3.2 (which marked `mean_actual` non-nullable) and the Reconciliation Audit (which set `mean_actual = NaN`). Member 2 accepts the mathematical rationale that $\bar{y}_b$ is defined over $\mathcal{T}_{\text{eval}, b}$ and is therefore `NaN` when $|\mathcal{T}_{\text{eval}, b}| = 0$, but requires this to be formally listed as a pending confirmation until verified against the evaluator module's export routine.
  3. **Status:** **Pending Confirmation**. The exact status definitions and schema constraints remain pending joint confirmation.

---

### DEC-04: Condition-Independent Bootstrap PRNG Seed Policy
- **Decision Status:** **APPROVED** (Principle Approved; Mapping Table Pending Confirmation).
- **Specification Evaluated:**  
  Initialization of the bootstrap PRNG independently per experimental condition $m \in \{0, \dots, 15\}$ using $\text{seed}_m = 42 + m$ with `numpy.random.Generator(numpy.random.PCG64(42 + m))`.
- **Member 2 Findings & Rationale:**
  - Standardizing independent seeds per condition permanently eliminates race conditions, multi-threading non-determinism, and stream distortion caused by empty cohorts ($N_{\text{paired}} = 0$).
  - Fully upholds Protocol V1.7 Section 7.4: uses NumPy's explicit PCG64 bit generator, $B = 1,000$ iterations, and Hyndman & Fan Type 7 linear percentile interpolation (`method='linear'`).
  - Reaffirms the total repudiation of BCa (Bias-Corrected and Accelerated) methods; BCa is not in Protocol V1.7 and must not be used.
- **Pending Confirmation Note:** While the formula $\text{seed}_m = 42 + m$ is approved in principle, the exact canonical mapping table ($m = 4 \times \text{season\_idx} + \text{history\_idx}$) is recorded as a **pending confirmation** to ensure both members verify the exact integer assignments across the 16 conditions.

---

### DEC-05: Decoupled Validation Assertions & Multiplicity Adjustments
- **Decision Status:** **APPROVED WITH CLARIFICATIONS** (**NOT FULLY CLOSED**).
- **Specification Evaluated:**  
  Automated pipeline assertions enforcing data types, row counts, domain bounds, boundary condition handling ($N_{\text{paired}} = 0$ and $N_r = 0$), and multiple comparison adjustment properties.
- **Member 2 Technical Clarifications & Statistical Requirements:**
  1. **Disproof of Naive Assertions:** Member 2 concurs with the mathematical analysis in `v1.8_interface_consistency_audit.md` Section 2.10 proving that naive row-order monotonicity assertions fail because:
     - Under $N_{\text{paired}} = 0$, $p_{\text{raw}} = \text{NaN}$ and $p_{\text{BH}} = 1.0$. Evaluating `NaN <= 1.0` in IEEE 754 arithmetic yields `False`, triggering false-positive assertion crashes.
     - Table rows are ordered chronologically by condition index $m \in \{0, \dots, 15\}$, not by $p$-value rank. Asserting monotonicity along dataframe rows is mathematically invalid.
  2. **Decoupled Three-Tier Assertion Suite:** The pipeline must enforce three distinct assertion blocks:
     - *Tier 1 (Available Tests, $N_{\text{paired}} > 0$):* Assert $0.0 \le p_{\text{raw}} \le p_{\text{BH}} \le p_{\text{Bonf}} \le 1.0$.
     - *Tier 2 (Unavailable Tests, $N_{\text{paired}} = 0$):* Assert $\text{isnan}(p_{\text{raw}})$, $p_{\text{BH}} == 1.0$, $p_{\text{Bonf}} == 1.0$, $\text{isnan}(W)$, and $\text{isnan}(\text{CI})$.
     - *Tier 3 (Monotonicity Verification):* Explicitly sort the 16 conditions by $p_{\text{raw}}$ ascending (with `NaN` placed last) before asserting that $p_{\text{BH}}$ is monotonically non-decreasing.
  3. **Zero Differences Edge Case:** When all paired differences are zero ($N_{\text{paired}} > 0, N_r = 0$), the pipeline must assert $W = 0.0$, $p_{\text{raw}} = 1.0$, $p_{\text{BH}} = 1.0$, $p_{\text{Bonf}} = 1.0$, and $\text{CI}_{95\%} = [0.0, 0.0]$.
  4. **Closure Condition:** DEC-05 remains not fully closed until the validation code is implemented in the test suite and passes unit testing.

---

## 3. Outstanding Confirmations (Initial Review Status)

The following six items constituted the register of outstanding technical confirmations from the initial review:
1. Proposed Fixed Bootstrap Mapping Table (Pending Confirmation).
2. Exact Metric-Status Definitions & Null Serialization (Pending Confirmation).
3. Closure of DEC-02 (Retained-`NaN` Prediction Interface).
4. Closure of DEC-03 (Metrics CSV Schema & Status Precedence).
5. Closure of DEC-05 (Decoupled Statistical Validation Assertions).
6. Execution of Joint Ratification Document.

---

## 4. Current Project Governance & Operational Constraints

1. **Protocol Immobility:** `consolidated_experimental_protocol_v1.7.md` remains the active, authoritative benchmark. It has not been edited, and Protocol V1.8 has not been created or drafted.
2. **Implementation Halt Reaffirmed:**  
   - Model A and Model B code implementation is **STRICTLY UNAUTHORIZED**.
   - Generation of `building_eligibility_roster.csv` is **STRICTLY UNAUTHORIZED**.
   - Prediction generation (`predictions.csv`) is **STRICTLY UNAUTHORIZED**.
   - Metric evaluation and statistical hypothesis testing are **STRICTLY UNAUTHORIZED**.
3. **Git Cleanliness:** No commits, branch creations, staging, or remote pushes are permitted.

---

## 5. Supplementary Written Confirmation by Member 2 (Dated: 2026-11-19, Evening Review)

Following further technical review and review of the reconciliation audit reports, Member 2 submitted the following formal supplementary determinations on 2026-11-19:

### 5.1 Updated Decision Confirmations

#### 1. DEC-02 (Retained-`NaN` Prediction Interface): **APPROVED**
- **Schema Confirmed:** The 9-column long-format schema (`season, forecast_start, building_id, site_id, history_days, model, timestamp, actual, predicted`) is **APPROVED UNCHANGED**.
- **Intentional Unavailability Semantics:** The assignment of `predicted = NaN` is approved strictly for **intentionally unavailable predictions** (i.e. where a target building admitted to the Common Target Cohort fails model eligibility gates, such as Model B finding fewer than 5 ranked donors, or Model A having a non-positive calibration mean).
- **Operational Failure Logging Mandate:** To ensure that computational crashes or system faults are never conflated with methodological model dropouts, Member 2 mandates that any runtime execution exception, unhandled error, or hardware failure must be logged to a **separate pipeline execution failure log** (`outputs/logs/pipeline_failures.log`), rather than silently emitting `NaN` predictions.

#### 2. DEC-03 (Four-Value `metric_status` Precedence Hierarchy): **APPROVED**
- **Enumeration Confirmed:** The four exact status labels are **APPROVED**:
  1. `INVALID_PREDICTION`
  2. `INSUFFICIENT_FORECAST_COVERAGE`
  3. `UNDEFINED_NMAE`
  4. `VALID`
- **Precedence Hierarchy Confirmed:**
  - `INVALID_PREDICTION` (Highest precedence): Triggered when model produced no forecast; $\text{valid\_forecast\_hours} = 0$, all error metrics (`mae`, `rmse`, `nmae`) are `NaN`, and `mean_actual` is serialized as `"NaN"`.
  - `INSUFFICIENT_FORECAST_COVERAGE`: Triggered when model produced a point forecast, but mutual valid evaluation hours $|\mathcal{T}_{\text{eval}, b}| < 135$; error metrics are set to `NaN`.
  - `UNDEFINED_NMAE`: Triggered when forecast is valid, $|\mathcal{T}_{\text{eval}, b}| \ge 135$, MAE and RMSE are valid finite floats, but mean actual ground-truth consumption $\bar{y}_b \le 0$; `nmae` is set to `NaN`.
  - `VALID` (Lowest precedence): Triggered when all criteria are met; MAE, RMSE, and nMAE are all valid finite floats.

#### 3. DEC-04 (Condition-Independent Bootstrap PRNG Seed Policy & Canonical Mapping): **APPROVED**
- **Seed Policy Confirmed:** Approved using $\text{seed}_m = 42 + m$ with `numpy.random.Generator(numpy.random.PCG64(42 + m))` and Hyndman & Fan Type 7 linear percentile interpolation ($B = 1,000$ iterations).
- **Fixed Canonical Mapping Approved:** The 16 experimental conditions are strictly mapped to condition index $m \in \{0, \dots, 15\}$ in chronological season-major, history-minor order:
  - **Summer 2016 ($m = 0 \dots 3$):**
    - $m = 0$: 24h (1d) $\implies \text{Seed } 42$
    - $m = 1$: 72h (3d) $\implies \text{Seed } 43$
    - $m = 2$: 168h (7d) $\implies \text{Seed } 44$
    - $m = 3$: 336h (14d) $\implies \text{Seed } 45$
  - **Autumn 2016 ($m = 4 \dots 7$):**
    - $m = 4$: 24h (1d) $\implies \text{Seed } 46$
    - $m = 5$: 72h (3d) $\implies \text{Seed } 47$
    - $m = 6$: 168h (7d) $\implies \text{Seed } 48$
    - $m = 7$: 336h (14d) $\implies \text{Seed } 49$
  - **Winter 2017 ($m = 8 \dots 11$):**
    - $m = 8$: 24h (1d) $\implies \text{Seed } 50$
    - $m = 9$: 72h (3d) $\implies \text{Seed } 51$
    - $m = 10$: 168h (7d) $\implies \text{Seed } 52$
    - $m = 11$: 336h (14d) $\implies \text{Seed } 53$
  - **Spring 2017 ($m = 12 \dots 15$):**
    - $m = 12$: 24h (1d) $\implies \text{Seed } 54$
    - $m = 13$: 72h (3d) $\implies \text{Seed } 55$
    - $m = 14$: 168h (7d) $\implies \text{Seed } 56$
    - $m = 15$: 336h (14d) $\implies \text{Seed } 57$
  Within each season, history order is strictly ordered: $24\text{h}, 72\text{h}, 168\text{h}, 336\text{h}$.

#### 4. DEC-05 (Decoupled Statistical Validation Assertions): **APPROVED WITH CLARIFICATIONS**
- **Status Preserved:** DEC-05 retains its exact status of **APPROVED WITH CLARIFICATIONS** (**NOT FULLY CLOSED**).
- **Requirements Preserved:** The three-tier decoupled assertion rules, safe IEEE 754 NaN handling for $N_{\text{paired}} = 0$, all-zero differences handling ($W = 0.0, p = 1.0, \text{CI} = [0.0, 0.0]$), and rank-sorted Benjamini-Hochberg step-up verification remain fully active as specified in Section 2.5. No additional approval is invented.

---

### 5.2 Mandatory Governance Reaffirmations

1. **Implementation & Roster Generation Remain on Hold:**  
   Member 2 explicitly confirms that **implementation, dataset generation, roster generation, and forecast predictions remain strictly on hold** pending formal joint ratification.
2. **Individual Review Scope:**  
   This document records **Member 2's individual review and determinations only**. Neither Member 1's approval nor final joint approval is marked as complete in this document; joint ratification must be established in a separate, dedicated joint sign-off document executed by both members.
3. **Protocol Immobility:**  
   Protocol Version 1.7 remains completely unchanged. No modifications have been made to Protocol V1.7, the V1.8 Addendum, or any existing audit reports.

---

*Decision record updated on 2026-11-19 following Member 2 supplementary written review. Implementation remains strictly halted pending joint sign-off.*
