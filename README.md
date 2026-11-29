# Cold-Start Energy Forecasting for New Buildings

An academic research project for B.Tech Computer Science and Engineering (CSE) / Artificial Intelligence & Machine Learning (AI-ML) — Continuous Assessment 1 (CA1).

---

## 1. Project Overview & Research Objectives

Accurate hourly electricity demand forecasting in commercial and institutional facilities is critical for power grid interconnection, demand-response scheduling, and municipal energy efficiency. In time-series forecasting literature, classical statistical methods (such as SARIMAX) and deep sequential architectures (such as LSTM or Temporal Fusion Transformers) typically require months or years of continuous historical meter readings to establish seasonality and diurnal patterns; their documented limitations under data scarcity serve as the general motivation for investigating cold-start methods rather than empirical findings evaluated within this project.

In practical deployment scenarios—such as newly constructed facilities, major building retrofits, or newly commissioned metering systems—available historical consumption observations may be severely limited (e.g., only 24 hours to 14 days) or absent. Rather than assuming all target facilities are physically new, this research evaluates target buildings under restricted historical observation windows to systematically simulate and evaluate cold-start data scarcity.

This project investigates **cross-site historical donor transfer strategies** to evaluate whether transferring load profiles from established donor buildings located on external campuses can reliably predict hourly consumption for target buildings under restricted observation windows over a full **168-hour (7-day)** forecast horizon.

### Core Research Question
*Can historical energy load profiles transferred from an external, cross-site donor pool of established buildings—selected via static metadata and short-duration shape similarity—statistically outperform an unvarying global-average daily-profile baseline across sparse calibration lengths (24h, 72h, 168h, 336h) under strict multiplicity-corrected non-parametric hypothesis testing?*

---

## 2. Dataset Context & Empirical Feasibility Audits

All experimental data derive from the **Building Data Genome Project 2 (BDG2)** (Miller et al., 2020), an open-access global benchmark containing hourly electrical smart meter recordings across 19 global campuses from January 1, 2016 through December 31, 2017 (17,544 continuous hourly timestamps per meter, using native local timestamps without UTC or DST conversions).

### Spatial Partition (Target vs. Donor Sites)
To enforce an out-of-distribution transfer boundary and avoid site-specific leakage (such as micro-climates and local institutional schedules), the 19 BDG2 campuses are strictly partitioned into disjoint sets:
- **Target Campus Pool (4 Campuses, 315 Electricity Buildings Total):**
  - `Bull` ($N = 123$): Commissioned in 2017; completely unmetered (NaN) throughout 2016.
  - `Panther` ($N = 105$): Fully operational throughout 2016–2017.
  - `Robin` ($N = 52$): Fully operational throughout 2016–2017.
  - `Bobcat` ($N = 35$): Operational in 2016; suffered sustained winter meter hardware outages in January 2017.
- **Donor Campus Pool (15 Campuses, Exactly 1,263 Electricity Buildings Total):**
  - Campuses: `Bear` (92), `Cockatoo` (117), `Crow` (5), `Eagle` (106), `Fox` (137), `Gator` (74), `Hog` (152), `Lamb` (146), `Moose` (13), `Mouse` (7), `Peacock` (45), `Rat` (305), `Shrew` (9), `Swan` (19), and `Wolf` (36).
  - *Candidate Subsets:* Exactly 1,244 candidate donor buildings possess valid `primaryspaceusage` metadata and gross floor area ($\text{sqm} > 0$) to form the candidate pool for Model B (excluding the 19 Swan buildings with missing usage strings).
  - *Reconciled Donor Census:* Prior literature drafts contained typographical discrepancies citing a phantom campus `Tiger` ($N=112$) and omitting `Mouse` ($N=7$). Our empirical census audit verified that `Tiger` does not exist in BDG2, `Rat` contains 305 buildings (not 24), `Cockatoo` contains 117 (not 5), and `Mouse` (7) was omitted, establishing the true donor total as exactly 1,263 buildings ($315 \text{ target} + 1,263 \text{ donor} = 1,578 \text{ electricity buildings}$).

