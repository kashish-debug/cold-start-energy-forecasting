"""
Full Forecasting Pipeline Runner for Model A and Model B.
Protocol Version: 1.8 (Section 8.0 - 8.6)
Coordinates:
    - Site partitioning and candidate pool separation (filtered to electricity meters)
    - Target cohort eligibility evaluation and roster artifact generation
    - Model A baseline diurnal shape construction & scaling
    - Model B prediction template extraction, similarity vector construction & kNN ranking
    - Retained-NaN policy enforcement (1,237,824 forecast predictions)
    - Building-level metrics export (7,368 rows x 12 cols)
    - Condition-level statistical tests export (16 rows x 18 cols)
"""

from __future__ import annotations

import argparse
import csv
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

# Ensure repository root is on sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import numpy as np

from evaluation.evaluator import (
    BUILDING_METRICS_COLUMNS,
    METRICS_COLUMNS,
    PREDICTIONS_SCHEMA,
    STATISTICAL_TESTS_COLUMNS,
    evaluate_building_metrics,
    evaluate_statistical_tests,
    write_csv_table,
)
from evaluation.verify_roster import verify_and_generate_roster
from src.data.loader import (
    HISTORY_LENGTHS,
    check_target_cohort_eligibility,
    get_electricity_building_ids,
    load_metadata_records,
    load_meter_series_dict,
    partition_metadata_records,
    slice_series,
)
from src.models.model_a import (
    build_global_diurnal_shape,
    check_donor_eligibility_model_a,
    generate_forecast_model_a,
)
from src.models.model_b import (
    build_donor_prediction_template,
    compute_pairwise_distance,
    construct_similarity_vector,
    generate_forecast_model_b,
    select_top5_donors,
)

CANONICAL_SEASONS = [
    ("Summer_2016", "2016-07-18 00:00:00"),
    ("Autumn_2016", "2016-10-17 00:00:00"),
    ("Winter_2017", "2017-01-16 00:00:00"),
    ("Spring_2017", "2017-04-17 00:00:00"),
]


