# Cold-Start Energy Forecasting for New Buildings

An academic research project for B.Tech Computer Science and Engineering (CSE) / Artificial Intelligence & Machine Learning (AI-ML) — Continuous Assessment 1 (CA1).

---

## 1. Project Overview & Research Objectives

When newly constructed or retrofitted commercial buildings are commissioned, historical meter readings are absent or limited to a few days or weeks. Under these **cold-start conditions**, standard longitudinal time-series models fail to generalize.

This project implements and evaluates external cross-site transfer strategies to forecast hourly electricity consumption over a **168-hour (7 calendar days)** horizon across four sparse calibration windows:
- **1 Day (24 hours):** Prior Sunday
- **3 Days (72 hours):** Prior Friday through Sunday
- **7 Days (168 hours):** Prior Monday through Sunday
- **14 Days (336 hours):** Prior two full weeks (folded into 168-dimensional weekday-hour vectors)

### Core Research Question
Can historical energy load profiles transferred from an external, cross-site donor pool of established buildings statistically outperform an unvarying global-average daily-profile baseline across sparse calibration lengths under strict multiplicity-corrected non-parametric hypothesis testing?

---

## 2. Experimental Protocol (Version 1.7)

The experimental methodology is governed by the **Consolidated Experimental Protocol Version 1.7** ([documentation/consolidated_experimental_protocol_v1.7.md](documentation/consolidated_experimental_protocol_v1.7.md)), formally signed off and ratified by Member 1 and Member 2 ([documentation/member2_protocol_signoff.md](documentation/member2_protocol_signoff.md)).

### Core Experimental Parameters
- **Dataset:** Building Data Genome 2 (BDG2) electricity meters (`meter == 0`). Native timestamps (no manual UTC or DST shifts).
- **Site Partitioning:**
  - **4 Target Campuses (315 buildings):** Bull (123), Panther (105), Robin (52), Bobcat (35).
  - **15 Donor Campuses (1,263 buildings):** Bear, Cockatoo, Crow, Eagle, Fox, Gator, Hog, Lamb, Moose, Peacock, Rat, Shrew, Swan, Tiger, Wolf.
- **Seasonal Forecast Origins ($T_0$):**
  - **Summer 2016:** `2016-07-18 00:00:00`
  - **Autumn 2016:** `2016-10-17 00:00:00`
  - **Winter 2017:** `2017-01-16 00:00:00`
  - **Spring 2017:** `2017-04-17 00:00:00`
- **Target Completeness Gates:**
  - Forecast horizon ground truth completeness $\ge 80\%$ ($\ge 135 / 168$ valid readings).
  - Universal calibration completeness $\ge 95\%$ across all four history lengths simultaneously ($23/24$, $69/72$, $160/168$, $320/336$).
- **Verified Common Target Cohorts:**
  - Summer 2016: 180 / 315 buildings (57.14%)
  - Autumn 2016: 182 / 315 buildings (57.78%)
  - Winter 2017: 274 / 315 buildings (86.98%)
  - Spring 2017: 285 / 315 buildings (90.48%)

---

## 3. Models

### Model A: Global-Average Daily-Profile Baseline
- Decoupled candidate donor pool: All 1,263 electricity buildings from the 15 donor sites.
- Completeness gate: $\ge 605/672$ readings (90.02%) in the 4-week donor window $[T_0 - 672\text{h}, T_0)$ and complete diurnal coverage ($|K_{d, h}| \ge 1$ for all 24 hours).
- Individual donor profile normalized to unit mean $\to$ averaged across eligible donors into global diurnal shape $\bar{P}_{\text{global}}[h]$.
- Scaled by target building calibration mean $\mu_{\text{target}, b}(H)$ over the forecast horizon.

### Model B: Similarity-Based Historical Donor Transfer ($k\text{NN}, k=5$)
- Decoupled candidate donor pool: 1,244 donor buildings with valid, non-empty `primaryspaceusage` strings and gross floor area $\text{sqm} > 0$.
- Prediction template: 168 weekday-hour bins ($k = 24d + h$). Internal linear gap interpolation $\le 2$ bins along a strictly linear Monday–Sunday week (no circular wrapping across Sunday–Monday). Unit-mean normalized.
- 14-day calibration folding: Pairwise average $(y[t_1] + y[t_2]) / 2$ if and only if both weeks are valid; else NaN (no single-week fallback).
- Pairwise overlap gate: $\|\Omega\| \ge 0.50 \cdot L$.
- Composite distance:
  $$D(b, d) = 0.50 \cdot d_{\text{usage}} + 0.25 \cdot d_{\text{area}} + 0.25 \cdot d_{\text{shape}}$$
