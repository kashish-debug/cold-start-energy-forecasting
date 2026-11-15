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
import sys
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd

# Approved Forecast Origins
SEASONAL_ORIGINS: Dict[str, str] = {
    "Summer 2016": "2016-07-18 00:00:00",
    "Autumn 2016": "2016-10-17 00:00:00",
    "Winter 2017": "2017-01-16 00:00:00",
    "Spring 2017": "2017-04-17 00:00:00",
}

EXPECTED_COHORTS: Dict[str, int] = {
    "Summer 2016": 180,
    "Autumn 2016": 182,
    "Winter 2017": 274,
    "Spring 2017": 285,
}

TARGET_CAMPUSES: List[str] = ["Bull", "Panther", "Robin", "Bobcat"]


def verify_and_generate_roster(
    electricity_path: Path,
    metadata_path: Path,
    output_path: Path,
) -> pd.DataFrame:
    """
    Evaluates all target buildings and generates the 315-row eligibility artifact.
    """
    print(f"Loading metadata from {metadata_path}...")
    meta_df = pd.read_csv(metadata_path)
    
    # Filter target buildings
    target_meta = meta_df[meta_df["site_id"].isin(TARGET_CAMPUSES)].copy()
    print(f"Identified {len(target_meta)} target buildings across {TARGET_CAMPUSES}.")

    print(f"Loading electricity meter readings from {electricity_path}...")
    meter_df = pd.read_csv(electricity_path, parse_dates=["timestamp"], index_col="timestamp")

    all_roster_dfs: List[pd.DataFrame] = []

    for season, origin_str in SEASONAL_ORIGINS.items():
        origin = pd.Timestamp(origin_str)
        fc_end = origin + pd.Timedelta(hours=168)

        # Calibration window boundaries
        cal24_start = origin - pd.Timedelta(hours=24)
        cal72_start = origin - pd.Timedelta(hours=72)
        cal168_start = origin - pd.Timedelta(hours=168)
        cal336_start = origin - pd.Timedelta(hours=336)

        rows = []
        for _, b_row in target_meta.iterrows():
            b_id = b_row["building_id"]
            site_id = b_row["site_id"]

            if b_id not in meter_df.columns:
                rows.append({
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

            series = meter_df[b_id]

            # Valid: finite, non-null, non-negative
            def count_valid(start, end) -> int:
                window = series.loc[start:end]
                # exclude right boundary if exact timestamp
                if len(window) > 0 and window.index[-1] == end:
                    window = window.iloc[:-1]
                v = window.to_numpy(dtype=np.float64)
                return int(np.sum(np.isfinite(v) & (v >= 0)))

            c24 = count_valid(cal24_start, origin)
            c72 = count_valid(cal72_start, origin)
            c168 = count_valid(cal168_start, origin)
            c336 = count_valid(cal336_start, origin)
            c_fc = count_valid(origin, fc_end)

            cal24_pass = (c24 >= 23)
            cal72_pass = (c72 >= 69)
            cal168_pass = (c168 >= 160)
            cal336_pass = (c336 >= 320)
            fc80_pass = (c_fc >= 135)

            cohort_pass = bool(cal24_pass and cal72_pass and cal168_pass and cal336_pass and fc80_pass)

            rows.append({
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

        season_roster = pd.DataFrame(rows)
        n_passed = int(season_roster["cohort_pass"].sum())
        expected = EXPECTED_COHORTS[season]
        print(f"Season: {season} -> Cohort Retained: {n_passed} / {len(season_roster)} (Expected: {expected})")
        if n_passed != expected:
            print(f"WARNING: Mismatch in {season}! Count: {n_passed}, Expected: {expected}", file=sys.stderr)

        all_roster_dfs.append(season_roster)

    full_roster = pd.concat(all_roster_dfs, ignore_index=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    full_roster.to_csv(output_path, index=False)
    print(f"Eligibility roster successfully written to {output_path}.")
    return full_roster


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
