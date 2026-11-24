"""
Roster Verification & Eligibility Artifact Generator.
Protocol Version: 1.8 (Section 8.1 & Section 8.6)
Role: Member 2 (Evaluation, Verification, and Testing)

Generates the canonical 1,260-row building-level eligibility roster CSV artifact:
    artifacts/eligibility/building_eligibility_roster.csv
    and copies to evaluation/building_roster_eligibility.csv
Evaluates:
    - cal24_pass  (>= 23 / 24 valid readings)
    - cal72_pass  (>= 69 / 72 valid readings)
    - cal168_pass (>= 160 / 168 valid readings)
    - cal336_pass (>= 320 / 336 valid readings)
    - cal_all_pass (all four calibration windows pass)
    - fc168_pass  (>= 135 / 168 valid forecast ground-truth readings)
    - cohort_pass (cal_all_pass AND fc168_pass)
"""

from __future__ import annotations

import argparse
import csv
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set

# Ensure repository root is on sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.data.loader import (
    SEASONAL_ORIGINS,
    TARGET_SITES,
    evaluate_target_eligibility_gates,
    get_electricity_building_ids,
    load_metadata_records,
    load_meter_series_dict,
)

EXPECTED_COHORTS: Dict[str, int] = {
    "Summer_2016": 180,
    "Autumn_2016": 182,
    "Winter_2017": 274,
    "Spring_2017": 285,
}

CANONICAL_SEASONS = [
    ("Summer_2016", "2016-07-18 00:00:00"),
    ("Autumn_2016", "2016-10-17 00:00:00"),
    ("Winter_2017", "2017-01-16 00:00:00"),
    ("Spring_2017", "2017-04-17 00:00:00"),
]

ROSTER_COLUMNS = [
    "building_id",
    "site_id",
    "season",
    "forecast_origin",
    "cal24_valid_count",
    "cal24_pass",
    "cal72_valid_count",
    "cal72_pass",
    "cal168_valid_count",
    "cal168_pass",
    "cal336_valid_count",
    "cal336_pass",
    "cal_all_pass",
    "fc168_valid_count",
    "fc168_pass",
    "cohort_pass",
    "exclusion_reason",
    "primaryspaceusage",
]


def verify_and_generate_roster(
    electricity_path: Path,
    metadata_path: Path,
    output_path: Path,
) -> List[Dict]:
    """
    Evaluates all 315 electricity target buildings and generates the 1,260-row eligibility artifact.
    """
    print(f"Loading metadata from {metadata_path}...")
    meta_records = load_metadata_records(metadata_path)

    # Filter strictly to target campuses
    target_all = [r for r in meta_records if r["site_id"] in TARGET_SITES]

    # Pre-filter to buildings with electricity meter series
    print(f"Reading electricity headers from {electricity_path}...")
    elec_building_ids = get_electricity_building_ids(electricity_path)
    target_buildings = [r for r in target_all if r["building_id"] in elec_building_ids]
    target_ids = {r["building_id"] for r in target_buildings}

    print(
        f"Identified {len(target_buildings)} electricity target buildings across {TARGET_SITES} "
        f"(out of {len(target_all)} metadata records)."
    )

    print(f"Loading electricity meter readings from {electricity_path}...")
    meter_data = load_meter_series_dict(electricity_path, building_ids=target_ids)

    all_rows: List[Dict] = []

    for season, origin_str in CANONICAL_SEASONS:
        origin_dt = datetime.strptime(origin_str, "%Y-%m-%d %H:%M:%S")

        n_passed = 0
        for b_row in target_buildings:
            b_id = b_row["building_id"]
            site_id = b_row["site_id"]
            usage = b_row.get("primaryspaceusage", "")

            if b_id not in meter_data or not meter_data[b_id]:
                c24 = c72 = c168 = c336 = c_fc = 0
                p24 = p72 = p168 = p336 = cal_all = p_fc = cohort_pass = False
                reason = "MISSING_METER_DATA"
            else:
                gates = evaluate_target_eligibility_gates(meter_data[b_id], origin_dt)
                c24 = gates["cal24_valid_count"]
                p24 = gates["cal24_pass"]
                c72 = gates["cal72_valid_count"]
                p72 = gates["cal72_pass"]
                c168 = gates["cal168_valid_count"]
                p168 = gates["cal168_pass"]
                c336 = gates["cal336_valid_count"]
                p336 = gates["cal336_pass"]
                cal_all = gates["cal_all_pass"]
                c_fc = gates["fc168_valid_count"]
                p_fc = gates["fc168_pass"]
                cohort_pass = gates["cohort_pass"]

                if cohort_pass:
                    reason = "NONE"
                else:
                    failures = []
                    if not p24: failures.append("CAL24")
                    if not p72: failures.append("CAL72")
                    if not p168: failures.append("CAL168")
                    if not p336: failures.append("CAL336")
                    if not p_fc: failures.append("FC168")
                    reason = "; ".join(failures)

            if cohort_pass:
                n_passed += 1

            all_rows.append({
                "building_id": b_id,
                "site_id": site_id,
                "season": season,
                "forecast_origin": origin_str,
                "cal24_valid_count": int(c24),
                "cal24_pass": bool(p24),
                "cal72_valid_count": int(c72),
                "cal72_pass": bool(p72),
                "cal168_valid_count": int(c168),
                "cal168_pass": bool(p168),
                "cal336_valid_count": int(c336),
                "cal336_pass": bool(p336),
                "cal_all_pass": bool(cal_all),
                "fc168_valid_count": int(c_fc),
                "fc168_pass": bool(p_fc),
                "cohort_pass": bool(cohort_pass),
                "exclusion_reason": reason,
                "primaryspaceusage": usage,
            })

        expected = EXPECTED_COHORTS[season]
        print(f"Season: {season} -> Cohort Retained: {n_passed} / {len(target_buildings)} (Expected: {expected})")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=ROSTER_COLUMNS)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Eligibility roster successfully written to {output_path} ({len(all_rows)} rows).")

    # Mirror to canonical artifacts/eligibility/building_eligibility_roster.csv if different
    canonical_roster = Path("artifacts/eligibility/building_eligibility_roster.csv")
    if output_path.resolve() != canonical_roster.resolve():
        canonical_roster.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(output_path, canonical_roster)
        print(f"Mirrored eligibility roster to canonical path: {canonical_roster}")

    # Mirror to evaluation/building_roster_eligibility.csv if different
    eval_roster = Path("evaluation/building_roster_eligibility.csv")
    if output_path.resolve() != eval_roster.resolve():
        eval_roster.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(output_path, eval_roster)
        print(f"Mirrored eligibility roster to evaluation path: {eval_roster}")

    return all_rows


def main():
    parser = argparse.ArgumentParser(description="Generate 1,260-Row Building Eligibility Roster Artifact")
    parser.add_argument("--electricity", type=str, default="data/electricity_cleaned.csv", help="Path to electricity_cleaned.csv")
    parser.add_argument("--metadata", type=str, default="data/metadata.csv", help="Path to metadata.csv")
    parser.add_argument("--output", type=str, default="artifacts/eligibility/building_eligibility_roster.csv", help="Output CSV path")
    args = parser.parse_args()

    elec_p = Path(args.electricity)
    meta_p = Path(args.metadata)
    out_p = Path(args.output)

    if not elec_p.exists() or not meta_p.exists():
        print(f"Dataset files not found ({elec_p}, {meta_p}). Place dataset in data/ before running.", file=sys.stderr)
        import sys
        sys.exit(1)

    verify_and_generate_roster(elec_p, meta_p, out_p)


if __name__ == "__main__":
    main()
