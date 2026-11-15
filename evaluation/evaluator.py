"""
Evaluation Pipeline Module for Cold-Start Energy Forecasting.
Protocol Version: 1.7 (Ratified)
Owner: Member 2 (Evaluation, Verification, Dashboard, and Documentation)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats

# -----------------------------------------------------------------------------
# Approved Constants per Protocol V1.7
# -----------------------------------------------------------------------------
SEASONS: List[str] = ["Summer 2016", "Autumn 2016", "Winter 2017", "Spring 2017"]
HISTORY_DAYS: List[int] = [1, 3, 7, 14]
TOTAL_COMPARISONS_FAMILY: int = len(SEASONS) * len(HISTORY_DAYS)  # Exactly M = 16

FORECAST_ORIGINS: Dict[str, str] = {
    "Summer 2016": "2016-07-18 00:00:00",
    "Autumn 2016": "2016-10-17 00:00:00",
    "Winter 2017": "2017-01-16 00:00:00",
    "Spring 2017": "2017-04-17 00:00:00",
}

COMMON_TARGET_COUNTS: Dict[str, int] = {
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
# Pointwise Building-Level Metrics
# -----------------------------------------------------------------------------
def compute_building_metrics(
    actuals: np.ndarray,
    preds: np.ndarray,
) -> Tuple[float, float, float, float]:
    """
    Computes (MAE, RMSE, mean_actual, nMAE) for a single building over valid timestamps.
    Valid timestamps: actual is finite and >= 0, and pred is finite.
    Returns:
        mae: float
        rmse: float
        mean_actual: float
        nmae: float (np.nan if mean_actual <= 0 or not finite)
    """
    mask = np.isfinite(actuals) & (actuals >= 0) & np.isfinite(preds)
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
        nmae = mae / mean_actual
    else:
        nmae = np.nan

    return mae, rmse, mean_actual, nmae


# -----------------------------------------------------------------------------
# Statistical Inference Procedures (Wilcoxon & Bootstrap CI)
# -----------------------------------------------------------------------------
def run_wilcoxon_signed_rank(deltas: np.ndarray) -> float:
    """
    Executes two-sided Wilcoxon signed-rank test on paired MAE differences:
        deltas = MAE(Model B) - MAE(Model A)
    Enforces Protocol V1.7 rules:
        - N_paired == 0: returns np.nan
        - All zero differences (N_r == 0): returns 1.0
        - N_r >= 1: asymptotic normal approximation with continuity correction
    """
    if len(deltas) == 0:
        return np.nan

    non_zero = deltas[deltas != 0.0]
    n_r = len(non_zero)

    if n_r == 0:
        return 1.0

    res = stats.wilcoxon(
        deltas,
        alternative="two-sided",
        zero_method="wilcox",
        correction=True,
        method="approx",
    )
    return float(res.pvalue)


def compute_bootstrap_ci(
    deltas: np.ndarray,
    n_boot: int = 1000,
    seed: int = 42,
) -> Tuple[float, float]:
    """
    Non-parametric bootstrap confidence interval (95%) for median paired difference.
    Resampling unit: entire buildings with replacement.
    RNG: PCG64 bit generator with seed 42.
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
    Unavailable comparisons (N_paired == 0, p_raw == NaN) receive placeholder 1.0,
    resulting in p_BH = 1.0 and p_Bonf = 1.0.
    """
    bonf_pvalues: Dict[Tuple[str, int], float] = {}
    m_family = TOTAL_COMPARISONS_FAMILY

    # 1. Bonferroni
    for key, p in raw_pvalues.items():
        if np.isnan(p):
            bonf_pvalues[key] = 1.0
        else:
            bonf_pvalues[key] = float(min(1.0, m_family * p))

    # 2. Benjamini-Hochberg across all 16 family keys
    all_keys: List[Tuple[str, int]] = [
        (s, h) for s in SEASONS for h in HISTORY_DAYS
    ]
    p_entries = []
    for key in all_keys:
        val = raw_pvalues.get(key, np.nan)
        placeholder_val = 1.0 if np.isnan(val) else val
        p_entries.append((key, placeholder_val))

    # Sort ascending by p-value
    p_entries.sort(key=lambda x: x[1])

    # Unconstrained q-values
    q_vals = [min(1.0, (m_family / (i + 1)) * p_val) for i, (_, p_val) in enumerate(p_entries)]

    # Enforce step-up monotonicity: p_bh[i] = min_{j >= i} q_vals[j]
    bh_vals = [0.0] * m_family
    min_so_far = 1.0
    for i in range(m_family - 1, -1, -1):
        min_so_far = min(min_so_far, q_vals[i])
        bh_vals[i] = min_so_far

    bh_pvalues: Dict[Tuple[str, int], float] = {}
    for i, (key, _) in enumerate(p_entries):
        bh_pvalues[key] = float(bh_vals[i])

    return bonf_pvalues, bh_pvalues


# -----------------------------------------------------------------------------
# Main Evaluation Pipeline
# -----------------------------------------------------------------------------
def evaluate_predictions(predictions_df: pd.DataFrame) -> pd.DataFrame:
    """
    Core evaluation function enforcing all Protocol V1.7 rules.
    Takes a predictions DataFrame conforming to PREDICTIONS_SCHEMA,
    and returns a metrics DataFrame with exactly METRICS_COLUMNS.
    """
    # Verify schema
    missing_cols = [c for c in PREDICTIONS_SCHEMA if c not in predictions_df.columns]
    if missing_cols:
        raise ValueError(f"Predictions DataFrame missing mandatory columns: {missing_cols}")

    results_rows: List[Dict] = []
    condition_pvalues: Dict[Tuple[str, int], float] = {}
    condition_stats: Dict[Tuple[str, int], Dict] = {}

    for season in SEASONS:
        target_common_count = COMMON_TARGET_COUNTS[season]

        for h_days in HISTORY_DAYS:
            key = (season, h_days)
            sub = predictions_df[
                (predictions_df["season"] == season)
                & (predictions_df["history_days"] == h_days)
            ]

            if sub.empty:
                condition_stats[key] = {
                    "valid_model_a_count": 0,
                    "valid_model_b_count": 0,
                    "paired_count": 0,
                    "undef_nmae_count": 0,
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

            # Compute building-level metrics per model
            building_metrics: Dict[str, Dict[str, Tuple[float, float, float, float]]] = {
                "Model A": {},
                "Model B": {},
            }

            for model_name in ["Model A", "Model B"]:
                m_sub = sub[sub["model"] == model_name]
                for b_id, b_df in m_sub.groupby("building_id"):
                    b_id_str = str(b_id)
                    actuals = b_df["actual"].to_numpy(dtype=np.float64)
                    preds = b_df["predicted"].to_numpy(dtype=np.float64)
                    mae, rmse, mean_act, nmae = compute_building_metrics(actuals, preds)
                    if np.isfinite(mae):
                        building_metrics[model_name][b_id_str] = (mae, rmse, mean_act, nmae)

            valid_a_set = set(building_metrics["Model A"].keys())
            valid_b_set = set(building_metrics["Model B"].keys())
            paired_set = sorted(valid_a_set.intersection(valid_b_set))

            valid_a_count = len(valid_a_set)
            valid_b_count = len(valid_b_set)
            paired_count = len(paired_set)

            if paired_count == 0:
                condition_stats[key] = {
                    "valid_model_a_count": valid_a_count,
                    "valid_model_b_count": valid_b_count,
                    "paired_count": 0,
                    "undef_nmae_count": 0,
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

            # Extract paired arrays strictly over S_paired
            a_maes = np.array([building_metrics["Model A"][b][0] for b in paired_set])
            b_maes = np.array([building_metrics["Model B"][b][0] for b in paired_set])
            a_rmses = np.array([building_metrics["Model A"][b][1] for b in paired_set])
            b_rmses = np.array([building_metrics["Model B"][b][1] for b in paired_set])
            a_nmaes = np.array([building_metrics["Model A"][b][3] for b in paired_set])
            b_nmaes = np.array([building_metrics["Model B"][b][3] for b in paired_set])
            mean_acts = np.array([building_metrics["Model A"][b][2] for b in paired_set])

            # Undefined nMAE tracking (actual mean <= 0)
            undef_nmae_mask = ~np.isfinite(mean_acts) | (mean_acts <= 0)
            undef_nmae_count = int(np.sum(undef_nmae_mask))
            valid_nmae_mask = ~undef_nmae_mask

            # Macro-nMAE across S_valid,nMAE
            if np.any(valid_nmae_mask):
                model_a_macro_nmae = float(np.mean(a_nmaes[valid_nmae_mask]))
                model_b_macro_nmae = float(np.mean(b_nmaes[valid_nmae_mask]))
            else:
                model_a_macro_nmae = np.nan
                model_b_macro_nmae = np.nan

            # Paired differences: Delta = MAE(Model B) - MAE(Model A)
            deltas = b_maes - a_maes
            med_diff = float(np.median(deltas))

            # Bootstrap CI & Wilcoxon Test
            ci_lower, ci_upper = compute_bootstrap_ci(deltas)
            p_raw = run_wilcoxon_signed_rank(deltas)
            condition_pvalues[key] = p_raw

            condition_stats[key] = {
                "valid_model_a_count": valid_a_count,
                "valid_model_b_count": valid_b_count,
                "paired_count": paired_count,
                "undef_nmae_count": undef_nmae_count,
                "model_a_mean_mae": float(np.mean(a_maes)),
                "model_a_median_mae": float(np.median(a_maes)),
                "model_b_mean_mae": float(np.mean(b_maes)),
                "model_b_median_mae": float(np.median(b_maes)),
                "model_a_mean_rmse": float(np.mean(a_rmses)),
                "model_a_median_rmse": float(np.median(a_rmses)),
                "model_b_mean_rmse": float(np.mean(b_rmses)),
                "model_b_median_rmse": float(np.median(b_rmses)),
                "model_a_macro_nmae": model_a_macro_nmae,
                "model_b_macro_nmae": model_b_macro_nmae,
                "median_paired_diff_mae": med_diff,
                "ci_95_lower": ci_lower,
                "ci_95_upper": ci_upper,
            }

    # Apply family-wide multiplicity corrections (M = 16)
    bonf_pvals, bh_pvals = apply_multiplicity_corrections(condition_pvalues)

    # Compile final metrics table
    for season in SEASONS:
        for h_days in HISTORY_DAYS:
            key = (season, h_days)
            st = condition_stats[key]
            row = {
                "season": season,
                "history_days": h_days,
                "target_common_count": COMMON_TARGET_COUNTS[season],
                "valid_model_a_count": st["valid_model_a_count"],
                "valid_model_b_count": st["valid_model_b_count"],
                "paired_count": st["paired_count"],
                "undef_nmae_count": st["undef_nmae_count"],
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
                "p_raw": condition_pvalues[key],
                "p_bh": bh_pvals[key],
                "p_bonf": bonf_pvals[key],
            }
            results_rows.append(row)

    metrics_df = pd.DataFrame(results_rows, columns=METRICS_COLUMNS)
    return metrics_df


def main():
    parser = argparse.ArgumentParser(
        description="Member 2 Evaluation Pipeline for Cold-Start Energy Forecasting (Protocol V1.7)"
    )
    parser.add_argument(
        "--predictions",
        type=str,
        default="evaluation/predictions.csv",
        help="Path to predictions.csv",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="evaluation/metrics.csv",
        help="Path to output metrics.csv",
    )
    args = parser.parse_args()

    pred_path = Path(args.predictions)
    if not pred_path.exists():
        print(f"Error: Predictions file not found at {pred_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading predictions from {pred_path}...")
    df = pd.read_csv(pred_path)
    metrics_df = evaluate_predictions(df)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_df.to_csv(out_path, index=False)
    print(f"Evaluation complete. Metrics written to {out_path} ({len(metrics_df)} conditions).")


if __name__ == "__main__":
    main()
