"""
Evaluation Pipeline Module for Cold-Start Energy Forecasting.
Protocol Version: 1.8 (Section 8.3, 8.4, 8.5, 8.6)
Owner: Member 2 (Evaluation, Verification, Dashboard, and Documentation)

Features dual backend: uses pandas if functional, with seamless standard-library
csv fallback to guarantee execution even in restrictive Windows environments.
"""

from __future__ import annotations

import argparse
import csv
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
from scipy import stats

try:
    import pandas as pd
except ImportError:
    pd = None

# -----------------------------------------------------------------------------
# Approved Constants per Protocol V1.8
# -----------------------------------------------------------------------------
SEASONS: List[str] = ["Summer 2016", "Autumn 2016", "Winter 2017", "Spring 2017"]
SEASON_MAP: Dict[str, str] = {
    "Summer 2016": "Summer_2016",
    "Autumn 2016": "Autumn_2016",
    "Winter 2017": "Winter_2017",
    "Spring 2017": "Spring_2017",
    "Summer_2016": "Summer_2016",
    "Autumn_2016": "Autumn_2016",
    "Winter_2017": "Winter_2017",
    "Spring_2017": "Spring_2017",
}

HISTORY_DAYS: List[int] = [1, 3, 7, 14]
TOTAL_COMPARISONS_FAMILY: int = len(SEASONS) * len(HISTORY_DAYS)  # Exactly M = 16

FORECAST_ORIGINS: Dict[str, str] = {
    "Summer_2016": "2016-07-18 00:00:00",
    "Autumn_2016": "2016-10-17 00:00:00",
    "Winter_2017": "2017-01-16 00:00:00",
    "Spring_2017": "2017-04-17 00:00:00",
    "Summer 2016": "2016-07-18 00:00:00",
    "Autumn 2016": "2016-10-17 00:00:00",
    "Winter 2017": "2017-01-16 00:00:00",
    "Spring 2017": "2017-04-17 00:00:00",
}

COMMON_TARGET_COUNTS: Dict[str, int] = {
    "Summer_2016": 180,
    "Autumn_2016": 182,
    "Winter_2017": 274,
    "Spring_2017": 285,
    "Summer 2016": 180,
    "Autumn 2016": 182,
    "Winter 2017": 274,
    "Spring 2017": 285,
}

TARGET_CAMPUSES: set[str] = {"Bull", "Panther", "Robin", "Bobcat"}
MIN_VALID_FORECAST_HOURS: int = 135  # ceil(168 * 0.80)
FORECAST_HORIZON_HOURS: int = 168

PREDICTIONS_SCHEMA = [
    "season",
    "forecast_start",
    "building_id",
    "site_id",
    "history_days",
    "model",
    "timestamp",
    "actual",
    "predicted",
]

BUILDING_METRICS_COLUMNS = [
    "season",
    "forecast_start",
    "building_id",
    "site_id",
    "history_days",
    "model",
    "valid_forecast_hours",
    "mean_actual",
    "mae",
    "rmse",
    "nmae",
    "metric_status",
]

STATISTICAL_TESTS_COLUMNS = [
    "season",
    "history_days",
    "n_target",
    "n_model_a",
    "n_model_b",
    "n_paired",
    "n_undef_nmae",
    "mean_mae_model_a",
    "mean_mae_model_b",
    "macro_nmae_model_a",
    "macro_nmae_model_b",
    "median_paired_diff",
    "ci_95_low",
    "ci_95_high",
    "wilcoxon_stat",
    "p_raw",
    "p_bh",
    "p_bonf",
]

# Legacy metrics columns for backwards compatibility with V1.7 tests
METRICS_COLUMNS = [
    "season",
    "history_days",
    "target_common_count",
    "valid_model_a_count",
    "valid_model_b_count",
    "paired_count",
    "undef_nmae_count",
    "model_a_mean_mae",
    "model_a_median_mae",
    "model_b_mean_mae",
    "model_b_median_mae",
    "model_a_mean_rmse",
    "model_a_median_rmse",
    "model_b_mean_rmse",
    "model_b_median_rmse",
    "model_a_macro_nmae",
    "model_b_macro_nmae",
    "median_paired_diff_mae",
    "ci_95_lower",
    "ci_95_upper",
    "p_raw",
    "p_bh",
    "p_bonf",
]


