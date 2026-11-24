# Live Demonstration Runbook & Reproducibility Guide (Windows PowerShell)

**Document Reference:** RUN-DEMO-20261125-01  
**Target Worktree:** `C:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting-integration`  
**Branch:** `integrate-remote-implementation`

---

## 1. Environment Setup (Windows PowerShell)

> [!NOTE]
> **Python Version Note:** `requirements.txt` pins `numpy==1.26.4` and `scipy==1.11.4` for Protocol V1.7 reproducibility, which require **Python 3.10–3.12**. On Python 3.14, install unpinned `numpy`, `scipy`, `pandas`, `streamlit` if building a fresh demo environment.

```powershell
# 1. Navigate to the integration repository
cd C:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting-integration

# 2. Create and activate a virtual environment (Python 3.10–3.12 recommended)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
# (If running on Python 3.14 without 3.12 wheels, install: pip install numpy scipy pandas matplotlib seaborn scikit-learn streamlit plotly)
```

---

## 2. Dataset Configuration

No separate offline preprocessing script is required; `src/data/loader.py` ingests the raw BDG2 CSVs directly and enforces all eligibility and overlap rules at runtime.

```powershell
# Create git-ignored data directory and place raw BDG2 files
New-Item -ItemType Directory -Force -Path data
Copy-Item "C:\Users\Hp\.gemini\antigravity\brain\392ec4f3-77ee-4425-9a60-5091ef024548\scratch\electricity_cleaned.csv" -Destination data\electricity_cleaned.csv
Copy-Item "C:\Users\Hp\.gemini\antigravity\brain\392ec4f3-77ee-4425-9a60-5091ef024548\scratch\metadata.csv" -Destination data\metadata.csv
```

---

## 3. Step-by-Step Live Demo Script

### Step 1: Run the Complete Unit & Regression Test Suite
```powershell
python -m unittest discover -s tests -v
```
- **Expected Output:** `Ran 46 tests in ~3-5s — OK`
- **Talking Point:** Demonstrates 46 automated unit and contract tests covering dataset partitioning (15 donor sites, 4 target sites), Model A/B mathematics, Wilcoxon zero-difference handling (`zero_method='wilcox'`), single-accumulation integrity, and delta sign conventions ($\Delta = \text{MAE}_B - \text{MAE}_A$).

### Step 2: Verify Target Building Cohort Eligibility Roster
```powershell
python -m evaluation.verify_roster --electricity data\electricity_cleaned.csv --metadata data\metadata.csv --output artifacts\eligibility\building_eligibility_roster.csv
```
- **Expected Output:** Exports 1,260 rows (315 electricity target buildings $\times$ 4 seasons), reporting **921** eligible building-season pairs (`Summer`: 180, `Autumn`: 182, `Winter`: 274, `Spring`: 285) and **9** buildings ineligible across all 4 seasons.

### Step 3: Run Evaluation Engine on Existing Canonical Predictions
*(Fast demo command — avoids re-running the full 16-condition Model A/B prediction generation while demonstrating live statistical evaluation)*
```powershell
python -m evaluation.evaluator --predictions outputs\predictions\predictions.csv --building-metrics outputs\metrics\metrics.csv --statistical-tests outputs\metrics\statistical_tests.csv --output evaluation\metrics.csv
```
- **Expected Output:**
  - `Building-level metrics written to outputs/metrics/metrics.csv (7368 rows).` (All `VALID`, 0 duplicate keys)
  - `Statistical tests table written to outputs/metrics/statistical_tests.csv (16 conditions).`
  - `Legacy metrics written to evaluation/metrics.csv (16 conditions).`
- **Talking Point:** Shows that `evaluation/metrics.csv` satisfies the ratified 23-column V1.7 contract, `outputs/metrics/statistical_tests.csv` provides the 18-column V1.8 DRAFT summary (with Wilcoxon $W$), and `outputs/metrics/metrics.csv` provides the 7,368 supplementary building-level records.

### Step 4: Inspect Key Empirical Results
```powershell
python -c "import pandas as pd; df = pd.read_csv('outputs/metrics/statistical_tests.csv'); print(df[['season','history_days','n_paired','macro_nmae_model_a','macro_nmae_model_b','median_paired_diff','wilcoxon_stat','p_raw','p_bh','p_bonf']].to_string(index=False))"
```
- **Talking Points for Viva:**
  1. **Median & Normalized Performance:** Model B achieves lower median MAE and lower Macro nMAE in **16 / 16** conditions, with all 16 bootstrap 95% CIs strictly below zero.
  2. **Multiplicity Corrections ($M = 16$):** Under Benjamini-Hochberg FDR ($\alpha = 0.05$), **16 / 16** conditions are significant ($\max p_{\text{bh}} = 0.0457$). Under conservative Bonferroni ($\alpha = 0.05$, $p_{\text{raw}} < 0.003125$), **12 / 16** conditions are significant (exceptions: Autumn 1d, Autumn 7d, Spring 1d, Spring 7d).
  3. **Autumn 2016 1-Day Precision:** Building `Robin_education_Derick` has an exact zero paired difference ($0.0\text{ kWh}$), correctly dropped under `zero_method='wilcox'` ($N_r = 181$, $W = 6358.0$, $p_{\text{raw}} = 0.007834$).
  4. **Scope & Governance:** Results are descriptive of the 4 BDG2 target campuses (within-site clustering applies, not universal cross-site proof). **Protocol V1.7** is the ratified baseline; **Protocol V1.8** remains an unratified draft pending Member 2 sign-off.

### Step 5: Launch the Interactive Streamlit Dashboard
*(Requires `streamlit` installed in the active environment)*
```powershell
streamlit run dashboard/app.py
```
- **Expected Output:** Opens `http://localhost:8501` displaying Protocol V1.7 cohort metrics, `evaluation/metrics.csv` bar charts (Mean MAE and Macro nMAE), and the 16-condition Wilcoxon/Bootstrap/BH/Bonferroni table.
- **Note:** Tab 3 (`Predictions & Profiles`) confirms `evaluation/predictions.csv` presence without plotting individual hourly curves.
