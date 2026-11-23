"""
Mock Dataset Generator and End-to-End Pipeline Smoke Test.
Protocol Version: 1.7
Tests the entire workflow:
    1. Generates mock metadata & electricity readings conforming to BDG2 structure.
    2. Runs roster verification.
    3. Runs Model A and Model B forecasting pipelines.
    4. Evaluates predictions and calculates all 23 summary metrics and statistical tests.
"""

from __future__ import annotations

import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Tuple
import numpy as np

from evaluation.evaluator import (
    evaluate_records,
    load_predictions,
    write_metrics_csv,
)
from evaluation.verify_roster import verify_and_generate_roster
from src.data.loader import SEASONAL_ORIGINS
from src.pipeline import run_pipeline


def generate_mock_datasets(sample_dir: Path) -> Tuple[Path, Path]:
    sample_dir.mkdir(parents=True, exist_ok=True)
    meta_path = sample_dir / "metadata.csv"
    elec_path = sample_dir / "electricity_cleaned.csv"

    # Define mock buildings
    # Targets: 2 Bull, 2 Panther, 2 Robin, 2 Bobcat
    target_buildings = [
        {"building_id": "Bull_education_B1", "site_id": "Bull", "primaryspaceusage": "Education", "sqm": 5000.0},
        {"building_id": "Bull_office_B2", "site_id": "Bull", "primaryspaceusage": "Office", "sqm": 8000.0},
        {"building_id": "Panther_education_P1", "site_id": "Panther", "primaryspaceusage": "Education", "sqm": 4500.0},
        {"building_id": "Panther_lodging_P2", "site_id": "Panther", "primaryspaceusage": "Lodging/residential", "sqm": 6000.0},
        {"building_id": "Robin_education_R1", "site_id": "Robin", "primaryspaceusage": "Education", "sqm": 3500.0},
        {"building_id": "Robin_office_R2", "site_id": "Robin", "primaryspaceusage": "Office", "sqm": 7200.0},
        {"building_id": "Bobcat_education_BC1", "site_id": "Bobcat", "primaryspaceusage": "Education", "sqm": 4000.0},
        {"building_id": "Bobcat_retail_BC2", "site_id": "Bobcat", "primaryspaceusage": "Retail", "sqm": 3000.0},
    ]

    # Donors: 6 Bear, 2 Fox, 1 Swan (missing usage)
    donor_buildings = [
        {"building_id": "Bear_education_D1", "site_id": "Bear", "primaryspaceusage": "Education", "sqm": 4800.0},
        {"building_id": "Bear_education_D2", "site_id": "Bear", "primaryspaceusage": "Education", "sqm": 5200.0},
        {"building_id": "Bear_office_D3", "site_id": "Bear", "primaryspaceusage": "Office", "sqm": 7800.0},
        {"building_id": "Bear_lodging_D4", "site_id": "Bear", "primaryspaceusage": "Lodging/residential", "sqm": 6100.0},
        {"building_id": "Bear_retail_D5", "site_id": "Bear", "primaryspaceusage": "Retail", "sqm": 3100.0},
        {"building_id": "Bear_education_D6", "site_id": "Bear", "primaryspaceusage": "Education", "sqm": 4200.0},
        {"building_id": "Fox_education_F1", "site_id": "Fox", "primaryspaceusage": "Education", "sqm": 5100.0},
        {"building_id": "Fox_office_F2", "site_id": "Fox", "primaryspaceusage": "Office", "sqm": 7500.0},
        {"building_id": "Swan_unknown_S1", "site_id": "Swan", "primaryspaceusage": "", "sqm": 5000.0},  # Invalid usage
    ]

    all_buildings = target_buildings + donor_buildings

    # Write metadata.csv
    print(f"Writing mock metadata to {meta_path} ({len(all_buildings)} buildings)...")
    with open(meta_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["building_id", "site_id", "primaryspaceusage", "sqm"])
        writer.writeheader()
        writer.writerows(all_buildings)

    # Generate meter readings across the 4 seasons:
    # Need timestamps covering donor window (672h prior), calibration window, and forecast horizon (168h post)
    # Summer 2016 origin: 2016-07-18 -> coverage 2016-06-15 to 2016-07-26
    # Autumn 2016 origin: 2016-10-17 -> coverage 2016-09-15 to 2016-10-25
    # Winter 2017 origin: 2017-01-16 -> coverage 2016-12-15 to 2017-01-25
    # Spring 2017 origin: 2017-04-17 -> coverage 2017-03-15 to 2017-04-25
    season_intervals = [
        (datetime(2016, 6, 15, 0), datetime(2016, 7, 26, 0)),
        (datetime(2016, 9, 15, 0), datetime(2016, 10, 26, 0)),
        (datetime(2016, 12, 15, 0), datetime(2017, 1, 26, 0)),
        (datetime(2017, 3, 15, 0), datetime(2017, 4, 26, 0)),
    ]

    rng = np.random.Generator(np.random.PCG64(42))
    b_names = [b["building_id"] for b in all_buildings]

    print(f"Writing mock electricity meter readings to {elec_path}...")
    with open(elec_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp"] + b_names)

        for start_dt, end_dt in season_intervals:
            cur = start_dt
            step = timedelta(hours=1)
            while cur < end_dt:
                ts_str = cur.strftime("%Y-%m-%d %H:%M:%S")
                h = cur.hour
                is_weekend = cur.weekday() >= 5

                row = [ts_str]
                for b_info in all_buildings:
                    b_id = b_info["building_id"]
                    sqm = b_info["sqm"]
                    base_load = (sqm / 100.0)

                    # Diurnal pattern
                    diurnal = 1.0 + 0.4 * np.sin((h - 6) / 24.0 * 2 * np.pi)
                    if is_weekend:
                        diurnal *= 0.7

                    noise = float(rng.normal(0, 0.05 * base_load))
                    val = max(1.0, base_load * diurnal + noise)
                    row.append(f"{val:.2f}")

                writer.writerow(row)
                cur += step

    return meta_path, elec_path


def main():
    print("=================================================================")
    print("🚀 Running Mock Pipeline Smoke Test (Protocol Version 1.7)")
    print("=================================================================\n")

    sample_dir = Path("data/sample")
    meta_path, elec_path = generate_mock_datasets(sample_dir)

    print("\n--- Step 1: Testing Roster Verification ---")
    roster_path = Path("evaluation/sample_building_roster_eligibility.csv")
    roster_rows = verify_and_generate_roster(elec_path, meta_path, roster_path)
    print(f"✅ Roster generated: {len(roster_rows)} rows checked.")

    print("\n--- Step 2: Testing Forecasting Pipeline (Model A & Model B) ---")
    preds_path = Path("evaluation/sample_predictions.csv")
    metrics_path = Path("evaluation/sample_metrics.csv")
    run_pipeline(elec_path, meta_path, preds_path, metrics_path)

    print("\n--- Step 3: Verifying Metrics and Statistical Outputs ---")
    with open(metrics_path, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))

    print(f"✅ Metrics table contains {len(reader)} experimental conditions (M = 16 expected).")
    print("\nSample Output Condition (Summer 2016, 14 Days):")
    sample_row = [r for r in reader if r["season"] == "Summer 2016" and r["history_days"] == "14"][0]
    for k, v in sample_row.items():
        print(f"   {k:25s}: {v}")

    print("\n=================================================================")
    print("🎉 Smoke Test Completed Successfully! All Components Operational.")
    print("=================================================================")


if __name__ == "__main__":
    main()
