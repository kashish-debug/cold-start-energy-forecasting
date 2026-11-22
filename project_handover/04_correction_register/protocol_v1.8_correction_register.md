# PROTOCOL VERSION 1.8 CORRECTION REGISTER

**Document Type:** Formal Technical Correction Register & Specification Audit  
**Target Specification:** `documentation/consolidated_experimental_protocol_v1.7.md`  
**Planned Target Version:** Consolidated Experimental Protocol Version 1.8  
**Governance State:** **STRICTLY PROPOSED / PENDING DUAL-MEMBER SIGN-OFF**  
**Execution Constraint:** **STRICTLY HALTED**. No model code, forecasting scripts, metric calculations, or Git operations authorized.

---

## 1. Executive Summary & Purpose

This register formally documents every empirical finding, typographical correction, mathematical refinement, and specification clarification identified during technical audits of **Consolidated Experimental Protocol Version 1.7**. It serves as the authoritative blueprint for drafting Protocol Version 1.8 once written approval from both project members is secured.

No methodology change is introduced without explicit dual-member agreement. Operational boundaries between documentation-only refinements and rules governing model execution are strictly delineated.

---

## 2. Mandatory Core Qualifications

### A. Missing-Reading Semantics & Zero-Imputation Boundary
> **Mandatory Policy Statement:**  
> "Empty readings are treated as unavailable observations. The available dataset does not provide sufficient quality flags or temporal metadata to determine the cause of an individual missing observation. Missing values must not be automatically interpreted as zero consumption or a confirmed outage."

- **Empirical Boundary:** In Dataset Audit 3 (Task 2), empirical matching between raw and cleaned data across 1,038,324 sampled cell pairs established that 58,001 raw `0.0` readings were converted to empty cells (`""`/`NaN`). However, **it is NOT claimed that all missing readings originated from raw zero values**. True sensor dropouts, transmission loss, utility logging errors, and pre-commissioning absences (e.g., Bull campus throughout 2016) also manifest identically as empty cells.
- **Operational Rule:** Programmatic imputation of empty cells as `0.0` is strictly forbidden. Missing values are filtered neutrally via objective calibration and forecast completeness thresholds.

### B. Model A Seasonal Donor Eligibility Counts & Swan Participation
- **Initial Denominator:** Exactly 1,263 electricity donor buildings across 15 disjoint sites.
- **Empirically Audited Seasonal Eligible Counts ($|\mathcal{D}_A(T_0)|$):**
  - **Summer 2016 (`2016-07-18 00:00:00`):** **1,146 eligible** (117 excluded; Gate 1 pass: 1,146; Gate 2 pass: 1,191; Gate 3 pass: 1,191).
  - **Autumn 2016 (`2016-10-17 00:00:00`):** **1,138 eligible** (125 excluded; Gate 1 pass: 1,138; Gate 2 pass: 1,192; Gate 3 pass: 1,192).
  - **Winter 2017 (`2017-01-16 00:00:00`):** **1,160 eligible** (103 excluded; Gate 1 pass: 1,160; Gate 2 pass: 1,207; Gate 3 pass: 1,207).
  - **Spring 2017 (`2017-04-17 00:00:00`):** **1,161 eligible** (102 excluded; Gate 1 pass: 1,161; Gate 2 pass: 1,191; Gate 3 pass: 1,191).
- **Swan Campus Contribution Pattern ($N = 19$ Buildings):**
  - All 19 Swan electricity buildings lack `primaryspaceusage` metadata. They are included in Model A's initial pool (1,263) and excluded from Model B's initial pool (1,244).
  - In **Summer 2016** and **Autumn 2016**, all 19 Swan buildings have 0 valid readings (0/672) and fail Gates 1 & 2 (0 eligible).
  - In **Winter 2017**, all 19 Swan buildings begin logging and cover all 24 hours, but accumulate only 302–359 readings out of 672, failing Gate 1 (0 eligible).
  - In **Spring 2017**, all 19 Swan buildings pass all gates (>= 605/672 and 24/24h) and enter $\mathcal{D}_A$.
  - **Key Finding:** **Swan buildings contribute to Model A's global diurnal shape profile ($\bar{P}_{\text{global}}$) if and only if evaluating Spring 2017.**
