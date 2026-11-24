# Dataset Handover & Technical Documentation

**Document Reference:** DAT-DOC-20261125-01  
**Date:** 25 November 2026, 01:01 IST  
**Source Dataset:** Building Data Genome Project 2 (BDG2)

---

## 1. Dataset Identification, Source, Citation & Licence

- **Dataset Name:** Building Data Genome Project 2 (BDG2) — Cleaned Electricity & Metadata
- **Provider / Repository:** BUDS Lab (`https://github.com/buds-lab/building-data-genome-project-2`, `master` branch)
- **Original Download URLs (Upstream Git-LFS):**
  - `electricity_cleaned.csv`: `https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/master/data/meters/cleaned/electricity_cleaned.csv`
  - `metadata.csv`: `https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/master/data/metadata/metadata.csv`
- **Academic Citation:**  
  Miller, C., Kathirgamanathan, A., Picchetti, B., et al. (2020). *The Building Data Genome Project 2, energy meter data from the ASHRAE Great Energy Predictor III competition.* Scientific Data, 7(1), 368.
- **Licence:**  
  - **Data:** **Creative Commons Attribution 4.0 International (CC BY 4.0)** (permitting sharing, copying, and redistribution in any medium or format with appropriate attribution to Miller et al., 2020).
  - **Upstream Repository Code:** MIT License.
- **Confirmation of Experimental Identity:**  
  `electricity_cleaned.csv` and `metadata.csv` are cryptographically and numerically verified as the exact inputs used for all reported experiments:
  1. Upstream Git-LFS `oid sha256` match (`b6ffc9b4...` and `992d0b29...`).
  2. Re-running `evaluation.verify_roster` on `data/electricity_cleaned.csv` and `data/metadata.csv` reproduces the canonical eligibility roster (`c7973e676281901304b6156071e085ce05ec750c1626940781faff1aa535d1ec`) **byte-for-byte** (`1,260` rows, `921` eligible building-season pairs).
  3. Cross-checking ground-truth `actual` values in `outputs/predictions/predictions.csv` against `data/electricity_cleaned.csv` yields **0 mismatches**.

---

## 2. Local Dataset Paths, Dimensions & SHA-256 Checksums

Both files have been placed in the git-ignored `data/` directory of the integration worktree (`C:\Users\Hp\OneDrive\Desktop\cold-start-energy-forecasting-integration\data\`) without modifying any tracked files or Git history:

| File Name | Local Path | Byte Size | Dimensions | Time Range | SHA-256 Checksum (Matches Upstream Git-LFS `oid sha256`) |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`electricity_cleaned.csv`** | `data/electricity_cleaned.csv` | `174,977,911` (~166.9 MB) | `17,544` rows $\times$ `1,579` cols | `2016-01-01 00:00:00` to `2017-12-31 23:00:00` | `b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3` |
| **`metadata.csv`** | `data/metadata.csv` | `272,024` (~265.6 KB) | `1,636` rows $\times$ `32` cols | Static building attributes | `992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02` |

---

## 3. Retrieval Instructions (For Reproducibility)

To retrieve the exact files from the official upstream BUDS Lab GitHub repository in PowerShell:

```powershell
New-Item -ItemType Directory -Force -Path data
Invoke-WebRequest -Uri "https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/master/data/meters/cleaned/electricity_cleaned.csv" -OutFile "data\electricity_cleaned.csv"
Invoke-WebRequest -Uri "https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/master/data/metadata/metadata.csv" -OutFile "data\metadata.csv"
Get-FileHash -Algorithm SHA256 data\electricity_cleaned.csv, data\metadata.csv
```

---

## 4. Schema & Missing-Value Summary

### 4.1 `electricity_cleaned.csv` (`17,544` $\times$ `1,579`)
- `timestamp` (string): Continuous hourly local timestamps (`YYYY-MM-DD HH:00:00`), spanning 2016 (leap year: 8,784h) and 2017 (8,760h) = 17,544h, with zero UTC/DST shifts.
- **1,578 Meter Columns:** Building identifiers (e.g., `Panther_education_Austin`), hourly electricity consumption in **kWh**.
- **Missing-Value Summary:** `2,471,853` missing (`NaN`) cells out of `27,684,432` total meter cells (**8.93%** missingness); `25,212,579` strictly positive readings (`0` negative values). Site outages: `Bull` (123 buildings) is unmetered in 2016; `Bobcat` (35 buildings) has a winter outage in January 2017.

### 4.2 `metadata.csv` (`1,636` $\times$ `32`)
- Key modeling columns: `building_id`, `site_id` (19 campuses: 4 target + 15 donor), `primaryspaceusage`, `sqm` (gross floor area), `electricity`.
- **Missing-Value Summary:** `building_id`, `site_id`, and `sqm` have **0 missing values**. `primaryspaceusage` has 21 nulls (19 on donor site `Swan`, plus 2 non-electricity buildings). All 315 target electricity buildings have 100% valid `primaryspaceusage` and $\text{sqm} > 0$.

---

## 5. Upstream Cleaning & Runtime Preprocessing Procedure

1. **Upstream Raw-to-Cleaned Transformation (BDG2):**
   - Upstream BDG2 (`data/meters/raw/electricity.csv` $\to$ `data/meters/cleaned/electricity_cleaned.csv`) removed extreme meter spikes/outliers and converted raw `0.0` meter readings to empty (`NaN`) cells (verified in `project_handover/02_dataset_audits/dataset_audit_3.md`).
2. **Runtime Ingestion & Partitioning (`src/data/loader.py`):**
   - Filters `metadata.csv` to the `1,578` buildings present in `electricity_cleaned.csv` (`315` target + `1,263` donor).
   - Partitions strictly by campus: **4 target sites** (`Bull`, `Panther`, `Robin`, `Bobcat`) vs. **15 donor sites** (`Bear`, `Cockatoo`, `Crow`, `Eagle`, `Fox`, `Gator`, `Hog`, `Lamb`, `Moose`, `Mouse`, `Peacock`, `Rat`, `Shrew`, `Swan`, `Wolf`; `1,244` valid for Model B after excluding 19 `Swan` buildings missing `primaryspaceusage`).
   - Enforces zero-imputation prohibition (missing values remain `NaN`), seasonal cohort completeness gates ($\ge 95\%$ across all 4 calibration horizons and $\ge 80\%$ in the 168h forecast window $\implies$ `921` eligible building-season pairs), and Model B internal 1–2h linear template interpolation (never across Sunday 23:00 $\to$ Monday 00:00).

---

## 6. Recommended Storage Method for Professor Handover

- **Do NOT commit to GitHub:** `electricity_cleaned.csv` (`174.98` MB) exceeds GitHub's 100 MB file size limit and is excluded via `.gitignore`.
- **Recommended Access Method:**
  1. Share a read-only **Google Drive or OneDrive** folder containing `electricity_cleaned.csv` and `metadata.csv` alongside their SHA-256 checksums (`b6ffc9b4...` and `992d0b29...`).
  2. Document the direct upstream BDG2 GitHub/Media URLs and PowerShell retrieval commands in `README.md` so the professor or any reviewer can independently verify and download the exact files from the original source.