# -----------------------------------------------------------------------------
# Pointwise Building-Level Metrics (Unit-test compatible)
# -----------------------------------------------------------------------------
def compute_building_metrics(
    actuals: np.ndarray,
    preds: np.ndarray,
) -> Tuple[float, float, float, float]:
    """
    Computes (MAE, RMSE, mean_actual, nMAE) for a single building over valid timestamps.
    Valid timestamps: actual is finite and >= 0, and pred is finite and >= 0.
    Returns:
        mae: float (np.nan if < 135 hours)
        rmse: float (np.nan if < 135 hours)
        mean_actual: float (np.nan if < 135 hours)
        nmae: float (np.nan if < 135 hours or mean_actual <= 0)
    """
    mask = np.isfinite(actuals) & (actuals >= 0) & np.isfinite(preds) & (preds >= 0)
    n_valid = int(np.sum(mask))

    if n_valid < MIN_VALID_FORECAST_HOURS:
        return np.nan, np.nan, np.nan, np.nan

    act_v = actuals[mask]
    pred_v = preds[mask]

    diff = act_v - pred_v
    mae = float(np.mean(np.abs(diff)))
    rmse = float(np.sqrt(np.mean(diff ** 2)))
    mean_actual = float(np.mean(act_v))

    if mean_actual > 0 and np.isfinite(mean_actual):
        nmae = float(mae / mean_actual)
    else:
        nmae = np.nan

    return mae, rmse, mean_actual, nmae


# -----------------------------------------------------------------------------
# Statistical Inference Procedures (Wilcoxon & Bootstrap CI)
# -----------------------------------------------------------------------------
def run_wilcoxon_test(deltas: np.ndarray) -> Tuple[float, float]:
    """
    Executes two-sided Wilcoxon signed-rank test on paired MAE differences:
        deltas = MAE(Model B) - MAE(Model A)
    Returns:
        (statistic W, p_value)
    Rules:
        - len(deltas) == 0: returns (np.nan, np.nan)
        - All non-zero differences == 0 (N_r == 0): returns (0.0, 1.0)
        - N_r >= 1: asymptotic normal approximation with continuity correction
    """
    if len(deltas) == 0:
        return np.nan, np.nan

    non_zero = deltas[deltas != 0.0]
    n_r = len(non_zero)

    if n_r == 0:
        return 0.0, 1.0

    res = stats.wilcoxon(
        deltas,
        alternative="two-sided",
        zero_method="wilcox",
        correction=True,
        method="approx",
    )
    return float(res.statistic), float(res.pvalue)


def run_wilcoxon_signed_rank(deltas: np.ndarray) -> float:
    """Backwards-compatible wrapper returning only p-value."""
    _, p_val = run_wilcoxon_test(deltas)
    return p_val


def compute_bootstrap_ci(
    deltas: np.ndarray,
    n_boot: int = 1000,
    seed: int = 42,
) -> Tuple[float, float]:
    """
    Non-parametric bootstrap confidence interval (95%) for median paired difference.
    Resampling unit: entire buildings with replacement.
    RNG: PCG64 bit generator with specified seed.
    Percentiles: Linear interpolation (method='linear', Type 7).
    """
    n_paired = len(deltas)
    if n_paired == 0:
        return np.nan, np.nan

    if np.all(deltas == 0.0):
        return 0.0, 0.0

    rng = np.random.Generator(np.random.PCG64(seed))
    boot_medians = np.empty(n_boot, dtype=np.float64)

    for i in range(n_boot):
        sample_indices = rng.choice(n_paired, size=n_paired, replace=True)
        boot_medians[i] = np.median(deltas[sample_indices])

    ci_lower = float(np.percentile(boot_medians, 2.5, method="linear"))
    ci_upper = float(np.percentile(boot_medians, 97.5, method="linear"))
    return ci_lower, ci_upper