- **Validity Predicate:** Retains Protocol V1.7's formal definition: `non-null, finite, non-negative` (`np.isfinite(y) & (y >= 0.0)`).

### C. Model B Seasonal Eligible Donor Counts: UNRESOLVED
- **Status:** **`UNRESOLVED`**.
- The initial candidate pool for Model B is exactly **1,244 buildings** (1,263 donors minus 19 Swan buildings with missing space usage).
- The exact number of eligible donors surviving all template gap-interpolation checks, floor-area positivity gates, and 50% pairwise overlap gates ($||\Omega|| \ge 0.50 \times L$) across the **16 experimental conditions** (4 seasons $\times$ 4 calibration lengths) has **NOT yet been calculated** in an empirical read-only audit.
- **Rule:** These counts must not be estimated, guessed, or invented. They must be logged deterministically during the first authorized pipeline run.

### D. Target Building Eligibility & Common Cohort Governance
- **Metadata Completeness:** Dataset Audit 2 (Task 1) confirms that **100.0% of all 315 target electricity buildings** across Bull (123), Panther (105), Robin (52), and Bobcat (35) possess:
  1. Valid, non-null, non-empty `primaryspaceusage` strings across 11 distinct categories.
  2. Finite, strictly positive floor area ($\text{sqm} > 0$, range: $26.3$ to $69,275.1\text{ m}^2$).
- **Cohort Governance:** While all 315 target buildings satisfy Model B static metadata prerequisites, **seasonal common-cohort admission remains strictly governed by meter data completeness**:
  - Universal target calibration completeness: $\ge 95\%$ across all 4 history lengths simultaneously (24h: $\ge 23/24$; 72h: $\ge 69/72$; 168h: $\ge 160/168$; 336h: $\ge 320/336$).
  - Forecast horizon ground-truth completeness: $\ge 80\%$ valid readings in $[T_0, T_0 + 168\text{h})$ ($\ge 135/168$).
- **Verified Common Target Cohorts:** Summer 2016: **180**; Autumn 2016: **182**; Winter 2017: **274**; Spring 2017: **285**.

### E. Building-Level Eligibility Roster (315 Rows): Pending Artifact
- **Status:** **`UNRESOLVED / PENDING EMPIRICAL ARTIFACT`**.
- Protocol V1.7 Section 9 correctly documents that a dedicated 315-row CSV artifact (`building_id, cal24_pass, cal72_pass, cal168_pass, cal336_pass, fc80_pass, cohort_pass`) was not exported during earlier audit runs to preserve strict read-only execution.
- Aggregate counts, retention percentages, and per-campus dropouts are 100% verified, but the physical 315-row file remains classified as a pending deliverable to be exported upon execution authorization.

### F. Source-File Cryptographic Provenance
- **Authoritative Verified Checksums (Scratch Reference Files):**
  - **`electricity_cleaned.csv`:**
    - Size: `174,977,911` bytes
    - SHA-256: `b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3`
    - Upstream Match: Exact 64-character hexadecimal match with the official BDG2 Git-LFS pointer (`oid sha256:b6ffc9b4...`).
  - **`metadata.csv`:**
    - Size: `272,024` bytes
    - SHA-256: `992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02`
    - Upstream Match: Exact 64-character hexadecimal match with the official BDG2 Git-LFS pointer (`oid sha256:992d0b29...`).
- **Historical Provenance Boundary:** Dataset Audits 1, 2, and 3 did not compute or log cryptographic hashes. Therefore, historical byte-identity across earlier audit runs is technically unproven by hash comparison (supported circumstantially by matching file paths, byte sizes, and pre-audit filesystem timestamps). The SHA-256 hashes recorded above establish the immutable cryptographic baseline going forward.

---

## 3. Comprehensive Itemized Correction Register