def run_pipeline(
    electricity_path: Path,
    metadata_path: Path,
    predictions_output_path: Path,
    building_metrics_output_path: Path,
    statistical_output_path: Path,
    roster_output_path: Path,
    legacy_metrics_output_path: Optional[Path] = None,
) -> None:
    """
    Executes the full forecasting pipeline across all 4 seasons and 4 history lengths.
    Zero pandas dependency; uses pure Python standard library + NumPy + SciPy.
    """
    print("=" * 60)
    print("STARTING COLD-START FORECASTING PIPELINE (PROTOCOL V1.8)")
    print("=" * 60)

    # -------------------------------------------------------------------------
    # 0. Generate Building Eligibility Roster (1,260 rows)
    # -------------------------------------------------------------------------
    print(f"\n[Step 0] Generating Building Eligibility Roster ({roster_output_path})...")
    verify_and_generate_roster(electricity_path, metadata_path, roster_output_path)

    # -------------------------------------------------------------------------
    # 1. Metadata Partitioning (Pre-filtered by Electricity Meters)
    # -------------------------------------------------------------------------
    print(f"\n[Step 1] Loading and partitioning metadata records...")
    elec_building_ids = get_electricity_building_ids(electricity_path)
    meta_records = load_metadata_records(metadata_path)

    target_meta, donor_all_meta, donor_model_b_meta = partition_metadata_records(
        meta_records, electricity_building_ids=elec_building_ids
    )

    target_ids = {r["building_id"] for r in target_meta}
    donor_all_ids = {r["building_id"] for r in donor_all_meta}
    needed_building_ids = target_ids.union(donor_all_ids)

    print(
        f"Partitioned Campuses (Filtered to Electricity Meters): "
        f"{len(target_meta)} Target Buildings (Bull, Panther, Robin, Bobcat); "
        f"{len(donor_all_meta)} Model A Donors (15 sites); "
        f"{len(donor_model_b_meta)} Model B Donors with valid usage."
    )

    # -------------------------------------------------------------------------
    # 2. Electricity Time Series Ingestion
    # -------------------------------------------------------------------------
    print(f"\n[Step 2] Loading electricity meter readings for {len(needed_building_ids)} buildings...")
    meter_data = load_meter_series_dict(electricity_path, building_ids=needed_building_ids)
    print(f"Ingested time series for {len(meter_data)} buildings successfully.")

    all_prediction_records: List[Dict] = []

    # -------------------------------------------------------------------------
    # 3. Seasonal Forecasting Loops
    # -------------------------------------------------------------------------
    for season, origin_str in CANONICAL_SEASONS:
        origin_dt = datetime.strptime(origin_str, "%Y-%m-%d %H:%M:%S")
        donor_start_dt = origin_dt - timedelta(hours=672)
        fc_end_dt = origin_dt + timedelta(hours=168)
        fc_timestamps = [origin_dt + timedelta(hours=i) for i in range(168)]

        print(f"\n==========================================")
        print(f"Processing Season: {season} (Origin: {origin_dt})")
        print(f"==========================================")

        # 3a. Model A Global Diurnal Shape Construction
        print("Evaluating Model A donor pool eligibility (>=605h, 24h coverage, mean > 0)...")
        model_a_donor_profiles = []
        for d_row in donor_all_meta:
            d_id = d_row["building_id"]
            if d_id not in meter_data:
                continue
            d_ts, d_vals = slice_series(meter_data[d_id], donor_start_dt, origin_dt)
            if len(d_vals) == 0:
                continue
            eligible, p_tilde = check_donor_eligibility_model_a(d_ts, d_vals)
            if eligible and p_tilde is not None:
                model_a_donor_profiles.append(p_tilde)

        print(f"Model A Eligible Donors in D_A: {len(model_a_donor_profiles)}")
        global_shape = None
        if len(model_a_donor_profiles) > 0:
            global_shape = build_global_diurnal_shape(model_a_donor_profiles)

        # 3b. Model B Prediction Templates & Area Filter
        print("Evaluating Model B donor pool (sqm > 0, template completeness & internal interpolation)...")
        model_b_eligible_donors = []  # tuples: (building_id, site_id, usage, sqm, norm_template)

        for d_row in donor_model_b_meta:
            d_id = d_row["building_id"]
            d_site = d_row["site_id"]
            d_usage = d_row["primaryspaceusage"]
            d_sqm = d_row["sqm"]

            if d_sqm <= 0 or not np.isfinite(d_sqm):
                continue
            if d_id not in meter_data:
                continue

            d_ts, d_vals = slice_series(meter_data[d_id], donor_start_dt, origin_dt)
            if len(d_vals) == 0:
                continue

            norm_template = build_donor_prediction_template(d_ts, d_vals)
            if norm_template is not None:
                model_b_eligible_donors.append((d_id, d_site, d_usage, d_sqm, norm_template))

        print(f"Model B Eligible Donors with valid templates: {len(model_b_eligible_donors)}")

        # 3c. Common Target Cohort Filtering
        seasonal_target_meta = [
            t_row for t_row in target_meta
            if t_row["building_id"] in meter_data
            and check_target_cohort_eligibility(meter_data[t_row["building_id"]], origin_dt)
        ]
        print(
            f"Common Target Cohort for {season}: {len(seasonal_target_meta)} / {len(target_meta)} "
            f"buildings passed universal calibration & forecast completeness gates."
        )

        # 3d. Forecast Generation per History Length & Target Building
        for h_days in HISTORY_LENGTHS:
            print(f"\n--- History Length: {h_days} Days ({h_days * 24} Hours) ---")
            calib_start_dt = origin_dt - timedelta(hours=24 * h_days)

            # Pre-extract donor similarity vectors for this history length
            donor_sim_vectors = []
            for d_id, d_site, d_usage, d_sqm, template in model_b_eligible_donors:
                _, d_calib_vals = slice_series(meter_data[d_id], calib_start_dt, origin_dt)
                vec = construct_similarity_vector(d_calib_vals, h_days)
                donor_sim_vectors.append((d_id, d_site, d_usage, d_sqm, template, vec))

            n_target_processed = 0
            n_model_a_valid = 0
            n_model_b_valid = 0

            for t_row in seasonal_target_meta:
                t_id = t_row["building_id"]
                t_site = t_row["site_id"]
                t_usage = t_row["primaryspaceusage"]
                t_sqm = t_row["sqm"]

                t_dict = meter_data[t_id]
                _, calib_vals = slice_series(t_dict, calib_start_dt, origin_dt)
                _, fc_actuals = slice_series(t_dict, origin_dt, fc_end_dt)

                n_target_processed += 1

                # -------------------------------------------------------------
                # Model A Forecast with Retained-NaN Policy
                # -------------------------------------------------------------
                preds_a = None
                if global_shape is not None:
                    preds_a = generate_forecast_model_a(calib_vals, global_shape, fc_timestamps)

                if preds_a is not None:
                    n_model_a_valid += 1
                    for ts, act, pr in zip(fc_timestamps, fc_actuals, preds_a):
                        all_prediction_records.append({
                            "season": season,
                            "forecast_start": origin_str,
                            "building_id": t_id,
                            "site_id": t_site,
                            "history_days": h_days,
                            "model": "Model A",
                            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                            "actual": act,
                            "predicted": pr,
                        })
                else:
                    # Retained-NaN slice
                    for ts, act in zip(fc_timestamps, fc_actuals):
                        all_prediction_records.append({
                            "season": season,
                            "forecast_start": origin_str,
                            "building_id": t_id,
                            "site_id": t_site,
                            "history_days": h_days,
                            "model": "Model A",
                            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                            "actual": act,
                            "predicted": np.nan,
                        })

                # -------------------------------------------------------------
                # Model B Forecast with Retained-NaN Policy
                # -------------------------------------------------------------
                preds_b = None
                if t_sqm > 0 and t_usage != "" and len(donor_sim_vectors) >= 5:
                    v_target = construct_similarity_vector(calib_vals, h_days)
                    candidate_scores = []

                    for d_id, d_site, d_usage, d_sqm, template, v_d in donor_sim_vectors:
                        dist = compute_pairwise_distance(
                            v_target=v_target,
                            target_usage=t_usage,
                            target_sqm=t_sqm,
                            v_donor=v_d,
                            donor_usage=d_usage,
                            donor_sqm=d_sqm,
                        )
                        if dist is not None:
                            usage_mismatch = 0 if t_usage == d_usage else 1
                            candidate_scores.append((dist, usage_mismatch, d_id, template))

                    top5_templates = select_top5_donors(candidate_scores)
                    if top5_templates is not None:
                        preds_b = generate_forecast_model_b(calib_vals, top5_templates)

                if preds_b is not None:
                    n_model_b_valid += 1
                    for ts, act, pr in zip(fc_timestamps, fc_actuals, preds_b):
                        all_prediction_records.append({
                            "season": season,
                            "forecast_start": origin_str,
                            "building_id": t_id,
                            "site_id": t_site,
                            "history_days": h_days,
                            "model": "Model B",
                            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                            "actual": act,
                            "predicted": pr,
                        })
                else:
                    # Retained-NaN slice
                    for ts, act in zip(fc_timestamps, fc_actuals):
                        all_prediction_records.append({
                            "season": season,
                            "forecast_start": origin_str,
                            "building_id": t_id,
                            "site_id": t_site,
                            "history_days": h_days,
                            "model": "Model B",
                            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                            "actual": act,
                            "predicted": np.nan,
                        })

            print(
                f"Completed {season} ({h_days}d): Processed {n_target_processed} target buildings; "
                f"Valid Model A: {n_model_a_valid}, Valid Model B: {n_model_b_valid}"
            )

    # -------------------------------------------------------------------------
    # 4. Export Predictions (1,237,824 rows)
    # -------------------------------------------------------------------------
    print(f"\n[Step 4] Writing {len(all_prediction_records)} prediction records to {predictions_output_path}...")
    write_csv_table(all_prediction_records, PREDICTIONS_SCHEMA, predictions_output_path)

    # Mirror to evaluation/predictions.csv
    eval_pred = Path("evaluation/predictions.csv")
    if predictions_output_path.resolve() != eval_pred.resolve():
        eval_pred.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(predictions_output_path, eval_pred)
        print(f"Mirrored predictions to evaluation path: {eval_pred}")

    # -------------------------------------------------------------------------
    # 5. Evaluate and Export Building-Level Metrics (7,368 rows x 12 cols)
    # -------------------------------------------------------------------------
    print(f"\n[Step 5] Evaluating building-level metrics (7,368 rows)...")
    building_rows = evaluate_building_metrics(all_prediction_records)
    write_csv_table(building_rows, BUILDING_METRICS_COLUMNS, building_metrics_output_path)
    print(f"Building-level metrics written to {building_metrics_output_path} ({len(building_rows)} rows).")

    # -------------------------------------------------------------------------
    # 6. Evaluate and Export Condition Statistical Tests (16 rows x 18 cols)
    # -------------------------------------------------------------------------
    print(f"\n[Step 6] Evaluating condition-level statistical tests (16 rows)...")
    stat_rows, legacy_rows = evaluate_statistical_tests(all_prediction_records, building_rows=building_rows)
    write_csv_table(stat_rows, STATISTICAL_TESTS_COLUMNS, statistical_output_path)
    print(f"Statistical tests written to {statistical_output_path} ({len(stat_rows)} conditions).")

    if legacy_metrics_output_path is not None:
        write_csv_table(legacy_rows, METRICS_COLUMNS, legacy_metrics_output_path)
        print(f"Legacy metrics written to {legacy_metrics_output_path} ({len(legacy_rows)} conditions).")

    print("\n" + "=" * 60)
    print("PIPELINE EXECUTION COMPLETE")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description="End-to-End Forecasting & Evaluation Pipeline (Protocol V1.8)")
    parser.add_argument("--electricity", type=str, default="data/electricity_cleaned.csv", help="Path to electricity_cleaned.csv")
    parser.add_argument("--metadata", type=str, default="data/metadata.csv", help="Path to metadata.csv")
    parser.add_argument("--predictions", type=str, default="outputs/predictions/predictions.csv", help="Path to output predictions.csv")
    parser.add_argument("--building-metrics", type=str, default="outputs/metrics/metrics.csv", help="Path to output building-level metrics.csv")
    parser.add_argument("--statistical-tests", type=str, default="outputs/metrics/statistical_tests.csv", help="Path to output statistical_tests.csv")
    parser.add_argument("--roster", type=str, default="artifacts/eligibility/building_eligibility_roster.csv", help="Path to output roster CSV")
    parser.add_argument("--legacy-metrics", type=str, default="evaluation/metrics.csv", help="Path to legacy condition metrics.csv")
    args = parser.parse_args()

    elec_p = Path(args.electricity)
    meta_p = Path(args.metadata)
    preds_p = Path(args.predictions)
    b_metr_p = Path(args.building_metrics)
    stat_p = Path(args.statistical_tests)
    roster_p = Path(args.roster)
    legacy_p = Path(args.legacy_metrics) if args.legacy_metrics else None

    if not elec_p.exists() or not meta_p.exists():
        print(f"Error: Dataset files not found at {elec_p} or {meta_p}. Please place dataset files in data/.", file=sys.stderr)
        sys.exit(1)

    run_pipeline(elec_p, meta_p, preds_p, b_metr_p, stat_p, roster_p, legacy_p)


if __name__ == "__main__":
    main()
