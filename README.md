# Cold-Start Energy Forecasting for New Buildings

An academic research project for B.Tech Computer Science and Engineering (CSE) / Artificial Intelligence & Machine Learning (AI-ML) — Continuous Assessment 1 (CA1).

---

## 1. Project Overview & Problem Statement

Accurate hourly electricity demand forecasting in commercial and institutional facilities is critical for power grid interconnection, demand-response scheduling, and municipal energy efficiency. In time-series forecasting literature, classical statistical methods (such as SARIMAX) and deep sequential architectures (such as LSTM or Temporal Fusion Transformers) typically require months or years of continuous historical meter readings to establish seasonality and diurnal patterns; their documented limitations under data scarcity serve as the general motivation for investigating cold-start methods rather than empirical findings evaluated within this project.

In practical deployment scenarios—such as newly constructed facilities, major building retrofits, or newly commissioned metering systems—available historical consumption observations may be severely limited (e.g., only 24 hours to 14 days) or absent. Rather than assuming all target facilities are physically new, this research evaluates target buildings under restricted historical observation windows to systematically simulate and evaluate cold-start data scarcity.

This project investigates **cross-site historical donor transfer strategies** to evaluate whether transferring load profiles from established donor buildings located on external campuses can reliably predict hourly consumption for target buildings under restricted observation windows over a full 168-hour (7-day) forecast horizon.

---

## 2. Dataset Context & Empirical Feasibility Audits

All experimental data derive from the **Building Data Genome Project 2 (BDG2)** (Miller et al., 2020), an open-access global benchmark containing hourly electrical smart meter recordings across 19 global campuses from January 1, 2016 through December 31, 2017 (17,544 continuous hourly timestamps per meter).

### Spatial Partition (Target vs. Donor Sites)
To enforce out-of-distribution evaluation, the 19 BDG2 campuses are partitioned into disjoint sets, establishing a cross-campus separation intended to reduce site-specific information leakage (such as micro-climatic variations and local institutional calendars):
- **Target Campus Pool (4 Campuses, 315 Electricity Buildings Total):**
  - `Bull` ($N = 123$): Commissioned in 2017; completely unmetered (NaN) throughout 2016.
  - `Panther` ($N = 105$): Fully operational throughout 2016–2017.
  - `Robin` ($N = 52$): Fully operational throughout 2016–2017.
  - `Bobcat` ($N = 35$): Operational in 2016; suffered sustained winter meter hardware outages in January 2017.
- **Donor Campus Pool (15 Campuses, Exactly 1,263 Electricity Buildings Total):**
  - Campuses: `Bear` (92), `Cockatoo` (117), `Crow` (5), `Eagle` (106), `Fox` (137), `Gator` (74), `Hog` (152), `Lamb` (146), `Moose` (13), `Mouse` (7), `Peacock` (45), `Rat` (305), `Shrew` (9), `Swan` (19), and `Wolf` (36).
  - *Candidate Subsets:* Exactly 1,244 candidate donor buildings possess valid `primaryspaceusage` metadata and form the candidate pool for Model B, after excluding 19 donors without valid `primaryspaceusage` metadata.
  - *Inventory Correction:* Early literature cited a phantom campus `Tiger` ($N=112$) and stated the donor total as 975. Our empirical audit verified that `Tiger` does not exist in BDG2, `Rat` has 305 buildings (not 24), `Cockatoo` has 117 (not 5), and `Mouse` (7) was omitted, resolving the true donor total to exactly 1,263.

