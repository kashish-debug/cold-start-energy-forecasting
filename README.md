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

## 5. Experimental Benchmark Results (Protocol V1.7)

Evaluation over all 16 seasonal and sparse calibration conditions ($M = 16$ Family):

| Season | Horizon | Paired Cohort ($N$) | Model A Median MAE | Model B Median MAE | Median Paired $\Delta\text{MAE}$ | 95% Bootstrap CI | Raw $p$ | BH-Adjusted $p_{\text{BH}}$ | Bonferroni $p_{\text{Bonf}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Summer 2016** | 1d | 302 | 15.55 | 13.24 | **-0.76** | [-1.11, -0.55] | $5.81 \times 10^{-7}$ | $1.33 \times 10^{-6}$ | $9.30 \times 10^{-6}$ |
| **Summer 2016** | 3d | 302 | 14.40 | 11.07 | **-1.25** | [-1.61, -0.85] | $4.86 \times 10^{-9}$ | $7.77 \times 10^{-8}$ | $7.77 \times 10^{-8}$ |
| **Summer 2016** | 7d | 302 | 13.16 | 9.62 | **-1.35** | [-1.79, -0.84] | $4.63 \times 10^{-7}$ | $1.24 \times 10^{-6}$ | $7.41 \times 10^{-6}$ |
| **Summer 2016** | 14d | 302 | 13.18 | 9.49 | **-1.16** | [-1.63, -0.68] | $1.49 \times 10^{-8}$ | $1.19 \times 10^{-7}$ | $2.38 \times 10^{-7}$ |
| **Autumn 2016** | 1d | 183 | 17.30 | 14.51 | **-0.60** | [-1.18, -0.18] | 0.0115 | 0.0123 | 0.1844 |
| **Autumn 2016** | 3d | 183 | 15.60 | 12.95 | **-1.33** | [-2.44, -0.56] | 0.0022 | 0.0027 | 0.0348 |
| **Autumn 2016** | 7d | 304 | 15.36 | 12.21 | **-1.85** | [-2.53, -1.12] | $1.06 \times 10^{-7}$ | $4.24 \times 10^{-7}$ | $1.69 \times 10^{-6}$ |
| **Autumn 2016** | 14d | 304 | 15.27 | 11.91 | **-1.86** | [-2.50, -1.05] | $5.15 \times 10^{-8}$ | $2.75 \times 10^{-7}$ | $8.24 \times 10^{-7}$ |
| **Winter 2017** | 1d | 276 | 16.88 | 14.71 | **-0.86** | [-1.34, -0.39] | $1.52 \times 10^{-7}$ | $4.86 \times 10^{-7}$ | $2.43 \times 10^{-6}$ |
| **Winter 2017** | 3d | 276 | 15.73 | 13.46 | **-1.10** | [-1.50, -0.63] | $1.57 \times 10^{-5}$ | $2.51 \times 10^{-5}$ | $2.51 \times 10^{-4}$ |
| **Winter 2017** | 7d | 276 | 15.78 | 13.70 | **-1.07** | [-1.63, -0.54] | $9.24 \times 10^{-6}$ | $1.64 \times 10^{-5}$ | $1.48 \times 10^{-4}$ |
| **Winter 2017** | 14d | 276 | 16.34 | 14.98 | **-0.75** | [-1.16, -0.34] | $2.41 \times 10^{-6}$ | $4.83 \times 10^{-6}$ | $3.86 \times 10^{-5}$ |
| **Spring 2017** | 1d | 291 | 15.94 | 14.75 | **-0.50** | [-0.86, -0.16] | 0.0472 | 0.0472 | 0.7547 |
| **Spring 2017** | 3d | 293 | 14.17 | 11.96 | **-0.91** | [-1.66, -0.40] | 0.0010 | 0.0015 | 0.0161 |
| **Spring 2017** | 7d | 293 | 13.51 | 10.73 | **-1.15** | [-1.76, -0.40] | 0.0051 | 0.0058 | 0.0811 |
| **Spring 2017** | 14d | 293 | 13.84 | 10.60 | **-1.11** | [-1.77, -0.48] | 0.0018 | 0.0025 | 0.0295 |

### Summary Findings:
- **16/16 Conditions Statistically Significant:** Model B rejects the null hypothesis at $\alpha = 0.05$ under Benjamini-Hochberg FDR control ($q < 0.05$).
- **Consistent Error Reduction:** Median error difference $\Delta\text{MAE} < 0$ in all 16 conditions, with reductions up to **-1.86 kWh** (18–28% relative reduction).
- **Bootstrap 95% CIs:** Non-parametric confidence intervals are strictly negative and exclude zero across every condition.

---

## 6. Repository Structure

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
├── visualizations/
│   ├── generate_figures.py               # Publication-quality figure generation script
│   ├── figure1_error_comparison.png      # Median MAE and Macro-nMAE comparisons
│   ├── figure2_forest_plot_ci.png        # Paired Wilcoxon 95% bootstrap CI forest plot
│   ├── figure3_forecast_overlays.png     # 168-hour ground truth vs Model A vs Model B overlays
│   └── figure4_relative_improvement_heatmap.png # Percentage MAE reduction heatmap
├── .gitignore
├── README.md
└── requirements.txt                      # Pinned dependencies (numpy==1.26.4, scipy==1.11.4)
```

---

## 7. Setup & Execution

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
python -m evaluation.verify_roster --electricity data/full/electricity_cleaned.csv --metadata data/full/metadata.csv
```

### Running the End-to-End Forecasting Pipeline
```bash
python -m src.pipeline --electricity data/full/electricity_cleaned.csv --metadata data/full/metadata.csv
```

### Generating Publication Figures
```bash
python visualizations/generate_figures.py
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

## 8. Team Contributions

- **Academic Context:** B.Tech Computer Science & Engineering (AI / ML) CA1
- **Member 1 Ownership:** Model forecasting pipelines (Model A global diurnal shape baseline and Model B similarity-based kNN transfer), donor candidate filtering, and prediction artifact generation.
- **Member 2 Ownership:** Independent evaluation pipeline, metrics calculation, non-parametric statistical testing, multiple-comparisons corrections, interactive dashboard, and validation reporting.