# -----------------------------------------------------------------------------
# Family-Wide Multiplicity Adjustments (M = 16)
# -----------------------------------------------------------------------------
def apply_multiplicity_corrections(
    raw_pvalues: Dict[Tuple[str, int], float]
) -> Tuple[Dict[Tuple[str, int], float], Dict[Tuple[str, int], float]]:
    """
    Applies Bonferroni (x16) and Benjamini-Hochberg (BH) FDR corrections across the
    complete fixed family of M = 16 planned comparisons.
    Unavailable comparisons receive placeholder 1.0.
    """
    bonf_pvalues: Dict[Tuple[str, int], float] = {}
    m_family = TOTAL_COMPARISONS_FAMILY

    # 1. Bonferroni
    for key, p in raw_pvalues.items():
        if np.isnan(p):
            bonf_pvalues[key] = 1.0
        else:
            bonf_pvalues[key] = float(min(1.0, m_family * p))

    # 2. Benjamini-Hochberg across all family keys
    if len(raw_pvalues) == m_family:
        all_keys = list(raw_pvalues.keys())
    else:
        all_keys = [(s, h) for s in SEASONS for h in HISTORY_DAYS]

    p_entries = []
    for key in all_keys:
        val = raw_pvalues.get(key, np.nan)
        placeholder_val = 1.0 if np.isnan(val) else val
        p_entries.append((key, placeholder_val))

    p_entries.sort(key=lambda x: x[1])

    q_vals = [min(1.0, (m_family / (i + 1)) * p_val) for i, (_, p_val) in enumerate(p_entries)]

    bh_vals = [0.0] * len(p_entries)
    min_so_far = 1.0
    for i in range(len(p_entries) - 1, -1, -1):
        min_so_far = min(min_so_far, q_vals[i])
        bh_vals[i] = min_so_far

    bh_pvalues: Dict[Tuple[str, int], float] = {}
    for i, (key, _) in enumerate(p_entries):
        bh_pvalues[key] = float(bh_vals[i])

    return bonf_pvalues, bh_pvalues