### Completed Empirical Audits
Prior to modeling, five comprehensive data audits were executed and archived in `project_handover/`:
1. **Dataset Audit 1 (Site Census & Donor Split):** Reconciled all 19 sites and verified the 1,578 building meter count.
2. **Dataset Audit 2 (Target Validity & Matrix Completeness):** Verified target metadata completeness (100% valid usage and positive floor area across all 315 target meters), confirmed 27.68 million matrix cells (25.21M strictly positive, zero negative, zero DST shifts), and established the 921 passing cohort instances.
3. **Dataset Audit 3 (Zero-Value Provenance & Token Parsing):** Confirmed missing readings represent unavailable observations (empty fields `,,`), audited 1.038M matched cell pairs proving raw 0.0 values were converted to empty clean cells upstream, and established the Level C epistemic boundary prohibiting zero-imputation.
4. **Model A Seasonal Donor Eligibility Audit:** Calculated verified seasonal eligible donor counts meeting $\ge 605/672\text{h}$ completeness and diurnal coverage: Summer (1,146), Autumn (1,138), Winter (1,160), and Spring (1,161).
5. **Source File Provenance Verification:** Cryptographically verified SHA-256 hashes of the primary meter dataset (`b6ffc9b4...`, 174,977,911 bytes) and metadata (`992d0b29...`, 272,024 bytes) against upstream Git-LFS pointers.

---

## 3. Evaluated Methodologies: Model A and Model B
The experiment evaluates two competing cold-start forecasting paradigms:

