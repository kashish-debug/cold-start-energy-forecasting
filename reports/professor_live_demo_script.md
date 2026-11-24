# Live Professor Demonstration Script (5–10 Minutes)

**Project:** Cold-Start Energy Forecasting for New Buildings  
**Presenter Guide:** Simple step-by-step sequence for tomorrow's demonstration.

---

## Before You Start (1-Minute Setup)
1. Open **VS Code** (or **Windows PowerShell**) in the project folder:  
   `C:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting-integration`
2. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
3. Launch the interactive dashboard in one terminal window (keep it running):
   ```powershell
   streamlit run dashboard/app.py
   ```
   Your browser will open `http://localhost:8501`. Keep a second PowerShell tab open for quick terminal commands.

---

## Step-by-Step 5–10 Minute Demo Sequence

### Stage 1: Project Structure & Cold-Start Problem (1–2 min)
- **What to show:** Open VS Code Explorer (or GitHub repository) showing `src/`, `evaluation/`, `dashboard/`, `tests/`, `documentation/`, and `data/`.
- **What to say:**
  > "Our project solves the **cold-start energy forecasting** problem for new or newly metered commercial buildings. Traditional forecasting models need months or years of historical smart-meter data, which new buildings don't have. We test whether we can forecast 7 days (168 hours) of electricity demand using only 1, 3, 7, or 14 days of target building history by transferring load shapes from established 'donor' buildings on other campuses."

### Stage 2: Dataset Source & Dimensions (1–2 min)
- **What to show:** Open `reports/dataset_documentation.md` and show `data\electricity_cleaned.csv` and `data\metadata.csv` in File Explorer.
- **What to say:**
  > "We use the open-access **Building Data Genome Project 2 (BDG2)** dataset (Miller et al., 2020, *Scientific Data*, CC BY-SA 4.0 upstream license). `electricity_cleaned.csv` (175 MB) has 17,544 continuous hourly rows across 2016–2017 for 1,578 electricity meters. To prevent site leakage, we strictly split the 19 campuses into **15 donor campuses (1,263 buildings)** and **4 unseen target campuses (315 buildings)**: Bull, Panther, Robin, and Bobcat."

### Stage 3: Model A vs. Model B (1–2 min)
- **What to show:** Open `src/models/model_a.py` and `src/models/model_b.py` briefly.
- **What to say:**
  > "**Model A (Baseline)** takes a single global average 24-hour shape from all eligible donors and scales it to the target building's mean. **Model B (Our Method)** selects the **top-5 most similar donor buildings** ($k\text{NN}$) using building type (`primaryspaceusage`), floor area (`sqm`), and short-history load shape correlation, then averages their normalized 168-hour weekly templates."

### Stage 4: Live Dashboard & Real Experimental Outputs (2–3 min)
- **What to show:** Switch to your browser at `http://localhost:8501` (`dashboard/app.py`).
  1. Point to the **Cohort Overview** cards at the top: `180/315` (Summer), `182/315` (Autumn), `274/315` (Winter), `285/315` (Spring) — **921 eligible building-season pairs** total (with 9 electricity target buildings ineligible across all 4 seasons).
  2. Click **Tab 1: Model Performance Metrics** and filter by season (e.g., `Summer_2016` or `Winter_2017`). Show the Mean MAE and Macro nMAE bar charts.
  3. Click **Tab 2: Statistical Hypothesis Testing**. Point to `median_paired_diff_mae`, `ci_95_lower`/`ci_95_upper`, `p_raw`, `p_bh`, and `p_bonf`.
- **What to say:**
  > "All 16 conditions (4 seasons $\times$ 4 history lengths) use the exact same paired building cohort. Model B achieves **lower median MAE** and **lower Macro nMAE in all 16 out of 16 conditions**, and all 16 bootstrap 95% confidence intervals exclude zero. Under Benjamini-Hochberg FDR correction, **16/16** conditions are statistically significant ($p_{\text{bh}} < 0.05$); under stricter Bonferroni correction, **12/16** remain significant."
- **If the professor clicks Tab 3 (`Predictions & Profiles`):**
  > "Tab 3 verifies that the 145 MB `predictions.csv` file is present, while detailed per-building hourly plotting is deferred as a future dashboard enhancement."

### Stage 5: Automated Tests & Limitations (1 min)
- **What to run in PowerShell:**
  ```powershell
  python -m unittest discover -s tests -v
  ```
- **What to say:**
  > "All **46 unit and contract tests** pass. Finally, we emphasize two key limitations: (1) all 315 target buildings come from only **4 campuses**, so within-site clustering means our statistical tests describe within-sample performance rather than universal generalization to every campus worldwide; and (2) **Protocol V1.7** is our jointly ratified baseline, while **V1.8** remains an unratified integration draft pending partner sign-off."

---

## Common Professor Questions & Short Answers

1. **Why is Model B's arithmetic mean MAE slightly higher than Model A's in raw kWh, even though Model B wins on median MAE and Macro nMAE?**  
   *Answer:* "Building sizes in BDG2 span from $<2\text{ kW}$ to $>800\text{ kW}$. Arithmetic mean MAE in raw kWh is dominated by a few massive campus outliers, whereas Macro nMAE normalizes each building by its own mean consumption, and Model B achieves lower error on 65.74% (2,422 / 3,684) of individual building evaluations."
2. **Why did you use Wilcoxon signed-rank instead of a paired t-test?**  
   *Answer:* "Building-level forecast errors are heavily skewed by outliers, violating normality. Wilcoxon signed-rank is non-parametric and evaluates paired differences without assuming normality."
3. **Why is the 175 MB dataset not on GitHub?**  
   *Answer:* "GitHub has a 100 MB file size limit. We keep `data/` and `predictions.csv` git-ignored and share the verified BDG2 files via Google Drive / OneDrive with SHA-256 checksums and upstream BUDS Lab links."
