"""
Data Loading, Metadata Validation, and Campus Partitioning Module.
Protocol Version: 1.7
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Set, Tuple

import numpy as np
import pandas as pd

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
    A usage value is declared invalid if it is missing (NaN), an empty string '',
    or contains only whitespace (s.strip() == '').
    """
    if pd.isna(val) or val is None:
        return False
    s = str(val).strip()
    return len(s) > 0


def load_metadata(metadata_path: Path) -> pd.DataFrame:
    """
    Loads metadata.csv and parses building records.
    Validates presence of building_id, site_id, primaryspaceusage, and sqm.
    """
    df = pd.read_csv(metadata_path)
    required = ["building_id", "site_id", "primaryspaceusage", "sqm"]
    for col in required:
        if col not in df.columns:
            raise ValueError(f"metadata.csv missing required column: {col}")
    return df


def partition_campuses(
    metadata_df: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Strict site-level partition into:
        1. Target buildings (Bull, Panther, Robin, Bobcat - 315 buildings total)
        2. Model A candidate donor pool (all 15 donor sites - 1,263 buildings)
        3. Model B candidate donor pool (15 donor sites with valid usage - 1,244 buildings)
    """
    target_df = metadata_df[metadata_df["site_id"].isin(TARGET_SITES)].copy()
    donor_all_df = metadata_df[metadata_df["site_id"].isin(DONOR_SITES)].copy()

    # Model B initial candidate pool: valid non-whitespace usage string
    valid_usage_mask = donor_all_df["primaryspaceusage"].apply(is_valid_usage_string)
    donor_model_b_df = donor_all_df[valid_usage_mask].copy()

    return target_df, donor_all_df, donor_model_b_df


def extract_time_windows(
    meter_series: pd.Series,
    origin_timestamp: pd.Timestamp,
    history_days: int,
) -> Tuple[pd.Series, pd.Series]:
    """
    Extracts the calibration window [T0 - H, T0) and forecast window [T0, T0 + 168h)
    using raw native timestamps without time shifts.
    """
    calib_start = origin_timestamp - pd.Timedelta(hours=24 * history_days)
    fc_end = origin_timestamp + pd.Timedelta(hours=168)

    calib_slice = meter_series.loc[calib_start:origin_timestamp]
    if len(calib_slice) > 0 and calib_slice.index[-1] == origin_timestamp:
        calib_slice = calib_slice.iloc[:-1]

    fc_slice = meter_series.loc[origin_timestamp:fc_end]
    if len(fc_slice) > 0 and fc_slice.index[-1] == fc_end:
        fc_slice = fc_slice.iloc[:-1]

    return calib_slice, fc_slice


def extract_donor_window(
    meter_series: pd.Series,
    origin_timestamp: pd.Timestamp,
) -> pd.Series:
    """
    Protocol Section 3.4 & 6.1:
    Extracts 4-week donor window W_donor = [T0 - 672h, T0) (672 hours).
    Strict temporal boundary: readings at or after T0 are inaccessible.
    """
    donor_start = origin_timestamp - pd.Timedelta(hours=672)
    slice_data = meter_series.loc[donor_start:origin_timestamp]
    if len(slice_data) > 0 and slice_data.index[-1] == origin_timestamp:
        slice_data = slice_data.iloc[:-1]
    return slice_data
