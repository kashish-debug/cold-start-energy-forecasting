"""
Full Forecasting Pipeline Runner for Model A and Model B.
Protocol Version: 1.7
Coordinates:
    - Site partitioning and candidate pool separation
    - Model A baseline diurnal shape construction & scaling
    - Model B prediction template extraction, similarity vector construction & kNN ranking
    - Prediction output export to evaluation/predictions.csv
    - Automated metrics calculation export to evaluation/metrics.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List

import numpy as np
import pandas as pd

from evaluation.evaluator import (
    COMMON_TARGET_COUNTS,
    PREDICTIONS_SCHEMA,
    evaluate_predictions,
)
from src.data.loader import (
    HISTORY_LENGTHS,
    SEASONAL_ORIGINS,
    extract_donor_window,
    extract_time_windows,
    load_metadata,
    partition_campuses,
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


def run_pipeline(
    electricity_path: Path,
    metadata_path: Path,
    predictions_output_path: Path,
    metrics_output_path: Path,
) -> None:
    """
    Executes the full forecasting pipeline across all 4 seasons and 4 history lengths.
    """
    print(f"Loading metadata from {metadata_path}...")
    meta_df = load_metadata(metadata_path)
    target_meta, donor_all_meta, donor_model_b_meta = partition_campuses(meta_df)

    print(
        f"Partitioned Campuses: {len(target_meta)} Target Buildings (Bull, Panther, Robin, Bobcat); "
        f"{len(donor_all_meta)} Model A Donors (15 sites); "
        f"{len(donor_model_b_meta)} Model B Donors with valid usage."
    )

    print(f"Loading electricity readings from {electricity_path} (hourly timestamps)...")
    meter_df = pd.read_csv(electricity_path, parse_dates=["timestamp"], index_col="timestamp")

    all_prediction_records = []

    for season, origin_str in SEASONAL_ORIGINS.items():
        origin = pd.Timestamp(origin_str)
        fc_end = origin + pd.Timedelta(hours=168)
        fc_timestamps = pd.date_range(origin, periods=168, freq="h")

        print(f"\n==========================================")
        print(f"Processing Season: {season} (Origin: {origin})")
        print(f"==========================================")

        # ---------------------------------------------------------------------
        # 1. Model A Global Diurnal Shape Construction
        # ---------------------------------------------------------------------
        print("Evaluating Model A donor pool eligibility (>=605h, 24h coverage, mean > 0)...")
        model_a_donor_profiles = []
        for _, d_row in donor_all_meta.iterrows():
            d_id = d_row["building_id"]
            if d_id not in meter_df.columns:
                continue
            d_slice = extract_donor_window(meter_df[d_id], origin)
            if len(d_slice) == 0:
                continue
            eligible, p_tilde = check_donor_eligibility_model_a(d_slice)
            if eligible and p_tilde is not None:
                model_a_donor_profiles.append(p_tilde)

        print(f"Model A Eligible Donors in D_A: {len(model_a_donor_profiles)}")
        if len(model_a_donor_profiles) == 0:
            print(f"Warning: No eligible Model A donors for {season}. Skipping Model A.", file=sys.stderr)
            global_shape = None
        else:
            global_shape = build_global_diurnal_shape(model_a_donor_profiles)

        # ---------------------------------------------------------------------
        # 2. Model B Prediction Templates & Area Filter
        # ---------------------------------------------------------------------
        print("Evaluating Model B donor pool (sqm > 0, template completeness & internal interpolation)...")
        model_b_eligible_donors = []  # tuples: (building_id, site_id, usage, sqm, norm_template)

        for _, d_row in donor_model_b_meta.iterrows():
            d_id = d_row["building_id"]
            d_site = d_row["site_id"]
            d_usage = str(d_row["primaryspaceusage"]).strip()
            d_sqm = float(d_row["sqm"])

            if d_sqm <= 0 or not np.isfinite(d_sqm):
                continue
            if d_id not in meter_df.columns:
                continue

            d_slice = extract_donor_window(meter_df[d_id], origin)
            if len(d_slice) == 0:
                continue

            norm_template = build_donor_prediction_template(d_slice)
            if norm_template is not None:
                model_b_eligible_donors.append((d_id, d_site, d_usage, d_sqm, norm_template))

        print(f"Model B Eligible Donors with valid templates: {len(model_b_eligible_donors)}")

        # ---------------------------------------------------------------------
        # 3. Forecast Generation per History Length & Target Building
        # ---------------------------------------------------------------------
        for h_days in HISTORY_LENGTHS:
            print(f"\n--- History Length: {h_days} Days ({h_days * 24} Hours) ---")

            # Pre-extract donor similarity vectors for this history length
            donor_sim_vectors = []
            for d_id, d_site, d_usage, d_sqm, template in model_b_eligible_donors:
                d_calib_slice, _ = extract_time_windows(meter_df[d_id], origin, h_days)
                vec = construct_similarity_vector(d_calib_slice, h_days)
                donor_sim_vectors.append((d_id, d_site, d_usage, d_sqm, template, vec))

            n_target_processed = 0
            n_model_a_valid = 0
            n_model_b_valid = 0

            for _, t_row in target_meta.iterrows():
                t_id = t_row["building_id"]
                t_site = t_row["site_id"]
                t_usage = str(t_row["primaryspaceusage"]).strip() if pd.notna(t_row["primaryspaceusage"]) else ""
                t_sqm = float(t_row["sqm"]) if pd.notna(t_row["sqm"]) else -1.0

                if t_id not in meter_df.columns:
                    continue

                t_series = meter_df[t_id]
                calib_slice, fc_slice = extract_time_windows(t_series, origin, h_days)

                # Ground truth forecast readings
                fc_actuals = fc_slice.to_numpy(dtype=np.float64)
                if len(fc_actuals) < 168:
                    padded_acts = np.full(168, np.nan, dtype=np.float64)
                    padded_acts[:len(fc_actuals)] = fc_actuals
                    fc_actuals = padded_acts

                n_target_processed += 1

                # 3a. Model A Forecast
                if global_shape is not None:
                    preds_a = generate_forecast_model_a(calib_slice, global_shape, fc_timestamps)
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
                                "timestamp": str(ts),
                                "actual": act,
                                "predicted": pr,
                            })

                # 3b. Model B Forecast
                if t_sqm > 0 and t_usage != "" and len(donor_sim_vectors) >= 5:
                    v_target = construct_similarity_vector(calib_slice, h_days)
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
                        preds_b = generate_forecast_model_b(calib_slice, top5_templates)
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
                                    "timestamp": str(ts),
                                    "actual": act,
                                    "predicted": pr,
                                })

            print(
                f"Completed {season} ({h_days}d): Processed {n_target_processed} target buildings; "
                f"Valid Model A: {n_model_a_valid}, Valid Model B: {n_model_b_valid}"
            )

    # -------------------------------------------------------------------------
    # 4. Export Predictions and Compute Metrics
    # -------------------------------------------------------------------------
    preds_df = pd.DataFrame(all_prediction_records, columns=PREDICTIONS_SCHEMA)
    predictions_output_path.parent.mkdir(parents=True, exist_ok=True)
    preds_df.to_csv(predictions_output_path, index=False)
    print(f"\nSuccessfully wrote {len(preds_df)} prediction records to {predictions_output_path}.")

    print("Running Member 2 Evaluation Engine...")
    metrics_df = evaluate_predictions(preds_df)
    metrics_output_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_df.to_csv(metrics_output_path, index=False)
    print(f"Successfully generated metrics summary in {metrics_output_path} ({len(metrics_df)} conditions).")


def main():
    parser = argparse.ArgumentParser(description="End-to-End Forecasting & Evaluation Pipeline (Protocol V1.7)")
    parser.add_argument("--electricity", type=str, default="data/electricity_cleaned.csv", help="Path to electricity_cleaned.csv")
    parser.add_argument("--metadata", type=str, default="data/metadata.csv", help="Path to metadata.csv")
    parser.add_argument("--predictions", type=str, default="evaluation/predictions.csv", help="Path to output predictions.csv")
    parser.add_argument("--metrics", type=str, default="evaluation/metrics.csv", help="Path to output metrics.csv")
    args = parser.parse_args()

    elec_p = Path(args.electricity)
    meta_p = Path(args.metadata)
    preds_p = Path(args.predictions)
    metrics_p = Path(args.metrics)

    if not elec_p.exists() or not meta_p.exists():
        print(f"Error: Dataset files not found at {elec_p} or {meta_p}. Please place dataset files in data/.", file=sys.stderr)
        sys.exit(1)

    run_pipeline(elec_p, meta_p, preds_p, metrics_p)


if __name__ == "__main__":
    main()
