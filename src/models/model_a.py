"""
Model A: Global-Average Daily-Profile Baseline.
Protocol Version: 1.7 (Section 5)
Pure NumPy & standard-library datetime implementation.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional, Tuple

import numpy as np


def check_donor_eligibility_model_a(
    donor_timestamps: List[datetime],
    donor_readings: np.ndarray,
) -> Tuple[bool, Optional[np.ndarray]]:
    """
    Protocol Section 5.1:
    A donor building d is eligible for Model A at origin T0 iff:
        1. Possesses >= 605/672 valid readings in [T0 - 672h, T0) (>= 90.02%).
        2. Diurnal hourly coverage: |K_{d, h}| >= 1 for all h in {0, ..., 23}.
        3. Finite and strictly positive overall diurnal profile mean mu_d > 0.
    Returns:
        is_eligible: bool
        norm_profile: 24-element unit-mean profile, or None if ineligible.
    """
    valid_mask = np.isfinite(donor_readings) & (donor_readings >= 0)
    if np.sum(valid_mask) < 605:
        return False, None

    hours = np.array([dt.hour for dt in donor_timestamps], dtype=np.int32)
    p_bar = np.empty(24, dtype=np.float64)

    for h in range(24):
        h_mask = (hours == h) & valid_mask
        n_obs = np.sum(h_mask)
        if n_obs < 1:
            return False, None
        p_bar[h] = np.mean(donor_readings[h_mask])

    mu_d = float(np.mean(p_bar))
    if not np.isfinite(mu_d) or mu_d <= 0:
        return False, None

    # Individual donor normalization to unit mean (Section 5.2)
    p_tilde = p_bar / mu_d
    return True, p_tilde


def build_global_diurnal_shape(
    eligible_donor_profiles: List[np.ndarray],
) -> np.ndarray:
    """
    Protocol Section 5.2:
    Averages unit-mean normalized diurnal profiles across all eligible donors d in D_A.
    Returns:
        P_global: 24-element array.
    """
    if len(eligible_donor_profiles) == 0:
        raise ValueError("No eligible donors survived filtering for Model A.")
    stacked = np.stack(eligible_donor_profiles, axis=0)
    return np.mean(stacked, axis=0)


def generate_forecast_model_a(
    calib_readings: np.ndarray,
    global_diurnal_shape: np.ndarray,
    forecast_timestamps: List[datetime],
) -> Optional[np.ndarray]:
    """
    Protocol Section 5.2:
    Scales global diurnal shape by target calibration mean mu_target,b(H).
    If mu_target,b(H) <= 0 or non-finite, Model A cannot forecast (returns None).
    """
    calib_valid = calib_readings[np.isfinite(calib_readings) & (calib_readings >= 0)]
    if len(calib_valid) == 0:
        return None

    mu_target = float(np.mean(calib_valid))
    if not np.isfinite(mu_target) or mu_target <= 0:
        return None

    forecast_hours = np.array([dt.hour for dt in forecast_timestamps], dtype=np.int32)
    preds = mu_target * global_diurnal_shape[forecast_hours]
    return preds
