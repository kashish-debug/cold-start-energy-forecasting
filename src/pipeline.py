"""
Full Forecasting Pipeline Runner for Model A and Model B.
Protocol Version: 1.7
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List

import numpy as np

# Ensure project root is available when running this file directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.evaluator import (
    PREDICTIONS_SCHEMA,
    evaluate_records,
    write_metrics_csv,
)

from src.data.loader import (
    HISTORY_LENGTHS,
    SEASONAL_ORIGINS,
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


HORIZON_HOURS = 168


def read_meter_ids(electricity_path: Path) -> set:
    """Read building IDs from the electricity CSV header."""
    with open(electricity_path, "r", newline="", encoding="utf-8-sig") as f:
        header = next(csv.reader(f), None)

    if not header or header[0].strip().lower() != "timestamp":
        raise ValueError("Electricity CSV must start with a timestamp column.")

    meter_ids = [x.strip() for x in header[1:]]

    if any(not x for x in meter_ids):
        raise ValueError("Electricity CSV contains blank meter IDs.")

    if len(meter_ids) != len(set(meter_ids)):
        raise ValueError("Electricity CSV contains duplicate meter IDs.")

    return set(meter_ids)


def validate_predictions(predictions, model_name: str) -> np.ndarray:
    """Return exactly 168 predictions; preserve NaN, reject infinity."""
    if predictions is None:
        return np.full(HORIZON_HOURS, np.nan, dtype=float)

    values = np.asarray(predictions, dtype=float)

    if values.shape != (HORIZON_HOURS,):
        raise ValueError(
            f"{model_name} returned shape {values.shape}; "
            f"expected ({HORIZON_HOURS},)."
        )

    if np.isinf(values).any():
        raise ValueError(f"{model_name} returned infinite predictions.")

    return values


def append_prediction_rows(
    output: List[Dict],
    season: str,
    origin_str: str,
    building_id: str,
    site_id: str,
    history_days: int,
    model_name: str,
    timestamps,
    actuals,
    predictions,
) -> None:
    """Append all 168 hourly records, including unavailable predictions."""
    predictions = validate_predictions(predictions, model_name)

    actuals = np.asarray(actuals, dtype=float)

    if actuals.shape != (HORIZON_HOURS,):
        raise ValueError(
            f"Actual series for {building_id} has shape {actuals.shape}; "
            f"expected ({HORIZON_HOURS},)."
        )

    if len(timestamps) != HORIZON_HOURS:
        raise ValueError("Forecast timestamp count is not 168.")

    if np.isinf(actuals).any():
        raise ValueError(f"Infinite actual values found for {building_id}.")

    for ts, actual, predicted in zip(timestamps, actuals, predictions):
        output.append({
            "season": season,
            "forecast_start": origin_str,
            "building_id": building_id,
            "site_id": site_id,
            "history_days": history_days,
            "model": model_name,
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "actual": float(actual),
            "predicted": float(predicted),
        })


def run_pipeline(
    electricity_path: Path,
    metadata_path: Path,
    predictions_output_path: Path,
    metrics_output_path: Path,
) -> None:

    print("Reading available electricity meter IDs...")
    available_ids = read_meter_ids(electricity_path)
    print(f"Available electricity meters: {len(available_ids)}")

    print(f"Loading metadata from {metadata_path}...")
    meta_records = load_metadata_records(metadata_path)

    target_meta, donor_all_meta, donor_model_b_meta = (
        partition_metadata_records(
            meta_records,
            available_building_ids=available_ids,
        )
    )

    target_ids = {r["building_id"] for r in target_meta}
    donor_all_ids = {r["building_id"] for r in donor_all_meta}
    needed_ids = target_ids.union(donor_all_ids)

    print(
        f"Targets: {len(target_meta)} | "
        f"Model A donor candidates: {len(donor_all_meta)} | "
        f"Model B donor candidates: {len(donor_model_b_meta)}"
    )

    if len(target_meta) != 315:
        raise ValueError(
            f"Expected 315 matched target buildings; found {len(target_meta)}."
        )

    print(f"Loading electricity readings from {electricity_path}...")
    meter_data = load_meter_series_dict(
        electricity_path,
        building_ids=needed_ids,
    )

    missing_targets = target_ids.difference(meter_data)
    if missing_targets:
        raise ValueError(
            f"{len(missing_targets)} target meters missing after loading."
        )

    all_prediction_records: List[Dict] = []

    for season, origin_str in SEASONAL_ORIGINS.items():

        origin_dt = datetime.strptime(origin_str, "%Y-%m-%d %H:%M:%S")
        donor_start_dt = origin_dt - timedelta(hours=672)
        forecast_end_dt = origin_dt + timedelta(hours=HORIZON_HOURS)

        forecast_timestamps = [
            origin_dt + timedelta(hours=i)
            for i in range(HORIZON_HOURS)
        ]

        print(f"\n===== {season}: {origin_str} =====")

        # Model A donor profiles
        model_a_profiles = []

        for donor in donor_all_meta:
            donor_id = donor["building_id"]

            donor_ts, donor_values = slice_series(
                meter_data[donor_id],
                donor_start_dt,
                origin_dt,
            )

            eligible, profile = check_donor_eligibility_model_a(
                donor_ts,
                donor_values,
            )

            if eligible and profile is not None:
                model_a_profiles.append(profile)

        global_shape = (
            build_global_diurnal_shape(model_a_profiles)
            if model_a_profiles
            else None
        )

        print(f"Model A eligible donors: {len(model_a_profiles)}")

        # Model B donor templates
        model_b_donors = []

        for donor in donor_model_b_meta:
            donor_id = donor["building_id"]
            donor_usage = donor["primaryspaceusage"]
            donor_sqm = donor["sqm"]

            if not np.isfinite(donor_sqm) or donor_sqm <= 0:
                continue

            donor_ts, donor_values = slice_series(
                meter_data[donor_id],
                donor_start_dt,
                origin_dt,
            )

            template = build_donor_prediction_template(
                donor_ts,
                donor_values,
            )

            if template is not None:
                model_b_donors.append((
                    donor_id,
                    donor_usage,
                    donor_sqm,
                    template,
                ))

        print(f"Model B eligible donor templates: {len(model_b_donors)}")

        for history_days in HISTORY_LENGTHS:

            print(f"Processing history: {history_days} days")

            calibration_start = origin_dt - timedelta(
                hours=24 * history_days
            )

            donor_vectors = []

            for donor_id, usage, sqm, template in model_b_donors:

                _, calibration_values = slice_series(
                    meter_data[donor_id],
                    calibration_start,
                    origin_dt,
                )

                vector = construct_similarity_vector(
                    calibration_values,
                    history_days,
                )

                donor_vectors.append((
                    donor_id,
                    usage,
                    sqm,
                    template,
                    vector,
                ))

            valid_a = 0
            valid_b = 0

            for target in target_meta:

                target_id = target["building_id"]
                target_site = target["site_id"]
                target_usage = target["primaryspaceusage"]
                target_sqm = target["sqm"]

                target_data = meter_data[target_id]

                _, calibration_values = slice_series(
                    target_data,
                    calibration_start,
                    origin_dt,
                )

                _, actuals = slice_series(
                    target_data,
                    origin_dt,
                    forecast_end_dt,
                )

                # Both models use the exact same actuals and timestamps.
                # Unavailable forecasts are represented by 168 NaNs.

                predictions_a = None

                if global_shape is not None:
                    predictions_a = generate_forecast_model_a(
                        calibration_values,
                        global_shape,
                        forecast_timestamps,
                    )

                if predictions_a is not None:
                    valid_a += 1

                append_prediction_rows(
                    all_prediction_records,
                    season,
                    origin_str,
                    target_id,
                    target_site,
                    history_days,
                    "Model A",
                    forecast_timestamps,
                    actuals,
                    predictions_a,
                )

                # Model B
                predictions_b = None

                if (
                    target_sqm > 0
                    and np.isfinite(target_sqm)
                    and target_usage
                    and len(donor_vectors) >= 5
                ):

                    target_vector = construct_similarity_vector(
                        calibration_values,
                        history_days,
                    )

                    candidate_scores = []

                    for (
                        donor_id,
                        donor_usage,
                        donor_sqm,
                        template,
                        donor_vector,
                    ) in donor_vectors:

                        distance = compute_pairwise_distance(
                            v_target=target_vector,
                            target_usage=target_usage,
                            target_sqm=target_sqm,
                            v_donor=donor_vector,
                            donor_usage=donor_usage,
                            donor_sqm=donor_sqm,
                        )

                        if distance is not None:
                            usage_mismatch = (
                                0 if target_usage == donor_usage else 1
                            )

                            candidate_scores.append((
                                distance,
                                usage_mismatch,
                                donor_id,
                                template,
                            ))

                    top5 = select_top5_donors(candidate_scores)

                    if top5 is not None:
                        predictions_b = generate_forecast_model_b(
                            calibration_values,
                            top5,
                        )

                if predictions_b is not None:
                    valid_b += 1

                append_prediction_rows(
                    all_prediction_records,
                    season,
                    origin_str,
                    target_id,
                    target_site,
                    history_days,
                    "Model B",
                    forecast_timestamps,
                    actuals,
                    predictions_b,
                )

            print(
                f"{season}, {history_days}d: "
                f"{len(target_meta)} targets; "
                f"valid Model A={valid_a}; "
                f"valid Model B={valid_b}"
            )

    expected_rows = (
        len(target_meta)
        * len(SEASONAL_ORIGINS)
        * len(HISTORY_LENGTHS)
        * 2
        * HORIZON_HOURS
    )

    if len(all_prediction_records) != expected_rows:
        raise ValueError(
            f"Output row count mismatch: "
            f"{len(all_prediction_records)} != {expected_rows}"
        )

    print(f"\nValidated prediction rows: {len(all_prediction_records)}")

    predictions_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        predictions_output_path,
        "w",
        newline="",
        encoding="utf-8",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=PREDICTIONS_SCHEMA,
        )

        writer.writeheader()
        writer.writerows(all_prediction_records)

    print(f"Predictions written to {predictions_output_path}")

    print("Running evaluation...")
    metrics_rows = evaluate_records(all_prediction_records)

    write_metrics_csv(
        metrics_rows,
        metrics_output_path,
    )

    print(
        f"Metrics written to {metrics_output_path}; "
        f"{len(metrics_rows)} conditions."
    )


def main():

    parser = argparse.ArgumentParser(
        description="Cold-Start Energy Forecasting Pipeline"
    )

    parser.add_argument(
        "--electricity",
        default="data/full/electricity_cleaned.csv",
    )

    parser.add_argument(
        "--metadata",
        default="data/full/metadata.csv",
    )

    parser.add_argument(
        "--predictions",
        default="evaluation/predictions.csv",
    )

    parser.add_argument(
        "--metrics",
        default="evaluation/metrics.csv",
    )

    args = parser.parse_args()

    electricity_path = Path(args.electricity)
    metadata_path = Path(args.metadata)

    if not electricity_path.exists():
        print(f"Electricity file not found: {electricity_path}", file=sys.stderr)
        sys.exit(1)

    if not metadata_path.exists():
        print(f"Metadata file not found: {metadata_path}", file=sys.stderr)
        sys.exit(1)

    run_pipeline(
        electricity_path,
        metadata_path,
        Path(args.predictions),
        Path(args.metrics),
    )


if __name__ == "__main__":
    main()