# -----------------------------------------------------------------------------
# Building-Level Metrics Evaluation (Section 8.3: 7,368 rows x 12 cols)
# -----------------------------------------------------------------------------
def evaluate_building_metrics(records: List[Dict]) -> List[Dict]:
    """
    Evaluates individual building-level slices across (season, forecast_start, building_id, site_id, history_days, model).
    Emits exactly 7,368 rows adhering to the 12-column schema and 4-tier status precedence:
        1. INVALID_PREDICTION (zero valid predictions in slice)
        2. INSUFFICIENT_FORECAST_COVERAGE (at least 1 valid pred, but mutual hours < 135)
        3. UNDEFINED_NMAE (mutual hours >= 135, mean_actual <= 0.0)
        4. VALID (mutual hours >= 135, mean_actual > 0.0)
    """
    # Group by slice key
    grouped = defaultdict(lambda: {"actuals": [], "preds": []})
    slice_meta = {}

    for r in records:
        season_norm = SEASON_MAP.get(r["season"], r["season"])
        key = (
            season_norm,
            r["forecast_start"],
            r["building_id"],
            r["site_id"],
            int(r["history_days"]),
            r["model"],
        )
        grouped[key]["actuals"].append(r["actual"])
        grouped[key]["preds"].append(r["predicted"])
        slice_meta[key] = {
            "season": season_norm,
            "forecast_start": r["forecast_start"],
            "building_id": r["building_id"],
            "site_id": r["site_id"],
            "history_days": int(r["history_days"]),
            "model": r["model"],
        }

    building_rows: List[Dict] = []

    for key, data in grouped.items():
        meta = slice_meta[key]
        act_arr = np.array(data["actuals"], dtype=np.float64)
        pred_arr = np.array(data["preds"], dtype=np.float64)

        # 1. Valid predictions: finite and >= 0.0
        valid_pred_mask = np.isfinite(pred_arr) & (pred_arr >= 0.0)
        n_valid_pred = int(np.sum(valid_pred_mask))

        if n_valid_pred == 0:
            # Precedence 1: INVALID_PREDICTION
            building_rows.append({
                "season": meta["season"],
                "forecast_start": meta["forecast_start"],
                "building_id": meta["building_id"],
                "site_id": meta["site_id"],
                "history_days": meta["history_days"],
                "model": meta["model"],
                "valid_forecast_hours": 0,
                "mean_actual": np.nan,
                "mae": np.nan,
                "rmse": np.nan,
                "nmae": np.nan,
                "metric_status": "INVALID_PREDICTION",
            })
            continue

        # 2. Mutual validity: both actual and pred finite and >= 0.0
        valid_act_mask = np.isfinite(act_arr) & (act_arr >= 0.0)
        mutual_mask = valid_pred_mask & valid_act_mask
        n_mutual = int(np.sum(mutual_mask))

        if n_mutual < MIN_VALID_FORECAST_HOURS:
            # Precedence 2: INSUFFICIENT_FORECAST_COVERAGE
            building_rows.append({
                "season": meta["season"],
                "forecast_start": meta["forecast_start"],
                "building_id": meta["building_id"],
                "site_id": meta["site_id"],
                "history_days": meta["history_days"],
                "model": meta["model"],
                "valid_forecast_hours": n_mutual,
                "mean_actual": np.nan,
                "mae": np.nan,
                "rmse": np.nan,
                "nmae": np.nan,
                "metric_status": "INSUFFICIENT_FORECAST_COVERAGE",
            })
            continue

        # Slices with >= 135 mutual hours
        act_v = act_arr[mutual_mask]
        pred_v = pred_arr[mutual_mask]
        diff = act_v - pred_v

        mae_val = float(np.mean(np.abs(diff)))
        rmse_val = float(np.sqrt(np.mean(diff ** 2)))
        mean_act_val = float(np.mean(act_v))

        if mean_act_val <= 0.0:
            # Precedence 3: UNDEFINED_NMAE
            status = "UNDEFINED_NMAE"
            nmae_val = np.nan
        else:
            # Precedence 4: VALID
            status = "VALID"
            nmae_val = float(mae_val / mean_act_val)

        building_rows.append({
            "season": meta["season"],
            "forecast_start": meta["forecast_start"],
            "building_id": meta["building_id"],
            "site_id": meta["site_id"],
            "history_days": meta["history_days"],
            "model": meta["model"],
            "valid_forecast_hours": n_mutual,
            "mean_actual": mean_act_val,
            "mae": mae_val,
            "rmse": rmse_val,
            "nmae": nmae_val,
            "metric_status": status,
        })

    return building_rows