### Model A: Global-Average Daily-Profile Baseline
Model A serves as an unvarying, domain-agnostic heuristic benchmark:
1. **Eligibility Filter:** Selects all eligible donor buildings from the 15 donor campuses meeting $\ge 605/672$ valid readings ($\ge 90.03\%$) in the 4-week donor window $[T_0 - 672\text{h}, T_0)$, 24-hour diurnal coverage ($|K_{d, h}| \ge 1$ for all 24 hours of the day), and strictly positive profile mean ($\mu_d > 0$).
2. **Individual Normalization:** Normalizes each donor's 24-hour diurnal profile to unit mean: $\tilde{p}_d[h] = \bar{p}_d[h] / \mu_d$.
3. **Global Shape Synthesis:** Averages normalized profiles across all eligible donors into an aggregate global curve: $\bar{P}_{\text{global}}[h] = \frac{1}{|\mathcal{D}_A|} \sum_{d \in \mathcal{D}_A} \tilde{p}_d[h]$.
4. **Forecast Generation:** Generates the 168-hour forecast by repeating $\bar{P}_{\text{global}}$ across 7 days, scaled strictly by the target building's observed calibration mean over $[T_0 - H, T_0)$:
   $$\hat{y}_{\text{Model A}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \bar{P}_{\text{global}}[k \pmod{24}], \quad k \in \{0, \dots, 167\}$$

### Model B: Domain-Informed Similarity-Based Donor Transfer ($k\text{NN}, k=5$)
Model B investigates whether selecting specific "similar" buildings outperforms the global average:
1. **Weekly Prediction Template:** Extracts a 168-hour weekly prediction template from donor readings in $[T_0 - 672\text{h}, T_0)$, permitting linear interpolation only for internal gaps of 1–2 hours along a linear Monday–Sunday sequence (interpolation across the Sunday 23:00 to Monday 00:00 boundary is strictly prohibited). The completed template is unit-mean normalized.
2. **Calibration History Vector Extraction:**
   - For $H \in \{24\text{h}, 72\text{h}, 168\text{h}\}$, uses the raw sequence.
   - For $H = 336\text{h}$ (14 days), applies strict two-week folding into a 168-hour weekday-hour profile vector ($v[k] = (y[t_1] + y[t_2])/2$), requiring both corresponding weekly timestamps to be valid (no single-week fallback).
3. **Composite Distance Computation:** Evaluates candidate donors surviving the 50% mutual observation overlap gate ($\|\Omega\| \ge 0.50 \cdot L$):
   $$D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$$
   where $d_{\text{usage}} = \mathbb{I}(\text{usage}_{\text{target}} \neq \text{usage}_d)$, $d_{\text{area}} = \min\left(1.0, \frac{|\ln(\text{sqm}_{\text{target}}) - \ln(\text{sqm}_d)|}{\ln(10)}\right)$, and $d_{\text{shape}} = (1 - r) / 2$ (Pearson correlation over mutual mask $\Omega$; penalizing zero variance with $1.0$).
4. **Deterministic Top-5 Selection (Option B):** Candidate donors are ranked in ascending order using the deterministic 3-tuple sort key without decimal rounding:
   $$\text{Sort Key} = \Big( D(b, d), \; \mathbb{I}(\text{usage}_d \neq \text{usage}_{\text{target}}), \; \text{building\_id}_d \Big)$$
   - *Fewer-Than-Five Rule:* If fewer than 5 eligible donors survive all gates, the forecast is declared invalid (silent reduction of $k$ below 5 is strictly forbidden).
5. **Forecast Synthesis:** Forecast is synthesized as the unweighted arithmetic mean of the top-5 normalized weekly templates, scaled by the target building's observed calibration mean:
   $$\hat{y}_{\text{Model B}, b}[T_0 + k] = \mu_{\text{target}, b}^{(H)} \times \left( \frac{1}{5} \sum_{j=1}^5 \hat{\mathbf{y}}_{d_j}^{\text{norm}}[k] \right), \quad k \in \{0, \dots, 167\}$$

---

## 4. Experimental Framework & Common Target Cohort

### Four Seasonal Forecast Origins ($T_0$)
To evaluate performance across annual seasonal variations, four mid-season Monday origins at 00:00:00 are evaluated:
- **Summer 2016:** `2016-07-18 00:00:00` (Forecast window: July 18–24, 2016)
- **Autumn 2016:** `2016-10-17 00:00:00` (Forecast window: October 17–23, 2016)
- **Winter 2017:** `2017-01-16 00:00:00` (Forecast window: January 16–22, 2017)
- **Spring 2017:** `2017-04-17 00:00:00` (Forecast window: April 17–23, 2017)

### Evaluated Calibration History Horizons ($H$)
Across each seasonal origin, four sparse calibration windows are evaluated:
- **1 Day (24 Hours):** Immediate prior Sunday $[T_0 - 24\text{h}, T_0)$.
- **3 Days (72 Hours):** Immediate prior Friday through Sunday $[T_0 - 72\text{h}, T_0)$.
- **7 Days (168 Hours):** Immediate prior full week Monday through Sunday $[T_0 - 168\text{h}, T_0)$.
- **14 Days (336 Hours):** Immediate prior two full weeks $[T_0 - 336\text{h}, T_0)$, folded.  
*(Total: 4 Seasons $\times$ 4 Calibration Lengths = 16 Experimental Conditions).*

### Common Target Cohort Rules & Verified Retention
To avoid sample composition shifts and ensure statistical validity across history comparisons, target buildings must satisfy two criteria simultaneously:
1. **Universal Calibration Completeness ($\ge 95\%$ across all four history lengths):**
   - 24h: $\ge \lceil 24 \times 0.95 \rceil = 23 / 24$ valid readings ($95.83\%$)
   - 72h: $\ge \lceil 72 \times 0.95 \rceil = 69 / 72$ valid readings ($95.83\%$)
   - 168h: $\ge \lceil 168 \times 0.95 \rceil = 160 / 168$ valid readings ($95.24\%$)
   - 336h: $\ge \lceil 336 \times 0.95 \rceil = 320 / 336$ valid readings ($95.24\%$)
2. **Forecast Ground-Truth Completeness ($\ge 80\%$):**
   - $\ge \lceil 168 \times 0.80 \rceil = 135 / 168$ valid readings in $[T_0, T_0 + 168\text{h})$ ($80.36\%$).

**Verified Seasonal Common Target Cohort Retention (Denominator: 315 Buildings):**
- **Summer 2016:** **180 / 315** retained (Panther 103, Robin 52, Bobcat 25, Bull 0).
- **Autumn 2016:** **182 / 315** retained (Panther 104, Robin 52, Bobcat 26, Bull 0).
- **Winter 2017:** **274 / 315** retained (Bull 119, Panther 104, Robin 51, Bobcat 0).
- **Spring 2017:** **285 / 315** retained (Bull 117, Panther 103, Robin 49, Bobcat 16).
- **Total Longitudinal Instances:** Exactly **921 building-seasons** (339 failing instances out of 1,260 total evaluations).

### Evaluation Metrics & Statistical Testing Plan
- **Paired Cohort Principle:** All comparative error metrics (MAE, RMSE, nMAE) are computed strictly over the intersection of mutually valid predictions: $S_{\text{paired}} = S_{\text{valid, Model A}} \cap S_{\text{valid, Model B}}$.
- **Normalized MAE (nMAE):** $\text{nMAE}_b = \text{MAE}_b / \bar{y}_b$. If actual mean $\bar{y}_b \le 0$, nMAE is mathematically undefined and tracked in $N_{\text{undef, nMAE}}$, while MAE and RMSE remain valid.
- **Non-Parametric Hypothesis Testing:** Paired Wilcoxon signed-rank test on building-level error differences $\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$.
- **Bootstrap Confidence Intervals:** 95% non-parametric bootstrap resampling of entire buildings ($B = 1,000$ iterations) using NumPy's `Generator` with the `PCG64(42)` bit generator (seed 42) and linear percentile interpolation (`method='linear'`, Type 7).
- **Multiple Testing Multiplicity Corrections ($M = 16$ Family):** Bonferroni adjustment and Benjamini-Hochberg (BH) false discovery rate step-up correction across the 16 planned seasonal-history conditions.
- **Clustering Limitations:** All 315 target facilities originate from 4 physical campuses; test statistics are descriptive of within-sample differences and do not support independent cross-site generalization.

---

## 5. Protocol Governance & Implementation Status

> [!IMPORTANT]
> **PRE-REGISTRATION INTEGRITY & OPERATIONAL STATUS NOTICE:**
>
> 1. **Authorized Benchmark (Protocol Version 1.7):**  
>    Consolidated Experimental Protocol Version 1.7 (`documentation/consolidated_experimental_protocol_v1.7.md`, SHA-256: `62b5e03fc10cfcdf771709abfb7dd91505ef51c26a6eead2055c64aa391fc929`) represents the sole frozen, jointly ratified experimental benchmark.
> 2. **Proposed Addendum (Protocol Version 1.8 Draft):**  
>    Protocol Version 1.8 Draft (`project_handover/01_protocol/consolidated_experimental_protocol_v1.8_DRAFT.md`, SHA-256: `58069087d4d1e351589574f49725410c0301bcd137c572b5c5f5fe07c37f9641`) introduces proposed schema formalizations (18-column roster, 9-column predictions, 12-column building metrics, 18-column statistical tests) and retained-`NaN` output invariants. It remains an **UNRATIFIED DRAFT** pending formal joint sign-off by Member 2 (`DEC-REC-20261124-01`).
> 3. **Codebase Implementation & Verification Status:**  
>    Source code (`src/`), evaluation pipelines (`evaluation/`), and unit test suites (`tests/`) are present and verified in this integration worktree:
>    - Implemented universal seasonal Common Target Cohort pre-filtering in `src/pipeline.py` and `evaluation/verify_roster.py`.
>    - Reconciled `DONOR_SITES` in `src/data/loader.py` to restore campus `Mouse` ($N=7$) and remove phantom site `Tiger`.
>    - Corrected duplicate-accumulation defect in `evaluation/evaluator.py` so exact-zero paired differences are preserved and dropped under `zero_method='wilcox'`.
>    - All **46 unit and contract tests** across `tests/test_loader.py`, `tests/test_models.py`, `tests/test_evaluator.py`, and `tests/test_v18_contract.py` pass without error.
> 4. **Experimental Execution & Reconciled Findings:**  
>    The full 16-condition experiment has been executed and independently reconciled (256/256 statistical metric comparisons verified to `< 1e-10`):
>    - **921** eligible building-season pairs (`9` electricity target buildings ineligible across all 4 seasons; `7,368` supplementary `VALID` building-level metric rows).
>    - **16 / 16** conditions show lower median MAE for Model B, **16 / 16** bootstrap 95% CIs exclude zero, **16 / 16** achieve Benjamini-Hochberg FDR significance ($p_{\text{bh}} < 0.05$), and **12 / 16** achieve Bonferroni significance ($p_{\text{bonf}} < 0.05$).

---

## 6. Repository Architecture

The canonical documentation resides strictly in `project_handover/`. The directory structure is organized as follows:

```text
cold-start-energy-forecasting/
├── dashboard/
│   └── app.py                                      # Streamlit evaluation viewer
├── data/                                           # Local raw dataset folder (git-ignored)
│   ├── electricity_cleaned.csv                     # BDG2 electricity meter time-series (1,578 meters)
│   └── metadata.csv                                # BDG2 building metadata (1,636 buildings)
├── documentation/                                  # Incoming reference materials (legacy drafts)
├── evaluation/
│   ├── evaluator.py                                # Performance metrics & statistical testing module
│   └── verify_roster.py                            # Target building cohort eligibility verifier
├── project_handover/                               # Canonical Academic Handover Package (20 Artifacts)
│   ├── 01_protocol/
│   │   ├── consolidated_experimental_protocol_v1.7.md      # Ratified Authorized Benchmark Protocol V1.7
│   │   └── consolidated_experimental_protocol_v1.8_DRAFT.md# Proposed Protocol V1.8 Draft
│   ├── 02_dataset_audits/
│   │   ├── dataset_audit_1.md                              # Site Census & Donor Pool Reconciliation
│   │   ├── dataset_audit_2.md                              # Target Validity, Readings & Seasonal Cohorts
│   │   └── dataset_audit_3.md                              # Zero-Value Provenance & Token Parsing
│   ├── 03_additional_audits/
│   │   ├── model_a_seasonal_eligibility_audit.md           # Model A Seasonal Donor Pool Verification
│   │   └── source_file_provenance_verification.md          # SHA-256 & Git-LFS Provenance Verification
│   ├── 04_correction_register/
│   │   └── protocol_v1.8_correction_register.md            # Itemized V1.7-to-V1.8 Amendment Register
│   ├── 05_project_status/
│   │   ├── README_HANDOVER.md                              # Master Handover & Onboarding Guide
│   │   ├── member_2_v1.8_decision_record.md                # Formal Decision Record (DEC-01 to DEC-05)
│   │   ├── pending_member_2_signoff.md                     # Pre-Review Sign-off Checklist
│   │   ├── project_status_and_decisions.md                 # Technical Architecture & Milestone Log
│   │   ├── v1.8_clarification_audit.md                     # Schema Clarification Addendum
│   │   ├── v1.8_final_reconciliation_audit.md              # Technical Reconciliation Audit
│   │   ├── v1.8_interface_consistency_audit.md             # Consistency Correction Audit
│   └── 06_viva_preparation/
│       ├── final_submission_readiness.md                   # Submission Readiness Checklist & Audit
│       ├── github_submission_audit.md                      # GitHub Repository Submission Census
│       ├── project_viva_guide.md                           # 50-Question Technical Defense Guide
│       └── viva_guide_accuracy_audit.md                    # Technical Accuracy Verification Guide
├── src/
│   ├── data/
│   │   └── loader.py                               # Data loading, site partitioning, & cohort filtering
│   ├── models/
│   │   ├── model_a.py                              # Model A global diurnal profile baseline
│   │   └── model_b.py                              # Model B similarity-based kNN transfer
│   └── pipeline.py                                 # End-to-end forecasting runner
├── tests/
│   ├── test_evaluator.py                           # Evaluator & statistical tests suite (13 tests)
│   ├── test_loader.py                              # Data loader & cohort filtering test suite (12 tests)
│   └── test_models.py                              # Forecasting models test suite (10 tests)
├── .gitignore
├── README.md                                       # Master project documentation
└── requirements.txt                                # Project dependencies (numpy, scipy, pandas, streamlit, etc.)
```

*(Note: Runtime evaluation artifacts—such as `evaluation/predictions.csv`, `evaluation/metrics.csv`, and `evaluation/building_roster_eligibility.csv`—are potential output files generated when running the pipeline; they are not pre-committed).*

---

## 7. Setup & Operational Guide

### Prerequisites
- Python 3.10+ (tested on Python 3.14.4 with `.venv`)
- Git & Git LFS (`git-lfs`, required for `data/electricity_cleaned.csv`)
- Virtual environment (`venv` or `conda`)

```bash
# Clone the repository and pull the Git LFS dataset (data/electricity_cleaned.csv)
git lfs install
git clone https://github.com/kashish-debug/cold-start-energy-forecasting.git
cd cold-start-energy-forecasting
git checkout integrate-remote-implementation
git lfs pull

# Create and activate virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Unit Test Suite
To execute the complete 51-test unit and contract suite across models, evaluator, data loader, and V1.8 contracts:
```bash
python -m unittest discover -s tests -v
```

### Operational Pipeline Commands (Dry-Run / Production Execution)
When dataset files are placed in `data/` (`electricity_cleaned.csv` and `metadata.csv`):

- **Target Building Cohort Eligibility Roster Generation:**
  ```bash
  python -m evaluation.verify_roster --electricity data/electricity_cleaned.csv --metadata data/metadata.csv --output artifacts/eligibility/building_eligibility_roster.csv
  ```

- **Forecasting Pipeline Execution:**
  ```bash
  python -m src.pipeline --electricity data/electricity_cleaned.csv --metadata data/metadata.csv --predictions outputs/predictions/predictions.csv --building-metrics outputs/metrics/metrics.csv --statistical-tests outputs/metrics/statistical_tests.csv --roster artifacts/eligibility/building_eligibility_roster.csv --legacy-metrics evaluation/metrics.csv
  ```

- **Independent Evaluation Engine Execution:**
  ```bash
  python -m evaluation.evaluator --predictions outputs/predictions/predictions.csv --building-metrics outputs/metrics/metrics.csv --statistical-tests outputs/metrics/statistical_tests.csv --output evaluation/metrics.csv
  ```

- **Interactive Evaluation Dashboard:**
  ```bash
  streamlit run dashboard/app.py
  ```

---

## 8. Academic Context & Team Contributions

- **Academic Program:** B.Tech Computer Science and Engineering (CSE) / Artificial Intelligence & Machine Learning (AI-ML) — Continuous Assessment 1 (CA1).
- **Project Collaboration:**
  - **Member 1:** Protocol specification, empirical data feasibility audits, mathematical formulation, verification test development.
  - **Member 2:** Initial pipeline implementation, evaluation and statistical testing modules, interactive visualization dashboard.
- **Governance Boundaries:**
  - Code implementation and unit-test verification have been aligned with Protocol V1.7 requirements in this integration worktree; the Git integration merge remains in progress.
  - Full execution of the production forecasting experiment and generation of final benchmark metrics remain strictly on hold until formal joint ratification of protocol specifications.