### Completed Empirical Audits
Prior to modeling, the research team conducted five comprehensive data audits:
1. **Dataset Audit 1 (Site Census & Donor Split):** Reconciled all 19 sites and verified the 1,578 building meter count ($315 \text{ target} + 1,263 \text{ donor} = 1,578$).
2. **Dataset Audit 2 (Target Validity & Matrix Completeness):** Verified target metadata completeness (100% valid usage and positive floor area across all 315 target meters), confirmed 27.68 million matrix cells (25.21M strictly positive, zero negative, zero DST shifts), and established the 921 passing cohort count.
3. **Dataset Audit 3 (Zero-Value Provenance & Token Parsing):** Confirmed missing readings represent unavailable observations (empty fields `,,`), audited 1.038M matched cell pairs proving raw 0.0 values were converted to empty clean cells upstream, and established the Level C epistemic boundary prohibiting zero-imputation.
4. **Model A Seasonal Donor Eligibility Audit:** Calculated verified seasonal eligible donor counts meeting $\ge 605/672\text{h}$ and diurnal coverage: Summer (1,146), Autumn (1,138), Winter (1,160), and Spring (1,161).
5. **Source File Provenance Verification:** Verified the cryptographic SHA-256 hashes of the primary meter dataset (`b6ffc9b4...`, 174,977,911 bytes) and metadata (`992d0b29...`, 272,024 bytes) against upstream GitHub Git-LFS pointers.

---

## 3. Evaluated Methodologies

The experiment evaluates two competing cold-start forecasting paradigms:

### Model A: Global-Average Daily-Profile Baseline
Model A serves as an unvarying, domain-agnostic heuristic benchmark:
1. Selects all eligible donor buildings from the 15 donor campuses meeting $\ge 605/672$ valid readings ($\ge 90.03\%$), 24-hour diurnal coverage, and strictly positive profile mean ($\mu_d > 0$).
2. Normalizes each donor's 24-hour diurnal profile to unit mean: $\tilde{p}_d[h] = \bar{p}_d[h] / \mu_d$.
3. Averages the normalized profiles across all eligible donors to form an aggregate global curve: $\bar{P}_{\text{global}}[h] = \frac{1}{|\mathcal{D}_A|} \sum \tilde{p}_d[h]$.
4. Generates the 168-hour forecast by repeating $\bar{P}_{\text{global}}$ across 7 days, scaled strictly by the target building's observed calibration mean: $\hat{y}_{\text{Model A}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \bar{P}_{\text{global}}[k \pmod{24}]$.

### Model B: Domain-Informed Similarity-Based Donor Transfer
Model B investigates whether selecting specific "similar" buildings outperforms the global average:
1. Extracts a 168-hour weekly prediction template from candidate donor readings in $[T_0 - 672\text{h}, T_0)$, allowing linear gap interpolation only for internal gaps of 1–2 hours (strictly prohibiting interpolation across the Sunday 23:00 to Monday 00:00 boundary).
2. Folds the 336-hour calibration window into a 168-hour weekday-hour profile vector ($v = (y_1 + y_2)/2$), where both corresponding weekly observations must be valid for a folded bin to be valid; no single-week fallback is permitted.
3. Evaluates a three-component composite distance against each candidate donor surviving the 50% mutual overlap gate:
   $$D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$$
   where $d_{\text{usage}}$ is categorical space usage mismatch, $d_{\text{area}}$ is normalized logarithmic floor area difference, and $d_{\text{shape}}$ is Pearson correlation distance over valid mutual observations.
4. Selects the Top-5 donors using deterministic Option B tie-breaking $(D, \text{usage mismatch}, \text{building\_id})$. If fewer than 5 eligible donors survive, the forecast is declared invalid (no silent reduction of $K$).
5. Synthesizes the forecast as the unweighted arithmetic mean of the Top-5 normalized weekly templates, scaled by the target building's calibration mean.

---

## 4. Temporal Framing, Calibration Horizons & Target Cohorts

### Four Seasonal Forecast Origins ($T_0$)
To evaluate performance across varying annual weather and operational conditions, four mid-season Monday origins at 00:00:00 are defined:
- **Summer 2016:** `2016-07-18 00:00:00` (Forecast window: July 18–24, 2016)
- **Autumn 2016:** `2016-10-17 00:00:00` (Forecast window: October 17–23, 2016)
- **Winter 2017:** `2017-01-16 00:00:00` (Forecast window: January 16–22, 2017)
- **Spring 2017:** `2017-04-17 00:00:00` (Forecast window: April 17–23, 2017)