# -----------------------------------------------------------------------------
# Condition-Level Statistical Evaluation (Section 8.4: 16 rows x 18 cols)
# -----------------------------------------------------------------------------
def evaluate_statistical_tests(
    records: List[Dict],
    building_rows: Optional[List[Dict]] = None,
) -> Tuple[List[Dict], List[Dict]]:
    """
    Computes both the 18-column statistical summary table (Section 8.4)
    and the legacy 23-column condition summary table for backwards compatibility.
    Guarantees:
        - Exact common timestamp mask intersection for paired buildings
        - Paired MAE recomputed over the mutual intersection
        - Identical macro nMAE denominator cohort for both models
        - Preservation of Wilcoxon test statistic W
        - Condition-independent bootstrap PRNG seed
    """
    if building_rows is None:
        building_rows = evaluate_building_metrics(records)

    # Index building rows by (season, history_days, model, building_id)
    bm_map = {}
    for r in building_rows:
        s_val = r["season"]
        s_n = SEASON_MAP.get(s_val, s_val)
        bm_map[(s_val, r["history_days"], r["model"], r["building_id"])] = r
        bm_map[(s_n, r["history_days"], r["model"], r["building_id"])] = r

    # Group raw records by (season, history_days, building_id) -> model -> (actuals, preds)
    raw_by_bldg = defaultdict(lambda: defaultdict(lambda: {"actuals": [], "preds": []}))
    for r in records:
        s_norm = SEASON_MAP.get(r["season"], r["season"])
        h = int(r["history_days"])
        b = r["building_id"]
        m = r["model"]
        raw_by_bldg[(s_norm, h, b)][m]["actuals"].append(r["actual"])
        raw_by_bldg[(s_norm, h, b)][m]["preds"].append(r["predicted"])
        raw_by_bldg[(r["season"], h, b)][m]["actuals"].append(r["actual"])
        raw_by_bldg[(r["season"], h, b)][m]["preds"].append(r["predicted"])

    condition_pvalues: Dict[Tuple[str, int], float] = {}
    condition_stats: Dict[Tuple[str, int], Dict] = {}

    for s_idx, season in enumerate(SEASONS):
        s_norm = SEASON_MAP.get(season, season)
        for h_idx, h_days in enumerate(HISTORY_DAYS):
            key = (season, h_days)
            condition_index = 4 * s_idx + h_idx
            prng_seed = 42 + condition_index

            # Identify buildings eligible for Model A and Model B in this condition
            # Eligible if metric_status in ['VALID', 'UNDEFINED_NMAE'] and mae is finite
            bldgs_for_condition = set()
            for (s_k, h_k, m_k, b_k) in bm_map.keys():
                if (s_k == season or s_k == s_norm) and h_k == h_days:
                    bldgs_for_condition.add(b_k)

            valid_a_set = set()
            valid_b_set = set()

            for b in bldgs_for_condition:
                row_a = bm_map.get((s_norm, h_days, "Model A", b)) or bm_map.get((season, h_days, "Model A", b))
                if row_a and row_a["metric_status"] in ["VALID", "UNDEFINED_NMAE"] and np.isfinite(row_a["mae"]):
                    valid_a_set.add(b)

                row_b = bm_map.get((s_norm, h_days, "Model B", b)) or bm_map.get((season, h_days, "Model B", b))
                if row_b and row_b["metric_status"] in ["VALID", "UNDEFINED_NMAE"] and np.isfinite(row_b["mae"]):
                    valid_b_set.add(b)

            paired_set = sorted(valid_a_set.intersection(valid_b_set))
            n_target = COMMON_TARGET_COUNTS.get(season, 0)
            n_model_a = len(valid_a_set)
            n_model_b = len(valid_b_set)
            n_paired = len(paired_set)

            if n_paired == 0:
                condition_stats[key] = {
                    "n_target": n_target,
                    "n_model_a": n_model_a,
                    "n_model_b": n_model_b,
                    "n_paired": 0,
                    "n_undef_nmae": 0,
                    "mean_mae_model_a": np.nan,
                    "mean_mae_model_b": np.nan,
                    "macro_nmae_model_a": np.nan,
                    "macro_nmae_model_b": np.nan,
                    "median_paired_diff": np.nan,
                    "ci_95_low": np.nan,
                    "ci_95_high": np.nan,
                    "wilcoxon_stat": np.nan,
                    "p_raw": np.nan,
                    # Legacy fields
                    "model_a_mean_mae": np.nan,
                    "model_a_median_mae": np.nan,
                    "model_b_mean_mae": np.nan,
                    "model_b_median_mae": np.nan,
                    "model_a_mean_rmse": np.nan,
                    "model_a_median_rmse": np.nan,
                    "model_b_mean_rmse": np.nan,
                    "model_b_median_rmse": np.nan,
                    "model_a_macro_nmae": np.nan,
                    "model_b_macro_nmae": np.nan,
                    "median_paired_diff_mae": np.nan,
                    "ci_95_lower": np.nan,
                    "ci_95_upper": np.nan,
                }
                condition_pvalues[key] = np.nan
                continue

            # Paired recomputation strictly over common mutual mask:
            # T_eval,b,paired = T_eval,b,A \cap T_eval,b,B
            recomputed_maes_a = []
            recomputed_maes_b = []
            recomputed_rmses_a = []
            recomputed_rmses_b = []
            recomputed_mean_acts = []
            recomputed_nmaes_a = []
            recomputed_nmaes_b = []

            for b in paired_set:
                b_raw = raw_by_bldg[(s_norm, h_days, b)] if (s_norm, h_days, b) in raw_by_bldg else raw_by_bldg[(season, h_days, b)]
                act_a = np.array(b_raw["Model A"]["actuals"], dtype=np.float64)
                pred_a = np.array(b_raw["Model A"]["preds"], dtype=np.float64)
                pred_b = np.array(b_raw["Model B"]["preds"], dtype=np.float64)

                mask_a = np.isfinite(act_a) & (act_a >= 0.0) & np.isfinite(pred_a) & (pred_a >= 0.0)
                mask_b = np.isfinite(act_a) & (act_a >= 0.0) & np.isfinite(pred_b) & (pred_b >= 0.0)
                paired_mask = mask_a & mask_b

                act_paired = act_a[paired_mask]
                pred_a_paired = pred_a[paired_mask]
                pred_b_paired = pred_b[paired_mask]

                diff_a = act_paired - pred_a_paired
                diff_b = act_paired - pred_b_paired

                mae_a = float(np.mean(np.abs(diff_a)))
                mae_b = float(np.mean(np.abs(diff_b)))
                rmse_a = float(np.sqrt(np.mean(diff_a ** 2)))
                rmse_b = float(np.sqrt(np.mean(diff_b ** 2)))
                mean_act = float(np.mean(act_paired))

                recomputed_maes_a.append(mae_a)
                recomputed_maes_b.append(mae_b)
                recomputed_rmses_a.append(rmse_a)
                recomputed_rmses_b.append(rmse_b)
                recomputed_mean_acts.append(mean_act)

                if mean_act > 0.0:
                    recomputed_nmaes_a.append(mae_a / mean_act)
                    recomputed_nmaes_b.append(mae_b / mean_act)
                else:
                    recomputed_nmaes_a.append(np.nan)
                    recomputed_nmaes_b.append(np.nan)

            a_maes = np.array(recomputed_maes_a, dtype=np.float64)
            b_maes = np.array(recomputed_maes_b, dtype=np.float64)
            a_rmses = np.array(recomputed_rmses_a, dtype=np.float64)
            b_rmses = np.array(recomputed_rmses_b, dtype=np.float64)
            a_nmaes = np.array(recomputed_nmaes_a, dtype=np.float64)
            b_nmaes = np.array(recomputed_nmaes_b, dtype=np.float64)
            mean_acts = np.array(recomputed_mean_acts, dtype=np.float64)

            # Undefined nMAE tracking over S_paired
            undef_nmae_mask = ~np.isfinite(mean_acts) | (mean_acts <= 0.0)
            n_undef_nmae = int(np.sum(undef_nmae_mask))
            valid_nmae_mask = ~undef_nmae_mask

            if np.any(valid_nmae_mask):
                macro_nmae_a = float(np.mean(a_nmaes[valid_nmae_mask]))
                macro_nmae_b = float(np.mean(b_nmaes[valid_nmae_mask]))
            else:
                macro_nmae_a = np.nan
                macro_nmae_b = np.nan

            # Paired differences: Delta = MAE(Model B) - MAE(Model A)
            deltas = b_maes - a_maes
            med_diff = float(np.median(deltas))

            w_stat, p_raw = run_wilcoxon_test(deltas)
            ci_low, ci_high = compute_bootstrap_ci(deltas, n_boot=1000, seed=prng_seed)
            condition_pvalues[key] = p_raw

            condition_stats[key] = {
                "n_target": n_target,
                "n_model_a": n_model_a,
                "n_model_b": n_model_b,
                "n_paired": n_paired,
                "n_undef_nmae": n_undef_nmae,
                "mean_mae_model_a": float(np.mean(a_maes)),
                "mean_mae_model_b": float(np.mean(b_maes)),
                "macro_nmae_model_a": macro_nmae_a,
                "macro_nmae_model_b": macro_nmae_b,
                "median_paired_diff": med_diff,
                "ci_95_low": ci_low,
                "ci_95_high": ci_high,
                "wilcoxon_stat": w_stat,
                "p_raw": p_raw,
                # Legacy fields for METRICS_COLUMNS backwards compatibility
                "model_a_mean_mae": float(np.mean(a_maes)),
                "model_a_median_mae": float(np.median(a_maes)),
                "model_b_mean_mae": float(np.mean(b_maes)),
                "model_b_median_mae": float(np.median(b_maes)),
                "model_a_mean_rmse": float(np.mean(a_rmses)),
                "model_a_median_rmse": float(np.median(a_rmses)),
                "model_b_mean_rmse": float(np.mean(b_rmses)),
                "model_b_median_rmse": float(np.median(b_rmses)),
                "model_a_macro_nmae": macro_nmae_a,
                "model_b_macro_nmae": macro_nmae_b,
                "median_paired_diff_mae": med_diff,
                "ci_95_lower": ci_low,
                "ci_95_upper": ci_high,
            }

    bonf_pvals, bh_pvals = apply_multiplicity_corrections(condition_pvalues)

    stat_rows: List[Dict] = []
    legacy_rows: List[Dict] = []

    for season in SEASONS:
        for h_days in HISTORY_DAYS:
            key = (season, h_days)
            st = condition_stats[key]
            p_r = condition_pvalues[key]
            p_b = bh_pvals[key]
            p_bf = bonf_pvals[key]

            # 18-column canonical statistical tests row
            s_canonical = SEASON_MAP.get(season, season)
            stat_rows.append({
                "season": s_canonical,
                "history_days": h_days,
                "n_target": st["n_target"],
                "n_model_a": st["n_model_a"],
                "n_model_b": st["n_model_b"],
                "n_paired": st["n_paired"],
                "n_undef_nmae": st["n_undef_nmae"],
                "mean_mae_model_a": st["mean_mae_model_a"],
                "mean_mae_model_b": st["mean_mae_model_b"],
                "macro_nmae_model_a": st["macro_nmae_model_a"],
                "macro_nmae_model_b": st["macro_nmae_model_b"],
                "median_paired_diff": st["median_paired_diff"],
                "ci_95_low": st["ci_95_low"],
                "ci_95_high": st["ci_95_high"],
                "wilcoxon_stat": st["wilcoxon_stat"],
                "p_raw": p_r,
                "p_bh": p_b,
                "p_bonf": p_bf,
            })

            # Legacy 23-column row
            legacy_rows.append({
                "season": season,
                "history_days": h_days,
                "target_common_count": st["n_target"],
                "valid_model_a_count": st["n_model_a"],
                "valid_model_b_count": st["n_model_b"],
                "paired_count": st["n_paired"],
                "undef_nmae_count": st["n_undef_nmae"],
                "model_a_mean_mae": st["model_a_mean_mae"],
                "model_a_median_mae": st["model_a_median_mae"],
                "model_b_mean_mae": st["model_b_mean_mae"],
                "model_b_median_mae": st["model_b_median_mae"],
                "model_a_mean_rmse": st["model_a_mean_rmse"],
                "model_a_median_rmse": st["model_a_median_rmse"],
                "model_b_mean_rmse": st["model_b_mean_rmse"],
                "model_b_median_rmse": st["model_b_median_rmse"],
                "model_a_macro_nmae": st["model_a_macro_nmae"],
                "model_b_macro_nmae": st["model_b_macro_nmae"],
                "median_paired_diff_mae": st["median_paired_diff_mae"],
                "ci_95_lower": st["ci_95_lower"],
                "ci_95_upper": st["ci_95_upper"],
                "p_raw": p_r,
                "p_bh": p_b,
                "p_bonf": p_bf,
            })

    return stat_rows, legacy_rows


