"""
Data Loading, Metadata Validation, and Campus Partitioning Module.
Protocol Version: 1.7

Supports both pandas DataFrame and standard library Dict/NumPy representations.
"""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Union

import numpy as np

# -----------------------------------------------------------------------------
# Approved Protocol Constants
# -----------------------------------------------------------------------------
TARGET_SITES: Set[str] = {"Bull", "Panther", "Robin", "Bobcat"}

DONOR_SITES: Set[str] = {
    "Bear", "Cockatoo", "Crow", "Eagle", "Fox", "Gator", "Hog",
    "Lamb", "Moose", "Peacock", "Rat", "Shrew", "Swan", "Tiger", "Wolf"
}

SEASONAL_ORIGINS: Dict[str, str] = {
    "Summer 2016": "2016-07-18 00:00:00",
    "Autumn 2016": "2016-10-17 00:00:00",
    "Winter 2017": "2017-01-16 00:00:00",
    "Spring 2017": "2017-04-17 00:00:00",
}

HISTORY_LENGTHS: List[int] = [1, 3, 7, 14]


def is_valid_usage_string(val: object) -> bool:
    """
    Protocol Section 3.3: Usage Metadata Validation Standard.
    A usage value is declared invalid if it is missing (NaN/None), an empty string '',
    or contains only whitespace (s.strip() == '').
    """
    if val is None:
        return False
    s = str(val).strip()
    return len(s) > 0 and s.lower() != "nan"


def load_metadata_records(metadata_path: Union[str, Path]) -> List[Dict]:
    """
    Loads metadata.csv using standard library csv.DictReader.
    Returns list of dicts: building_id, site_id, primaryspaceusage, sqm.
    """
    records = []
    with open(metadata_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            b_id = row["building_id"].strip()
            site_id = row["site_id"].strip()
            usage = row.get("primaryspaceusage", "").strip()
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
) -> Tuple[List[Dict], List[Dict], List[Dict]]:
    """
    Strict site-level partition into:
        1. Target buildings (Bull, Panther, Robin, Bobcat)
        2. Model A candidate donor pool (all 15 donor sites)
        3. Model B candidate donor pool (15 donor sites with valid usage string)
    """
    target_buildings = [r for r in meta_records if r["site_id"] in TARGET_SITES]
    donor_all = [r for r in meta_records if r["site_id"] in DONOR_SITES]
    donor_model_b = [r for r in donor_all if is_valid_usage_string(r["primaryspaceusage"])]

    return target_buildings, donor_all, donor_model_b


def load_meter_series_dict(
    electricity_path: Union[str, Path],
    building_ids: Optional[Set[str]] = None,
) -> Dict[str, Dict[datetime, float]]:
    """
    Loads electricity CSV into a dictionary: building_id -> {datetime: value}.
    Uses standard library csv module for memory efficiency and zero DLL dependency.
    """
    data: Dict[str, Dict[datetime, float]] = {}
    with open(electricity_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        # header format: timestamp, building_1, building_2, ...
        b_cols = header[1:]
        indices_to_load = []
        for i, col in enumerate(b_cols):
            b_name = col.strip()
            if building_ids is None or b_name in building_ids:
                indices_to_load.append((i + 1, b_name))
                data[b_name] = {}

        for row in reader:
            if not row:
                continue
            ts_str = row[0].strip()
            # ISO timestamp: YYYY-MM-DD HH:MM:SS
            try:
                dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue

            for col_idx, b_name in indices_to_load:
                val_str = row[col_idx].strip()
                if val_str == "" or val_str.lower() == "nan":
                    val = np.nan
                else:
                    try:
                        val = float(val_str)
                    except ValueError:
                        val = np.nan
                data[b_name][dt] = val

    return data


def slice_series(
    b_dict: Dict[datetime, float],
    start_dt: datetime,
    end_dt: datetime,
) -> Tuple[List[datetime], np.ndarray]:
    """
    Extracts hourly window [start_dt, end_dt) (end_dt is exclusive).
    Returns (timestamps, values_array).
    """
    cur = start_dt
    timestamps = []
    values = []
    step = timedelta(hours=1)

    while cur < end_dt:
        timestamps.append(cur)
        val = b_dict.get(cur, np.nan)
        values.append(val)
        cur += step

    return timestamps, np.array(values, dtype=np.float64)
