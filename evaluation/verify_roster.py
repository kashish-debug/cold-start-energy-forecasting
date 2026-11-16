"""
Roster Verification & Eligibility Artifact Generator.
Protocol Version: 1.7 (Section 4 & Section 9)
Role: Member 2 (Evaluation and Verification)

Generates the dedicated 315-row building-level eligibility roster CSV artifact:
    evaluation/building_roster_eligibility.csv
Evaluates:
    - cal24_pass  (>= 23 / 24 valid readings)
    - cal72_pass  (>= 69 / 72 valid readings)
    - cal168_pass (>= 160 / 168 valid readings)
    - cal336_pass (>= 320 / 336 valid readings)
    - fc80_pass   (>= 135 / 168 valid forecast ground-truth readings)
    - cohort_pass (all four calibration gates AND fc80 gate pass)
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Set

import numpy as np

from src.data.loader import (
    SEASONAL_ORIGINS,
    TARGET_SITES,
    load_metadata_records,
    load_meter_series_dict,
    slice_series,
)

EXPECTED_COHORTS: Dict[str, int] = {
    "Summer 2016": 180,
    "Autumn 2016": 182,
    "Winter 2017": 274,
    "Spring 2017": 285,
}

ROSTER_COLUMNS = [
    "season",
    "building_id",
    "site_id",
    "cal24_pass",
    "cal72_pass",
    "cal168_pass",
    "cal336_pass",
    "fc80_pass",
    "cohort_pass",
]


def verify_and_generate_roster(
    electricity_path: Path,
    metadata_path: Path,
    output_path: Path,
) -> List[Dict]:
    """
    Evaluates all target buildings and generates the 315-row eligibility artifact.
    """
    print(f"Loading metadata from {metadata_path}...")
    meta_records = load_metadata_records(metadata_path)
    target_buildings = [r for r in meta_records if r["site_id"] in TARGET_SITES]
    target_ids = {r["building_id"] for r in target_buildings}
    print(f"Identified {len(target_buildings)} target buildings across {TARGET_SITES}.")

    print(f"Loading electricity meter readings from {electricity_path}...")
    meter_data = load_meter_series_dict(electricity_path, building_ids=target_ids)

    all_rows: List[Dict] = []

    for season, origin_str in SEASONAL_ORIGINS.items():
        origin_dt = datetime.strptime(origin_str, "%Y-%m-%d %H:%M:%S")
        fc_end_dt = origin_dt + timedelta(hours=168)

        # Calibration window starts
        cal24_start = origin_dt - timedelta(hours=24)
        cal72_start = origin_dt - timedelta(hours=72)
        cal168_start = origin_dt - timedelta(hours=168)
        cal336_start = origin_dt - timedelta(hours=336)

        n_passed = 0
        for b_row in target_buildings:
            b_id = b_row["building_id"]
            site_id = b_row["site_id"]

            if b_id not in meter_data:
                all_rows.append({
                    "season": season,
                    "building_id": b_id,
                    "site_id": site_id,
                    "cal24_pass": False,
                    "cal72_pass": False,
                    "cal168_pass": False,
                    "cal336_pass": False,
                    "fc80_pass": False,
                    "cohort_pass": False,
                })
                continue

            b_dict = meter_data[b_id]

            def count_valid(start_dt: datetime, end_dt: datetime) -> int:
                _, vals = slice_series(b_dict, start_dt, end_dt)
                return int(np.sum(np.isfinite(vals) & (vals >= 0)))

            c24 = count_valid(cal24_start, origin_dt)
            c72 = count_valid(cal72_start, origin_dt)
            c168 = count_valid(cal168_start, origin_dt)
            c336 = count_valid(cal336_start, origin_dt)
            c_fc = count_valid(origin_dt, fc_end_dt)

            cal24_pass = (c24 >= 23)
            cal72_pass = (c72 >= 69)
            cal168_pass = (c168 >= 160)
            cal336_pass = (c336 >= 320)
            fc80_pass = (c_fc >= 135)

            cohort_pass = bool(cal24_pass and cal72_pass and cal168_pass and cal336_pass and fc80_pass)
            if cohort_pass:
                n_passed += 1

            all_rows.append({
                "season": season,
                "building_id": b_id,
                "site_id": site_id,
                "cal24_pass": cal24_pass,
                "cal72_pass": cal72_pass,
                "cal168_pass": cal168_pass,
                "cal336_pass": cal336_pass,
                "fc80_pass": fc80_pass,
                "cohort_pass": cohort_pass,
            })

        expected = EXPECTED_COHORTS[season]
        print(f"Season: {season} -> Cohort Retained: {n_passed} / {len(target_buildings)} (Expected: {expected})")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=ROSTER_COLUMNS)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Eligibility roster successfully written to {output_path} ({len(all_rows)} rows).")
    return all_rows


def main():
    parser = argparse.ArgumentParser(description="Generate 315-Row Building Eligibility Roster Artifact")
    parser.add_argument("--electricity", type=str, default="data/electricity_cleaned.csv", help="Path to electricity_cleaned.csv")
    parser.add_argument("--metadata", type=str, default="data/metadata.csv", help="Path to metadata.csv")
    parser.add_argument("--output", type=str, default="evaluation/building_roster_eligibility.csv", help="Output CSV path")
    args = parser.parse_args()

    elec_p = Path(args.electricity)
    meta_p = Path(args.metadata)
    out_p = Path(args.output)

    if not elec_p.exists() or not meta_p.exists():
        print(f"Dataset files not found ({elec_p}, {meta_p}). Place dataset in data/ before running.", file=sys.stderr)
        sys.exit(1)

    verify_and_generate_roster(elec_p, meta_p, out_p)


if __name__ == "__main__":
    main()