### Evaluated Calibration History Horizons ($H$)
Across each seasonal origin, four calibration lengths are evaluated:
- **24 Hours (1 Day):** Immediate prior Sunday $[T_0 - 24\text{h}, T_0)$.
- **72 Hours (3 Days):** Immediate prior Friday through Sunday $[T_0 - 72\text{h}, T_0)$.
- **168 Hours (7 Days):** Immediate prior full week Monday through Sunday $[T_0 - 168\text{h}, T_0)$.
- **336 Hours (14 Days):** Immediate prior two full weeks $[T_0 - 336\text{h}, T_0)$, folded.
*(Total: 4 Seasons $\times$ 4 Calibration Lengths = 16 Experimental Conditions).*

### Common Target Cohort Rules & Retention
To ensure paired statistical fairness, target buildings must satisfy two criteria simultaneously:
1. **Universal Calibration Completeness ($\ge 95\%$):** $\ge 23/24\text{h}$, $\ge 69/72\text{h}$, $\ge 160/168\text{h}$, and $\ge 320/336\text{h}$ valid readings across all four history lengths simultaneously (`cal_all_pass = True`). This guarantees that the target population does not change size across calibration lengths.
2. **Forecast Completeness ($\ge 80\%$):** $\ge 135 / 168$ valid ground-truth readings in the forecast evaluation window.

**Verified Seasonal Common Target Cohort Retention:**
- **Summer 2016:** **180 / 315** passing (Panther 103, Robin 52, Bobcat 25, Bull 0).
- **Autumn 2016:** **182 / 315** passing (Panther 104, Robin 52, Bobcat 26, Bull 0).
- **Winter 2017:** **274 / 315** passing (Bull 119, Panther 104, Robin 51, Bobcat 0).
- **Spring 2017:** **285 / 315** passing (Bull 117, Panther 103, Robin 49, Bobcat 16).
- **Total Longitudinal Passing Instances:** Exactly **921 building-seasons** (339 failing instances out of 1,260 total).

---

## 5. Experimental Governance & Protocol Status

In accordance with strict scientific pre-registration integrity:
- **Active Ratified Benchmark (Protocol Version 1.7):**  
  Consolidated Experimental Protocol Version 1.7 represents the currently frozen, authorized experimental benchmark (`project_handover/01_protocol/consolidated_experimental_protocol_v1.7.md`, SHA-256: `1e3c23ed...`).
- **Proposed Addendum (Protocol Version 1.8 Draft):**  
  Protocol Version 1.8 Draft (`project_handover/01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md`, SHA-256: `dcfb341a...`) incorporates refined data schemas (18-column roster, 9-column predictions, 12-column metrics, 18-column statistical tests), explicit missing-reading semantics, a 4-tier status precedence hierarchy, and decoupled validation assertions. It remains a **PROPOSED DRAFT** pending joint written partner ratification.

---

## 6. Current Implementation & Experiment Status

> [!IMPORTANT]
> **PRE-REGISTRATION GOVERNANCE & IMPLEMENTATION STATUS NOTICE:**
> 
> - **Completed Milestones:**
>   - Formal experimental protocol specification (V1.7 active; V1.8 proposed).
>   - Comprehensive empirical dataset feasibility audits (Audits 1, 2, 3, seasonal eligibility, and provenance).
>   - Mathematical derivation of cohort eligibility, distance functions, tie-breaking, and statistical testing rules.
>   - Formal oral defense preparation guide (50 technical questions and answers) and submission readiness checklist.
> - **Implementation, Verification & Execution Status:**
>   - **This Checkout:** Source code (`src/`), evaluation pipelines (`evaluation/`), and automated test harnesses (`tests/`) are currently absent from this repository checkout.
>   - **Member 2 Implementation & Baseline Tests:** Member 2 has separately reported an initial codebase implementation and 23 baseline unit tests in an external workspace, but these files have not yet been reconciled into this checkout or independently verified here.
>   - **Full Forecasting Experiment:** The full forecasting experiment and final empirical benchmark results (production forecasts, MAE/RMSE/nMAE metrics, Wilcoxon signed-rank tests, and bootstrap confidence intervals) have not been executed.
>   - In accordance with pre-registration integrity rules, locking protocols, schemas, and assertions prior to full execution prevents post-hoc parameter tuning, data dredging, and p-hacking.