| # | Protocol Section | Current V1.7 Text / Value | Corrected V1.8 Specification | Issue / Rationale | Classification | Behavior Impact |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Section 3.1** ([Line 57](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L57)) | 15 donor counts sum to 975: `Cockatoo (5)`, `Rat (24)`, `Tiger (112)`, `Mouse` omitted. | Reconciled 15 donor counts sum to 1,263: `Cockatoo (117)`, `Mouse (7)`, `Rat (305)`, remove phantom `Tiger`. | Audit 1 proved drafting typographical errors; actual BDG2 counts sum to 1,263. | **Empirical correction** | **Documentation only** |
| **2** | **Section 5.1 & 6.1** ([Lines 150, 188](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L150)) | Stated as `(\ge 90.02\%)`. | State as `\ge \lceil 672 \times 0.90 \rceil = 605 / 672` valid readings `(\ge 90.03\%)`. | $605/672 = 90.02976\%$, which rounds to $90.03\%$ to 2 decimal places. | **Mathematical correction** | **Documentation only** |
| **3** | **Section 8** ([Lines 404–405](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L404-L405)) | Summary table omits 605/672 completeness gate. | Insert dedicated row: `| **Donor Window Completeness (Models A & B)** | >= 605 / 672 valid readings in [T_0 - 672h, T_0) (>= 90.03%) | Exclude donor from candidate pool. |`. | Corrects omission in quick-reference lookup table. | **Specification clarification** | **Documentation only** |
| **4** | **Section 5.2 & Section 8** ([Lines 164, 405](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L164)) | Global profile formula divides by $|\mathcal{D}_A|$ without zero-denominator guard. | Add explicit defensive guard: *"If $|\mathcal{D}_A(T_0)| = 0$, Model A cannot construct $\bar{P}_{\text{global}}$ and all predictions are invalid ($N_{\text{Model A}} = 0$)."* | Prevents unhandled $1/0$ division; mirrors Model B fewer-than-five rule. | **Specification clarification** | **Documentation only** (defensive guard) |
| **5** | **Section 5.1 & 5.2** ([Lines 150, 166](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L150)) | Uses informal "valid readings"; uses $\mathcal{T}_{\text{calib}, b}$ without superscript $(H)$. | Explicitly restate validity predicate `(non-null, finite, non-negative)`; define $K_{d,h}$; update notation to $\mathcal{T}_{\text{calib}, b}^{(H)}$. | Ensures Section 5 is mathematically self-contained and notationally precise. | **Specification clarification** | **Documentation only** |
| **6** | **Section 5.1** ([Line 158](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L158)) | Unaudited seasonal Model A donor pool counts. | Document verified seasonal donor counts: Summer = 1,146; Autumn = 1,138; Winter = 1,160; Spring = 1,161; document Spring-only Swan participation. | Incorporates verified empirical findings from Model A seasonal audit. | **Empirical correction** | **Documentation only** |
| **7** | **Section 2.2** ([Line 43](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L43)) | Lacks formal dataset missing-value semantics declaration. | Add mandatory missing-value semantics clause (Section 2A above); prohibit zero-imputation. | Preserves Audit 3 evidence boundary and prevents improper imputation. | **Specification clarification** | **Documentation only** |
| **8** | **Section 2.1** ([Line 35](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L35)) | Documents file sizes but omits cryptographic checksums. | Document authoritative SHA-256 hashes (`b6ffc9b4...` and `992d0b29...`) matching Git-LFS. | Establishes cryptographic reproducibility baseline. | **Empirical correction** | **Documentation only** |
| **9** | **Section 6.1** ([Line 181](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L181)) | Model B seasonal donor counts not yet audited. | Explicitly classify Model B seasonal eligible donor counts across the 16 conditions as **`UNRESOLVED`**. | Transparently marks pending empirical metrics without inventing data. | **Empirical correction** | **Documentation only** |
| **10** | **Section 6.6** ([Line 256](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L256)) | Formula gives arithmetic mean of top-5 templates. | Reaffirm unweighted ensemble averaging ($w_j = 0.20$); state that inverse-distance weighting is not used. | Clarifies approved aggregation structure. | **Specification clarification** | **Documentation only** |
| **11** | **Section 6.4** ([Line 238](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L238)) | Three-component distance formula: $D = 0.50 d_{\text{usage}} + 0.25 d_{\text{area}} + 0.25 d_{\text{shape}}$. | Preserve exact weights ($0.50, 0.25, 0.25$); confirm $50\%$ mutual overlap gate ($||\Omega|| \ge 0.50 L$) and zero-variance penalty ($d_{\text{shape}} = 1.0$). | Mathematically verified; weights sum to 1.00; distances strictly bounded in $[0.0, 1.0]$. | **Specification clarification** | **Documentation only** |
| **12** | **Section 6.5** ([Lines 242–252](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L242-L252)) | Top-5 tie-breaking (Option B) and fewer-than-five rule. | Reaffirm strict IEEE 754 float total order: `(Distance, Usage Mismatch, building_id)`; enforce rejection if eligible donors $< 5$ (never reduce $k$). | Preserves deterministic execution and prevents silent $k$ shrinkage. | **Specification clarification** | **Documentation only** |
| **13** | **Section 7.1 & 7.4** ([Lines 265, 303](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L265)) | Pointwise MAE, RMSE, and comparative macro-averaged nMAE over identical masks. | Formally define evaluation timestamp mask $\mathcal{T}_{\text{eval}, b} = \{t \in [T_0, T_0 + 168\text{h}) \mid y_b[t] \text{ is non-null, finite}\}$; confirm evaluation strictly over $S_{\text{paired}}$. | Prevents comparative evaluation over unequal forecast hours or unmatched building subsets. | **Specification clarification** | **Documentation only** |
| **14** | **Section 7.4** ([Lines 308, 321](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L308)) | Wilcoxon signed-rank test under symmetry assumption with asymptotic approximation. | Preserve Wilcoxon formulation ($H_0: \theta = 0$ under symmetry); retain academic caveat that SciPy asymptotic normal approximation is not exact; pin `scipy==1.11.4`, `numpy==1.26.4`. | Formally sound and aligns with SciPy statistical software documentation. | **Specification clarification** | **Documentation only** |
| **15** | **Section 7.4** ([Line 334](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L334)) | Building-level bootstrap confidence intervals ($B = 1,000$). | Preserve building-level resampling with `np.random.Generator(np.random.PCG64(42))` and Hyndman & Fan Type 7 linear percentile interpolation (`method='linear'`). | Enforces deterministic computational environment portability. | **Specification clarification** | **Documentation only** |
| **16** | **Section 7.5** ([Lines 364–373](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L364-L373)) | Clustering limitation extended to both Wilcoxon and bootstrap CIs. | Preserve Section 7.5 verbatim: within-site clustering across 4 campuses violates independence; results are within-sample descriptive statistics, not proof of independent cross-site generalizability. | Methodologically essential; prevents overclaiming generalizability. | **Specification clarification** | **Documentation only** |
| **17** | **Section 7.4 & 8.0** ([Lines 343, 420](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L343)) | Multiplicity adjustment across fixed $M = 16$ family with unavailable placeholder. | Preserve 16-test family adjustment: unavailable tests ($N_{\text{paired}} = 0$) take raw $p = \text{NaN}$, placeholder $p = 1.0$, adjusted $p_{\text{BH}} = 1.0, p_{\text{Bonf}} = 1.0$; available tests multiply by 16 for Bonferroni; BH ranks all 16. | Mathematically coherent; prevents family shrinkage when comparisons drop out. | **Mathematical correction** | **Documentation only** |
| **18** | **Section 9** ([Line 434](file:///c:/Users/Hp/OneDrive/Desktop/cold-start-energy-forecasting/documentation/consolidated_experimental_protocol_v1.7.md#L434)) | 315-row building eligibility roster artifact. | Reaffirm classification of the 315-row CSV export as **`UNRESOLVED / PENDING EMPIRICAL ARTIFACT`** to be generated during authorized execution. | Transparently maintains separation between audited aggregates and unexported files. | **Specification clarification** | **Documentation only** |

---

## 4. Categorized Action Lists

### A. Corrections That Can Be Made Without Changing Methodology
These adjustments correct documented typographical errors, arithmetic rounding, omitted reference table rows, and missing mathematical guards without altering experimental design or model logic:
1. Reconcile Section 3.1 donor campus list to sum to 1,263 (Entry 1).
2. Correct $605/672$ percentage from $90.02\%$ to $90.03\%$ in Sections 5.1 and 6.1 (Entry 2).
3. Insert missing $605/672$ donor window completeness row in Section 8 (Entry 3).
4. Add empty donor-set defensive guard ($|\mathcal{D}_A| = 0$) in Section 5.2 and Section 8 (Entry 4).
5. Explicitly restate validity predicate and refine notation to $\mathcal{T}_{\text{calib}, b}^{(H)}$ in Section 5 (Entry 5).
6. Document verified seasonal Model A donor pool counts ($1,146; 1,138; 1,160; 1,161$) and Spring-only Swan participation (Entry 6).
7. Incorporate mandatory missing-value semantics clause and zero-imputation prohibition in Section 2 (Entry 7).
8. Record verified SHA-256 hashes for reference files in Section 2.1 (Entry 8).

### B. Decisions Requiring Explicit Approval from Both Members
These items involve formal research governance, statistical interpretation boundaries, and interface contracts:
1. **Donor Inventory Ratification:** Formal confirmation by Member 2 that correcting the printed donor list to 1,263 resolves the Section 3.1 drafting error while preserving the 4 target holdout campuses.
2. **Model B Top-5 Aggregation Ratification:** Reaffirmation by both members that Model B ensemble synthesis remains an unweighted arithmetic mean ($w_j = 0.20$), rejecting inverse-distance weighting.
3. **Dual-Test Clustering Limitation:** Formal agreement that spatial clustering across the 4 campuses limits the interpretation of both Wilcoxon $p$-values and bootstrap CIs to within-sample cohort descriptions.
4. **Multiplicity Adjustment Placeholder Protocol:** Ratification of the 16-test family adjustment rule (raw $p = \text{NaN}$, placeholder $p = 1.0$, adjusted $p_{\text{BH}} = 1.0, p_{\text{Bonf}} = 1.0$).
5. **Absence of Standalone `integration_contract.md`:** Formal agreement that CSV interface contracts are governed directly by Sections 6 and 8 of the protocol document.

### C. Items That Remain Unresolved
1. **Model B Seasonal Eligible Donor Counts:** The exact count of Model B donors surviving all similarity gates across the 16 conditions has not yet been audited.
2. **Dedicated 315-Row Eligibility Roster CSV Artifact:** Physical export of the individual building eligibility roster remains pending authorized script execution.

---

## 5. Recommended Protocol V1.8 Review Checklist

When drafting Consolidated Experimental Protocol Version 1.8, verify each item:

- [ ] **1. Section 2.1:** Are SHA-256 hashes (`b6ffc9b4...` and `992d0b29...`) documented alongside file sizes?
- [ ] **2. Section 2.2:** Is the mandatory missing-value semantics clause included verbatim?
- [ ] **3. Section 3.1:** Does the donor site list exactly match Audit 1 (15 sites, summing to 1,263, with `Mouse` included and `Tiger` removed)?
- [ ] **4. Section 5.1 & 6.1:** Is the 605/672 completeness percentage stated as $90.03\%$?
- [ ] **5. Section 5.1:** Are the audited seasonal Model A donor pool counts ($1,146; 1,138; 1,160; 1,161$) documented with the Spring-only Swan participation note?
- [ ] **6. Section 5.2:** Is the defensive guard for $|\mathcal{D}_A(T_0)| = 0$ included?
- [ ] **7. Section 5.2:** Is the target calibration set denoted as $\mathcal{T}_{\text{calib}, b}^{(H)}$?
- [ ] **8. Section 6.6:** Is unweighted top-5 averaging ($w_j = 0.20$) explicitly reaffirmed?
- [ ] **9. Section 7.4:** Are the Wilcoxon symmetry assumption and SciPy asymptotic approximation caveat preserved?
- [ ] **10. Section 7.5:** Is the clustering limitation on both Wilcoxon and bootstrap CIs preserved?
- [ ] **11. Section 8:** Does the summary table include the missing 605/672 donor completeness row?
- [ ] **12. Section 9:** Does the unresolved roster CSV artifact remain listed until authorized script execution?
- [ ] **13. Section 10:** Does the Version 1.8 Change Log fully document each of the above corrections?
- [ ] **14. Section 11:** Does the sign-off checklist reflect the agreed Member 1 & Member 2 sign-off items?

---
*Register completed. Implementation remains strictly halted.*