- Deterministic Top-5 Selection (Option B): Sort key `(Distance, Usage Mismatch, building_id)` with strict IEEE 754 64-bit float total order without decimal rounding.
- Fewer-Than-Five Rule: If $< 5$ eligible donors survive, reject forecast (silent reduction of $k$ forbidden).
- Forecast synthesis: Top-5 ensemble template average scaled by target building calibration mean.

---

## 4. Evaluation Strategy & Statistical Testing

- **Paired Cohort Principle:** All comparative summary metrics (mean MAE, median MAE, mean RMSE, median RMSE, macro-nMAE) are evaluated strictly over the identical paired cohort $S_{\text{paired}} = S_{\text{valid, Model A}} \cap S_{\text{valid, Model B}}$.
- **nMAE Formulation:** $\text{nMAE}_b = \text{MAE}_b / \bar{y}_b$. If $\bar{y}_b \le 0$, undefined (excluded from macro denominator, tracked in $N_{\text{undef, nMAE}}$, while MAE/RMSE remain valid).
- **Paired Wilcoxon Signed-Rank Test:** Asymptotic normal approximation with continuity correction on building differences $\Delta_b = \text{MAE}_{\text{Model B}, b} - \text{MAE}_{\text{Model A}, b}$.
- **Bootstrap Confidence Intervals:** 95% non-parametric bootstrap resampling entire buildings ($B = 1,000$, `PCG64(42)`), linear percentile method.
- **Multiplicity Adjustments ($M=16$ Family):** Bonferroni ($\times 16$) and Benjamini-Hochberg (BH) FDR step-up monotone correction across all 16 planned conditions.
- **Clustering Limitation (Section 7.5):** All 315 target buildings belong to 4 campuses; within-site correlation induces dependence. Test results are descriptive within-sample summaries, not cross-site generalization claims.

---

## 5. Repository Structure

```text
cold-start-energy-forecasting/
├── dashboard/
│   └── app.py                            # Interactive Streamlit evaluation dashboard
├── data/                                 # Local dataset directory (ignored by git)
│   ├── electricity_cleaned.csv           # BDG2 electricity meter dataset
│   └── metadata.csv                      # BDG2 building metadata
├── documentation/
│   ├── consolidated_experimental_protocol_v1.7.md  # Authoritative experimental protocol
│   ├── member2_protocol_signoff.md       # Formal written sign-off by Member 2
│   ├── evaluation_specification.md       # Member 2 evaluation specification
│   └── integration_contract.md           # Member 1 & 2 integration contract
├── evaluation/
│   ├── evaluator.py                      # Core evaluation engine (metrics & statistical tests)
│   ├── verify_roster.py                  # 315-row building eligibility roster generator
│   ├── predictions.csv                   # Hourly prediction records (generated)
│   ├── metrics.csv                       # 23-column summary metrics table (generated)
│   └── building_roster_eligibility.csv   # 315-row eligibility artifact (generated)
├── src/
│   ├── data/
│   │   └── loader.py                     # Data loading, partitioning, and window extraction
│   ├── models/
│   │   ├── model_a.py                    # Model A baseline implementation
│   │   └── model_b.py                    # Model B kNN transfer implementation
│   └── pipeline.py                       # Full forecasting & evaluation pipeline runner
├── tests/
│   ├── test_evaluator.py                 # Evaluation engine test suite
│   └── test_models.py                    # Forecasting models test suite
├── .gitignore
├── README.md
└── requirements.txt                      # Pinned dependencies (numpy==1.26.4, scipy==1.11.4)
```

---

## 6. Setup & Execution

### Prerequisites
- Python 3.10+
- Virtual environment (`venv` or `conda`)

```bash
# Clone the repository
git clone https://github.com/kashish-debug/cold-start-energy-forecasting.git
cd cold-start-energy-forecasting

# Create and activate virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# Install pinned dependencies
pip install -r requirements.txt
```

### Running the Test Suite
```bash
pytest tests/ -v
```

### Generating the 315-Row Building Eligibility Roster
```bash
python -m evaluation.verify_roster --electricity data/electricity_cleaned.csv --metadata data/metadata.csv
```

### Running the End-to-End Forecasting Pipeline
```bash
python -m src.pipeline --electricity data/electricity_cleaned.csv --metadata data/metadata.csv
```

### Running the Evaluation Engine Independently
```bash
python -m evaluation.evaluator --predictions evaluation/predictions.csv --output evaluation/metrics.csv
```

### Launching the Interactive Benchmark Dashboard
```bash
streamlit run dashboard/app.py
```

---

## 7. Team Contributions

- **Academic Context:** B.Tech Computer Science & Engineering (AI / ML) CA1
- **Member 1 Ownership:** Model forecasting pipelines (Model A global diurnal shape baseline and Model B similarity-based kNN transfer), donor candidate filtering, and prediction artifact generation.
- **Member 2 Ownership:** Independent evaluation pipeline, metrics calculation, non-parametric statistical testing, multiple-comparisons corrections, interactive dashboard, and validation reporting.