---

## 7. Repository Structure & Academic Handover Package

The repository is structured to provide complete documentation traceability:

```text
cold-start-energy-forecasting/
├── .gitignore                                      # Excludes backups, caches, and large data files
├── README.md                                       # Master project overview & governance notice
│
└── project_handover/                               # Master Academic Handover Package (20 Artifacts)
    ├── 01_protocol/
    │   ├── consolidated_experimental_protocol_v1.7.md      # Ratified Benchmark Protocol V1.7
    │   └── consolidated_experimental_protocol_v1.8_DRAFT.md# Proposed Protocol V1.8 Draft
    ├── 02_dataset_audits/
    │   ├── dataset_audit_1.md                              # Site Census & Donor Pool Reconciliation
    │   ├── dataset_audit_2.md                              # Target Validity, Readings & Seasonal Cohorts
    │   └── dataset_audit_3.md                              # Zero-Value Provenance & Token Parsing
    ├── 03_additional_audits/
    │   ├── model_a_seasonal_eligibility_audit.md           # Model A Seasonal Donor Pool Verification
    │   └── source_file_provenance_verification.md          # SHA-256 & Git-LFS Provenance Verification
    ├── 04_correction_register/
    │   └── protocol_v1.8_correction_register.md            # Itemized V1.7-to-V1.8 Amendment Register
    ├── 05_project_status/
    │   ├── README_HANDOVER.md                              # Master Handover & Onboarding Guide
    │   ├── member_2_v1.8_decision_record.md                # Formal Member 2 Decision Record (DEC-01 to DEC-05)
    │   ├── pending_member_2_signoff.md                     # Historical Pre-Review Sign-off Checklist
    │   ├── project_status_and_decisions.md                 # Technical Architecture & Milestone Log
    │   ├── v1.8_clarification_audit.md                     # Clarification Addendum for Schemas
    │   ├── v1.8_final_reconciliation_audit.md              # Technical Reconciliation Audit
    │   ├── v1.8_interface_consistency_audit.md             # Consistency Correction Audit
    │   └── v1.8_interface_specification_addendum.md        # Interface Specification Addendum
    └── 06_viva_preparation/
        ├── final_submission_readiness.md                   # Submission Readiness Checklist & Repository Audit
        ├── github_submission_audit.md                      # GitHub Repository Submission Census
        ├── project_viva_guide.md                           # 50-Question Technical Viva & Defense Guide
        └── viva_guide_accuracy_audit.md                    # Technical Accuracy Verification of Viva Guide
```

---

## 8. Team Contributions & Academic Context

- **Academic Context:** B.Tech Computer Science & Engineering (AI / ML) CA1 Project.
- **Project Team:**
  - **Member 1 (Technical Lead / Auditor):** Protocol formulation, mathematical specifications, empirical technical audits, data integrity validation.
  - **Member 2 (Co-Researcher / Reviewer):** Independent protocol audit, peer review, experimental verification, formal sign-off.
- **Submission Scope & Governance Boundaries:**
  - This submission comprises the complete pre-registration protocol, empirical feasibility audits, data schemas, and oral defense preparation guide.
  - **Workspace Reconciliation vs. Implementation Authorization:** Existing Member 2 code and this local checkout may be reconciled, integrated, and reviewed independently for code quality and test verification.
  - However, further implementation changes dependent on Protocol V1.8 specifications and the execution of the full production forecasting benchmark remain strictly on hold until formal joint partner ratification.
