"""
Model B: Similarity-Based Historical Donor Transfer (kNN, k=5).
Protocol Version: 1.7 (Section 6)
Pure NumPy & standard-library datetime implementation.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional, Tuple

import numpy as np


# -----------------------------------------------------------------------------
# 1. Prediction Template Construction (Section 6.1)
# -----------------------------------------------------------------------------
def build_donor_prediction_template(
    donor_timestamps: List[datetime],
    donor_readings: np.ndarray,
) -> Optional[np.ndarray]:
    """
    Protocol Section 6.1:
    Constructs a 168-element weekday-hour prediction template:
        k = 24 * d + h, d in {0..6} (Mon..Sun), h in {0..23}.
    Rules:
        - >= 605/672 valid readings in W_donor = [T0 - 672h, T0).
        - Linear interpolation permitted ONLY for internal gaps of 1 or 2 consecutive missing bins.
        - Strict neighbor requirement: bounding bins must be valid.
        - NO extrapolation at sequence edges (k=0 or k=167 cannot be interpolated).
        - Linear sequence ONLY (NO circular wrapping Sunday -> Monday).
        - All 168 completed values must be finite and weekly mean mu_template > 0.
    Returns:
        norm_template: 168-element unit-mean normalized template, or None if disqualified.
    """
    valid_mask = np.isfinite(donor_readings) & (donor_readings >= 0)
    if np.sum(valid_mask) < 605:
        return None

    # Weekday 0=Monday, ..., 6=Sunday
    weekdays = np.array([dt.weekday() for dt in donor_timestamps], dtype=np.int32)
    hours = np.array([dt.hour for dt in donor_timestamps], dtype=np.int32)
    bins = 24 * weekdays + hours

    template = np.full(168, np.nan, dtype=np.float64)

    for k in range(168):
        mask_k = (bins == k) & valid_mask
        if np.any(mask_k):
            template[k] = np.mean(donor_readings[mask_k])

    # Check edge slots (k=0 and k=167) - extrapolation strictly prohibited
    if np.isnan(template[0]) or np.isnan(template[167]):
        return None

    # Internal gap interpolation (max 2 consecutive missing bins)
    k = 1
    while k < 167:
        if np.isnan(template[k]):
            gap_start = k
            while k < 167 and np.isnan(template[k]):
                k += 1
            gap_len = k - gap_start

            if gap_len > 2:
                # Gap too large
                return None

            # Bounding neighbors
            left_val = template[gap_start - 1]
            right_val = template[k]
            if np.isnan(left_val) or np.isnan(right_val):
                return None

            # Linear interpolation
            for offset in range(gap_len):
                interp_idx = gap_start + offset
                weight = (offset + 1) / (gap_len + 1)
                template[interp_idx] = left_val + weight * (right_val - left_val)
        else:
            k += 1

    # Verify all 168 slots are finite
    if not np.all(np.isfinite(template)):
        return None

    mu_template = float(np.mean(template))
    if not np.isfinite(mu_template) or mu_template <= 0:
        return None

    # Unit-mean normalization
    return template / mu_template


# -----------------------------------------------------------------------------
# 2. Similarity Vector Construction (Section 6.2)
# -----------------------------------------------------------------------------
def construct_similarity_vector(
    readings: np.ndarray,
    history_days: int,
) -> np.ndarray:
    """
    Protocol Section 6.2:
    Builds similarity vector v(H) for calibration length H:
        - 24h: Sunday readings (dim=24)
        - 72h: Fri-Sun readings (dim=72)
        - 168h: Mon-Sun readings (dim=168)
        - 336h: Two-week weekday-hour folding into 168 dimensions:
                v[24*d + h] = (y[t1] + y[t2]) / 2 if both valid, else NaN.
                NO single-week fallback.
    Missing values preserved as NaN (NO interpolation).
    """
    v = readings

    if history_days in (1, 3, 7):
        expected_len = 24 * history_days
        vec = np.full(expected_len, np.nan, dtype=np.float64)
        n = min(len(v), expected_len)
        vec[:n] = np.where(np.isfinite(v[:n]) & (v[:n] >= 0), v[:n], np.nan)
        return vec

    elif history_days == 14:
        # Two-week folding: Week 1 [T0-336, T0-168), Week 2 [T0-168, T0)
        vec = np.full(168, np.nan, dtype=np.float64)
        if len(v) < 336:
            return vec

        w1 = v[:168]
        w2 = v[168:336]
        valid_both = np.isfinite(w1) & (w1 >= 0) & np.isfinite(w2) & (w2 >= 0)
        vec[valid_both] = (w1[valid_both] + w2[valid_both]) / 2.0
        return vec

    else:
        raise ValueError(f"Unsupported history_days: {history_days}")


# -----------------------------------------------------------------------------
# 3. Distance Computation (Section 6.4)
# -----------------------------------------------------------------------------
def compute_pairwise_distance(
    v_target: np.ndarray,
    target_usage: str,
    target_sqm: float,
    v_donor: np.ndarray,
    donor_usage: str,
    donor_sqm: float,
) -> Optional[float]:
    """
    Protocol Section 6.4:
    Three-component distance formulation:
        d_usage = I(usage_target != usage_donor) in {0.0, 1.0} (weight 0.50)
        d_area  = min(1.0, |ln(sqm_target) - ln(sqm_donor)| / ln(10)) (weight 0.25)
        d_shape = (1 - r) / 2 if var > 0 else 1.0 (weight 0.25)
    Gate:
        Pairwise overlap: ||Omega|| >= 0.50 * dim(v(H)).
    Returns:
        D(b, d): float in [0.0, 1.0], or None if gate fails or non-finite.
    """
    if target_sqm <= 0 or donor_sqm <= 0 or not np.isfinite(target_sqm) or not np.isfinite(donor_sqm):
        return None

    dim_l = len(v_target)
    mask = np.isfinite(v_target) & np.isfinite(v_donor)
    n_overlap = int(np.sum(mask))

    # 50% Pairwise Overlap Gate
    if n_overlap < 0.50 * dim_l:
        return None

    # Usage distance
    d_usage = 0.0 if target_usage == donor_usage else 1.0

    # Floor area distance
    log_ratio = abs(np.log(target_sqm) - np.log(donor_sqm))
    d_area = min(1.0, log_ratio / np.log(10.0))

    # Shape distance (Pearson correlation)
    t_v = v_target[mask]
    d_v = v_donor[mask]

    var_t = float(np.var(t_v))
    var_d = float(np.var(d_v))

    if var_t == 0.0 or var_d == 0.0:
        d_shape = 1.0  # Zero variance penalty
    else:
        std_t = np.sqrt(var_t)
        std_d = np.sqrt(var_d)
        cov = float(np.mean((t_v - np.mean(t_v)) * (d_v - np.mean(d_v))))
        r = cov / (std_t * std_d)
        r = float(np.clip(r, -1.0, 1.0))
        d_shape = (1.0 - r) / 2.0

    comp_dist = 0.50 * d_usage + 0.25 * d_area + 0.25 * d_shape

    if not np.isfinite(comp_dist) or comp_dist < 0.0 or comp_dist > 1.0:
        return None

    return comp_dist


# -----------------------------------------------------------------------------
# 4. Deterministic Top-5 Selection and Forecast Synthesis (Section 6.5 & 6.6)
# -----------------------------------------------------------------------------
def select_top5_donors(
    candidate_scores: List[Tuple[float, int, str, np.ndarray]],
) -> Optional[List[np.ndarray]]:
    """
    Protocol Section 6.5 & 6.6:
    Deterministic tie-breaking (Option B) using strict IEEE 754 64-bit float total order:
        Sort Key = (distance, usage_mismatch_int, building_id)
    Fewer-than-five rule:
        If fewer than 5 eligible donors survive, reject forecast (returns None).
    """
    if len(candidate_scores) < 5:
        return None

    # Sort ascending
    candidate_scores.sort(key=lambda x: (x[0], x[1], x[2]))
    top5 = candidate_scores[:5]
    return [item[3] for item in top5]


def generate_forecast_model_b(
    calib_readings: np.ndarray,
    top5_templates: List[np.ndarray],
) -> Optional[np.ndarray]:
    """
    Protocol Section 6.6:
    Ensemble template averaging across top-5 donors, scaled by target calibration mean.
    """
    if len(top5_templates) != 5:
        return None

    calib_valid = calib_readings[np.isfinite(calib_readings) & (calib_readings >= 0)]
    if len(calib_valid) == 0:
        return None

    mu_target = float(np.mean(calib_valid))
    if not np.isfinite(mu_target) or mu_target <= 0:
        return None

    ensemble_template = np.mean(np.stack(top5_templates, axis=0), axis=0)
    return mu_target * ensemble_template
