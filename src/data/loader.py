"""
Data Loading, Metadata Validation, and Campus Partitioning Module.
Protocol Version: 1.8 compatibility preparation.

Preserves permitted missing observations as NaN and rejects malformed
or infinite electricity values.
"""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Union

import numpy as np

TARGET_SITES: Set[str] = {"Bull", "Panther", "Robin", "Bobcat"}

DONOR_SITES: Set[str] = {
    "Bear", "Cockatoo", "Crow", "Eagle", "Fox", "Gator", "Hog",
    "Lamb", "Moose", "Mouse", "Peacock", "Rat", "Shrew", "Swan", "Wolf"
}

SEASONAL_ORIGINS: Dict[str, str] = {
    "Summer 2016": "2016-07-18 00:00:00",
    "Autumn 2016": "2016-10-17 00:00:00",
    "Winter 2017": "2017-01-16 00:00:00",
    "Spring 2017": "2017-04-17 00:00:00",
}

HISTORY_LENGTHS: List[int] = [1, 3, 7, 14]


def is_valid_usage_string(val: object) -> bool:
    if val is None:
        return False
    value = str(val).strip()
    return bool(value) and value.lower() not in {"nan", "none"}


def load_metadata_records(metadata_path: Union[str, Path]) -> List[Dict]:
    records: List[Dict] = []
    seen_ids: Set[str] = set()

    with open(metadata_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        required = {"building_id", "site_id", "primaryspaceusage", "sqm"}
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError(
                f"Metadata is missing required columns: "
                f"{sorted(required - set(reader.fieldnames or []))}"
            )

        for line_number, row in enumerate(reader, start=2):
            b_id = (row.get("building_id") or "").strip()
            site_id = (row.get("site_id") or "").strip()

            if not b_id or not site_id:
                raise ValueError(
                    f"Missing building_id or site_id at metadata line {line_number}"
                )

            if b_id in seen_ids:
                raise ValueError(f"Duplicate metadata building_id: {b_id}")

            seen_ids.add(b_id)

            usage = (row.get("primaryspaceusage") or "").strip()

            try:
                sqm = float(row.get("sqm", -1))
            except (ValueError, TypeError):
                sqm = -1.0

            records.append({
                "building_id": b_id,
                "site_id": site_id,
                "primaryspaceusage": usage,
                "sqm": sqm,
            })

    return records


def partition_metadata_records(
    meta_records: List[Dict],
    available_building_ids: Optional[Set[str]] = None,
) -> Tuple[List[Dict], List[Dict], List[Dict]]:
    """
    Partition metadata into targets, Model A donors and Model B donors.

    If available_building_ids is provided, only buildings with electricity
    meter columns are retained.
    """
    if available_building_ids is not None:
        records = [
            r for r in meta_records
            if r["building_id"] in available_building_ids
        ]
    else:
        records = meta_records

    target_buildings = [
        r for r in records if r["site_id"] in TARGET_SITES
    ]

    donor_all = [
        r for r in records if r["site_id"] in DONOR_SITES
    ]

    donor_model_b = [
        r for r in donor_all
        if is_valid_usage_string(r["primaryspaceusage"])
    ]

    return target_buildings, donor_all, donor_model_b


def load_meter_series_dict(
    electricity_path: Union[str, Path],
    building_ids: Optional[Set[str]] = None,
) -> Dict[str, Dict[datetime, float]]:
    """
    Load electricity readings.

    Empty cells and explicit NaN are permitted missing observations.
    Malformed numeric values, infinities, duplicate timestamps,
    duplicate meter headers and malformed CSV rows are rejected.
    """
    data: Dict[str, Dict[datetime, float]] = {}

    with open(electricity_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)

        try:
            header = next(reader)
        except StopIteration:
            raise ValueError("Electricity CSV is empty")

        if not header or header[0].strip() != "timestamp":
            raise ValueError("First electricity CSV column must be timestamp")

        meter_names = [name.strip() for name in header[1:]]

        if any(not name for name in meter_names):
            raise ValueError("Electricity CSV contains an empty meter header")

        if len(meter_names) != len(set(meter_names)):
            raise ValueError("Electricity CSV contains duplicate meter headers")

        indices_to_load = []

        for index, name in enumerate(meter_names, start=1):
            if building_ids is None or name in building_ids:
                indices_to_load.append((index, name))
                data[name] = {}

        seen_timestamps: Set[datetime] = set()

        for line_number, row in enumerate(reader, start=2):
            if len(row) != len(header):
                raise ValueError(
                    f"Electricity CSV line {line_number}: expected "
                    f"{len(header)} columns, found {len(row)}"
                )

            ts_str = row[0].strip()

            try:
                dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
            except ValueError as exc:
                raise ValueError(
                    f"Invalid timestamp at electricity CSV line {line_number}: "
                    f"{ts_str!r}"
                ) from exc

            if dt in seen_timestamps:
                raise ValueError(f"Duplicate electricity timestamp: {ts_str}")

            seen_timestamps.add(dt)

            for col_idx, b_name in indices_to_load:
                val_str = row[col_idx].strip()

                if val_str == "" or val_str.lower() in {"nan", "+nan", "-nan"}:
                    val = np.nan
                else:
                    try:
                        val = float(val_str)
                    except ValueError as exc:
                        raise ValueError(
                            f"Malformed electricity value at line {line_number}, "
                            f"meter {b_name}: {val_str!r}"
                        ) from exc

                    if not np.isfinite(val):
                        raise ValueError(
                            f"Infinite electricity value at line {line_number}, "
                            f"meter {b_name}: {val_str!r}"
                        )

                data[b_name][dt] = val

    return data


def slice_series(
    b_dict: Dict[datetime, float],
    start_dt: datetime,
    end_dt: datetime,
) -> Tuple[List[datetime], np.ndarray]:
    """Extract hourly window [start_dt, end_dt), preserving missing values."""
    if end_dt < start_dt:
        raise ValueError("end_dt must not be earlier than start_dt")

    cur = start_dt
    timestamps: List[datetime] = []
    values: List[float] = []
    step = timedelta(hours=1)

    while cur < end_dt:
        timestamps.append(cur)
        values.append(b_dict.get(cur, np.nan))
        cur += step

    return timestamps, np.asarray(values, dtype=np.float64)