def evaluate_records(records: List[Dict]) -> List[Dict]:
    """
    Backwards-compatible interface returning legacy 23-column condition rows.
    """
    _, legacy_rows = evaluate_statistical_tests(records)
    return legacy_rows


# -----------------------------------------------------------------------------
# File I/O Helpers
# -----------------------------------------------------------------------------
def load_predictions(path: Union[str, Path]) -> List[Dict]:
    """Reads predictions CSV using standard library csv.DictReader."""
    records = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            act_s = row["actual"].strip()
            pred_s = row["predicted"].strip()
            records.append({
                "season": row["season"],
                "forecast_start": row["forecast_start"],
                "building_id": row["building_id"],
                "site_id": row["site_id"],
                "history_days": int(row["history_days"]),
                "model": row["model"],
                "timestamp": row["timestamp"],
                "actual": float(act_s) if act_s != "" and act_s.lower() != "nan" else np.nan,
                "predicted": float(pred_s) if pred_s != "" and pred_s.lower() != "nan" else np.nan,
            })
    return records


def write_csv_table(rows: List[Dict], columns: List[str], output_path: Union[str, Path]) -> None:
    """Writes list of dicts to CSV with specified columns."""
    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with open(out_p, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def write_metrics_csv(metrics_rows: List[Dict], output_path: Union[str, Path]) -> None:
    """Backwards-compatible writer for legacy condition metrics."""
    write_csv_table(metrics_rows, METRICS_COLUMNS, output_path)


def evaluate_predictions(predictions_input: Union[pd.DataFrame, List[Dict]]) -> Union[pd.DataFrame, List[Dict]]:
    """Evaluates predictions. Accepts either pandas DataFrame or list of dicts."""
    if pd is not None and isinstance(predictions_input, pd.DataFrame):
        records = predictions_input.to_dict("records")
        results = evaluate_records(records)
        return pd.DataFrame(results, columns=METRICS_COLUMNS)
    elif isinstance(predictions_input, list):
        return evaluate_records(predictions_input)
    else:
        raise TypeError("predictions_input must be a list of dicts or pandas DataFrame.")


# -----------------------------------------------------------------------------
# CLI Entrypoint
# -----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Member 2 Evaluation Pipeline for Cold-Start Energy Forecasting (Protocol V1.8)"
    )
    parser.add_argument(
        "--predictions",
        type=str,
        default="outputs/predictions/predictions.csv",
        help="Path to predictions.csv",
    )
    parser.add_argument(
        "--building-metrics",
        type=str,
        default="outputs/metrics/metrics.csv",
        help="Path to output building-level metrics.csv",
    )
    parser.add_argument(
        "--statistical-tests",
        type=str,
        default="outputs/metrics/statistical_tests.csv",
        help="Path to output condition statistical_tests.csv",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="evaluation/metrics.csv",
        help="Path to legacy condition metrics.csv",
    )
    args = parser.parse_args()

    pred_path = Path(args.predictions)
    if not pred_path.exists():
        # Fallback to evaluation/predictions.csv if outputs/ does not exist yet
        fallback = Path("evaluation/predictions.csv")
        if fallback.exists():
            pred_path = fallback
        else:
            print(f"Error: Predictions file not found at {pred_path}", file=sys.stderr)
            sys.exit(1)

    print(f"Loading predictions from {pred_path}...")
    records = load_predictions(pred_path)
    print(f"Loaded {len(records)} prediction rows. Computing building metrics...")

    bldg_rows = evaluate_building_metrics(records)
    write_csv_table(bldg_rows, BUILDING_METRICS_COLUMNS, args.building_metrics)
    print(f"Building-level metrics written to {args.building_metrics} ({len(bldg_rows)} rows).")

    print("Computing statistical tests and multiplicity adjustments...")
    stat_rows, legacy_rows = evaluate_statistical_tests(records, building_rows=bldg_rows)
    write_csv_table(stat_rows, STATISTICAL_TESTS_COLUMNS, args.statistical_tests)
    print(f"Statistical tests table written to {args.statistical_tests} ({len(stat_rows)} conditions).")

    # Legacy output
    write_csv_table(legacy_rows, METRICS_COLUMNS, args.output)
    print(f"Legacy metrics written to {args.output} ({len(legacy_rows)} conditions).")


if __name__ == "__main__":
    main()
