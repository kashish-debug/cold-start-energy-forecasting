# Cold-Start Energy Forecasting for New Buildings

An academic project for B.Tech Computer Science and Engineering (CSE) / Artificial Intelligence & Machine Learning (AI-ML) — Continuous Assessment 1 (CA1).

---

## 1. Project Overview & Problem Statement

Accurately predicting energy consumption in commercial and residential buildings is critical for grid management, energy efficiency, and demand-response planning. However, traditional machine learning and time-series models require months or years of historical meter readings to generate reliable forecasts.

When a building is newly commissioned or newly metered, it suffers from a **cold-start problem**: historical consumption data is either non-existent or extremely limited (e.g., only a few days or weeks). Under these sparse conditions, standard autoregressive or deep sequential models struggle to generalize.

This project investigates cold-start forecasting strategies to predict energy consumption for newly metered buildings under varying degrees of data scarcity.

---

## 2. Planned Methodology

To address the cold-start challenge, the project plans to explore and compare:

1. **Global-Average Daily-Profile Baseline:**
   * Computes an aggregate, normalized 24-hour load profile across all available historical donor buildings or building clusters.
   * Serves as a fundamental benchmark against which cold-start models are evaluated.

2. **Similarity-Based Forecasting:**
   * Identifies donor buildings with similar metadata (e.g., primary usage, building size) and early-stage consumption patterns.
   * Leverages historical profiles or transfer patterns from donor buildings to predict future demand for the new target building.

> **Status:** *Implementation Pending.* Method details, feature engineering, and algorithms are currently under design.

---

## 3. Evaluation Strategy

Models will be evaluated against:
* **Metrics:**
  * Mean Absolute Error (MAE)
  * Root Mean Squared Error (RMSE)
* **Cold-Start Scenarios:**
  * Evaluation across multiple history lengths (e.g., varying short observation windows to assess performance degradation under different levels of cold-start severity).

> **Status:** *Evaluation Pending.* No experimental runs or benchmark scores have been completed yet.

---

## 4. Dataset Source & Licence

* **Proposed Dataset:** Building Data Genome 2 (BDG2)
* **Verification Status:** BDG2 is currently under evaluation as a candidate dataset. Its public availability, completeness, licensing terms, and suitability for cold-start evaluation across diverse building types are still being verified.
* No local data files are committed to this repository.

---

## 5. Planned Project Structure

```text
cold-start-energy-forecasting/
├── .gitignore
├── README.md
├── requirements.txt         # [Pending]
├── data/                    # Local datasets (ignored by git, except documentation)
│   └── README.md            # Dataset placement instructions
├── src/                     # [Pending] Source code
│   ├── data/                # Data loaders and preprocessing
│   ├── features/            # Feature extraction and metadata matching
│   └── models/              # Baseline and similarity-based models
├── notebooks/               # [Pending] Exploratory data analysis & prototyping
└── results/                 # [Pending] Evaluation metrics, tables, and figures
```

---

## 6. Setup & Installation

*(Pending implementation)*

Prerequisites:
* Python 3.10+
* Virtual environment (`venv` or `conda`)

Planned setup steps:

**On Windows:**
```bash
# Clone the repository
git clone https://github.com/kashish-debug/cold-start-energy-forecasting.git
cd cold-start-energy-forecasting

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies (once requirements.txt is provided)
pip install -r requirements.txt
```

**On Linux/macOS:**
```bash
# Clone the repository
git clone https://github.com/kashish-debug/cold-start-energy-forecasting.git
cd cold-start-energy-forecasting

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies (once requirements.txt is provided)
pip install -r requirements.txt
```

---

## 7. Running the Code

*(Pending implementation)*

Workflow instructions and CLI execution commands for data preprocessing, baseline evaluation, and similarity matching will be documented here once the codebase is developed.

---

## 8. Team Contributions

* **Program:** B.Tech CSE / AI-ML
* **Course Component:** CA1 Project
* **Team:** *(To be updated by project team members)*

---

## 9. Limitations

* **Sparse Observations:** Extremely short observation periods may fail to capture seasonal variations (e.g., winter heating vs. summer cooling).
* **Metadata Dependency:** Similarity-based transfer relies heavily on the availability and accuracy of building metadata (e.g., floor area, primary space usage, weather conditions).
* **External Weather Factors:** Unforeseen weather anomalies can introduce noise into early-stage similarity matching.
* **Scope:** Temporal resolution and meter scope will be finalized after dataset inspection.
