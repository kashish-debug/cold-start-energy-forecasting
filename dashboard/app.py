"""
Streamlit Interactive Dashboard for Cold-Start Energy Forecasting.
Protocol Version: 1.7 (with V1.8 DRAFT supplementary building inspection)
Role: Member 2 (Evaluation, Verification, Dashboard, and Documentation)
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import streamlit as st

# -----------------------------------------------------------------------------
# Pure Helper Functions (Unit-Testable Without Streamlit Runtime)
# -----------------------------------------------------------------------------
SEASON_TO_UNDERSCORE = {
    "Summer 2016": "Summer_2016",
    "Autumn 2016": "Autumn_2016",
    "Winter 2017": "Winter_2017",
    "Spring 2017": "Spring_2017",
}


def resolve_existing_path(*candidates: str) -> Optional[Path]:
    """Return the first candidate path that exists on disk, else None."""
    for c in candidates:
        p = Path(c)
        if p.exists():
            return p
    return None


def prepare_profile_comparison(pred_slice: pd.DataFrame) -> pd.DataFrame:
    """
    Build a 168-hour aligned DataFrame indexed by timestamp with columns:
    ['Actual (kWh)', 'Model A (kWh)', 'Model B (kWh)'] (including whichever models exist).
    Preserves missing/NaN values without fabricating data.
    """
    if pred_slice is None or pred_slice.empty:
        return pd.DataFrame(columns=["Actual (kWh)", "Model A (kWh)", "Model B (kWh)"])

    df = pred_slice.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
    if df.empty:
        return pd.DataFrame(columns=["Actual (kWh)", "Model A (kWh)", "Model B (kWh)"])

    # Actual consumption: take first finite reading per timestamp (ground truth is shared)
    actual_series = (
        df.groupby("timestamp", sort=True)["actual"]
        .first()
        .rename("Actual (kWh)")
    )
    out = actual_series.to_frame()

    for model_name, col_label in [("Model A", "Model A (kWh)"), ("Model B", "Model B (kWh)")]:
        m_df = df[df["model"] == model_name]
        if not m_df.empty:
            m_series = m_df.groupby("timestamp", sort=True)["predicted"].first().rename(col_label)
            out = out.join(m_series, how="outer")
        else:
            out[col_label] = np.nan

    return out.sort_index()


def extract_building_metrics_summary(
    bldg_metrics_df: Optional[pd.DataFrame],
    pred_slice: pd.DataFrame,
    season: str,
    history_days: int,
    building_id: str,
) -> pd.DataFrame:
    """
    Extract Model A and Model B evaluation metrics for (season, history_days, building_id).
    Prefers canonical supplementary building metrics CSV when present; otherwise computes
    strictly from valid observed hours (>= 135) in pred_slice without fabricating metrics.
    """
    s_norm = SEASON_TO_UNDERSCORE.get(season, season)

    if bldg_metrics_df is not None and not bldg_metrics_df.empty:
        mask = (
            (bldg_metrics_df["season"].isin([season, s_norm]))
            & (bldg_metrics_df["history_days"] == int(history_days))
            & (bldg_metrics_df["building_id"] == building_id)
        )
        matched = bldg_metrics_df[mask].copy()
        if not matched.empty:
            cols = [
                c for c in [
                    "model", "metric_status", "valid_forecast_hours",
                    "mean_actual", "mae", "rmse", "nmae",
                ] if c in matched.columns
            ]
            return matched[cols].sort_values("model").reset_index(drop=True)

    # Fallback: compute from pred_slice only if sufficient valid hours exist
    rows = []
    if pred_slice is not None and not pred_slice.empty:
        for model_name in ["Model A", "Model B"]:
            m_df = pred_slice[pred_slice["model"] == model_name]
            if m_df.empty:
                continue
            act = pd.to_numeric(m_df["actual"], errors="coerce").to_numpy(dtype=np.float64)
            pred = pd.to_numeric(m_df["predicted"], errors="coerce").to_numpy(dtype=np.float64)
            valid = np.isfinite(act) & (act >= 0.0) & np.isfinite(pred)
            n_valid = int(np.sum(valid))
            if n_valid >= 135:
                diff = act[valid] - pred[valid]
                mae = float(np.mean(np.abs(diff)))
                rmse = float(np.sqrt(np.mean(diff ** 2)))
                mean_act = float(np.mean(act[valid]))
                nmae = mae / mean_act if mean_act > 0 else np.nan
                status = "VALID" if np.isfinite(nmae) else "UNDEFINED_NMAE"
            else:
                mae, rmse, mean_act, nmae = np.nan, np.nan, np.nan, np.nan
                status = "INSUFFICIENT_FORECAST_COVERAGE" if np.any(np.isfinite(pred)) else "INVALID_PREDICTION"
            rows.append({
                "model": model_name,
                "metric_status": status,
                "valid_forecast_hours": n_valid,
                "mean_actual": mean_act,
                "mae": mae,
                "rmse": rmse,
                "nmae": nmae,
            })
    return pd.DataFrame(rows)


# -----------------------------------------------------------------------------
# Cached Data Loaders (Only Run Inside Streamlit App)
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading building-level metrics...")
def load_building_metrics_cached(path_str: str) -> pd.DataFrame:
    return pd.read_csv(path_str)


@st.cache_data(show_spinner="Loading 1.24M hourly prediction records...")
def load_predictions_cached(path_str: str) -> pd.DataFrame:
    return pd.read_csv(
        path_str,
        usecols=[
            "season", "forecast_start", "building_id", "site_id",
            "history_days", "model", "timestamp", "actual", "predicted",
        ],
        dtype={
            "season": "category",
            "forecast_start": "category",
            "site_id": "category",
            "model": "category",
            "history_days": "int16",
        },
    )


def render_dashboard() -> None:
    st.set_page_config(
        page_title="Cold-Start Energy Forecasting | Protocol V1.7",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("⚡ Cold-Start Energy Forecasting for New Buildings")
    st.caption("B.Tech Computer Science & Engineering (AI / ML) CA1 — Evaluation & Benchmark Dashboard")

    COMMON_TARGET_COHORTS = {
        "Summer 2016 (2016-07-18)": {
            "Cohort": 180,
            "Total": 315,
            "Retention": "57.14%",
            "Breakdown": "Panther: 103, Robin: 52, Bobcat: 25, Bull: 0 (unmetered in 2016)",
        },
        "Autumn 2016 (2016-10-17)": {
            "Cohort": 182,
            "Total": 315,
            "Retention": "57.78%",
            "Breakdown": "Panther: 104, Robin: 52, Bobcat: 26, Bull: 0 (unmetered in 2016)",
        },
        "Winter 2017 (2017-01-16)": {
            "Cohort": 274,
            "Total": 315,
            "Retention": "86.98%",
            "Breakdown": "Bull: 119, Panther: 104, Robin: 51, Bobcat: 0 (winter meter outage)",
        },
        "Spring 2017 (2017-04-17)": {
            "Cohort": 285,
            "Total": 315,
            "Retention": "90.48%",
            "Breakdown": "Bull: 117, Panther: 103, Robin: 49, Bobcat: 16",
        },
    }

    with st.expander("📌 Protocol V1.7 Overview & Common Target Cohorts", expanded=True):
        cols = st.columns(4)
        for c, (season_label, info) in zip(cols, COMMON_TARGET_COHORTS.items()):
            with c:
                st.metric(
                    label=" ".join(season_label.split(" ")[:2]),
                    value=f"{info['Cohort']} / {info['Total']}",
                    delta=info["Retention"],
                )
                st.caption(info["Breakdown"])

    st.info(
        "⚠️ **Within-Site Clustering Limitation (Protocol Section 7.5):** All 315 target buildings belong to "
        "only 4 geographical sites (Bull, Panther, Robin, Bobcat). Shared weather shocks and campus schedules induce "
        "within-site correlation. Therefore, both Wilcoxon signed-rank p-values and bootstrap confidence intervals "
        "must be interpreted strictly as within-sample descriptive summaries, not cross-site generalization proofs."
    )

    METRICS_PATH = Path("evaluation/metrics.csv")
    PREDICTIONS_PATH = resolve_existing_path("outputs/predictions/predictions.csv", "evaluation/predictions.csv")
    BLDG_METRICS_PATH = resolve_existing_path("outputs/metrics/metrics.csv")

    metrics_df: Optional[pd.DataFrame] = None
    if METRICS_PATH.exists():
        try:
            metrics_df = pd.read_csv(METRICS_PATH)
        except Exception as e:
            st.error(f"Failed to load metrics from {METRICS_PATH}: {e}")

    tab_metrics, tab_inference, tab_predictions = st.tabs(
        ["📊 Model Performance Metrics", "🔬 Statistical Hypothesis Testing", "📈 Predictions & Profiles"]
    )

    with tab_metrics:
        st.subheader("Model A vs. Model B Performance Across Calibration Lengths")
        if metrics_df is not None and not metrics_df.empty:
            st.dataframe(metrics_df, width="stretch")

            selected_season = st.selectbox("Filter by Season", metrics_df["season"].unique())
            season_df = metrics_df[metrics_df["season"] == selected_season]

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### Mean MAE Comparison (kWh)")
                chart_df = season_df[["history_days", "model_a_mean_mae", "model_b_mean_mae"]].set_index("history_days")
                st.bar_chart(chart_df)
            with c2:
                st.markdown("#### Macro-Averaged nMAE Comparison")
                nmae_chart_df = season_df[["history_days", "model_a_macro_nmae", "model_b_macro_nmae"]].set_index("history_days")
                st.bar_chart(nmae_chart_df)
        else:
            st.warning(
                "Evaluation metrics file `evaluation/metrics.csv` not yet generated. "
                "Run `python -m evaluation.evaluator` once predictions are available."
            )

    with tab_inference:
        st.subheader("Paired Wilcoxon Signed-Rank Test & Bootstrap CIs (M = 16 Family)")
        if metrics_df is not None and not metrics_df.empty:
            inf_cols = [
                "season", "history_days", "paired_count", "median_paired_diff_mae",
                "ci_95_lower", "ci_95_upper", "p_raw", "p_bh", "p_bonf",
            ]
            st.dataframe(metrics_df[inf_cols], width="stretch")
        else:
            st.warning("Statistical test results will display here once `evaluation/metrics.csv` is generated.")

    with tab_predictions:
        st.subheader("Target Building 168-Hour Forecast Inspection (Model A vs. Model B)")
        if PREDICTIONS_PATH is None:
            st.warning(
                "Predictions file (`outputs/predictions/predictions.csv` or `evaluation/predictions.csv`) not found. "
                "Place or generate predictions to inspect per-building profiles."
            )
            return

        try:
            pred_df = load_predictions_cached(str(PREDICTIONS_PATH))
        except Exception as e:
            st.error(f"Failed to load predictions from `{PREDICTIONS_PATH}`: {e}")
            return

        if pred_df.empty:
            st.warning(f"Predictions file `{PREDICTIONS_PATH}` is empty.")
            return

        bldg_metrics_df: Optional[pd.DataFrame] = None
        if BLDG_METRICS_PATH is not None:
            try:
                bldg_metrics_df = load_building_metrics_cached(str(BLDG_METRICS_PATH))
            except Exception as e:
                st.warning(f"Could not load supplementary metrics from `{BLDG_METRICS_PATH}`: {e}")

        seasons_avail = list(pred_df["season"].astype(str).unique())
        histories_avail = sorted(int(h) for h in pred_df["history_days"].unique())

        sel_col1, sel_col2, sel_col3 = st.columns(3)
        with sel_col1:
            sel_season = st.selectbox("Select Season", seasons_avail, key="pred_season")
        with sel_col2:
            sel_history = st.selectbox("Calibration History (Days)", histories_avail, key="pred_history")

        cond_mask = (pred_df["season"].astype(str) == sel_season) & (pred_df["history_days"] == sel_history)
        cond_df = pred_df[cond_mask]
        bldgs_avail = sorted(cond_df["building_id"].astype(str).unique())

        with sel_col3:
            sel_building = st.selectbox("Select Target Building", bldgs_avail, key="pred_building")

        if not bldgs_avail:
            st.warning(f"No building predictions found for {sel_season} ({sel_history}d).")
            return

        b_slice = cond_df[cond_df["building_id"].astype(str) == sel_building]
        if b_slice.empty:
            st.warning(f"No prediction records found for `{sel_building}`.")
            return

        site_label = str(b_slice["site_id"].iloc[0]) if "site_id" in b_slice.columns else "Unknown"
        fc_start = str(b_slice["forecast_start"].iloc[0]) if "forecast_start" in b_slice.columns else "Unknown"
        st.caption(
            f"**Building:** `{sel_building}` | **Target Campus:** `{site_label}` | "
            f"**Season:** `{sel_season}` | **Calibration:** `{sel_history} day(s)` | "
            f"**Forecast Origin:** `{fc_start}`"
        )

        # Building-level metrics summary
        summary_df = extract_building_metrics_summary(
            bldg_metrics_df, b_slice, sel_season, sel_history, sel_building
        )
        if not summary_df.empty:
            m_a = summary_df[summary_df["model"] == "Model A"]
            m_b = summary_df[summary_df["model"] == "Model B"]
            mc1, mc2, mc3 = st.columns(3)
            with mc1:
                val_a = f"{float(m_a['mae'].iloc[0]):.2f} kWh" if not m_a.empty and np.isfinite(m_a["mae"].iloc[0]) else "N/A"
                st.metric("Model A MAE (Global Baseline)", val_a)
            with mc2:
                val_b = f"{float(m_b['mae'].iloc[0]):.2f} kWh" if not m_b.empty and np.isfinite(m_b["mae"].iloc[0]) else "N/A"
                st.metric("Model B MAE (Top-5 kNN Transfer)", val_b)
            with mc3:
                if (
                    not m_a.empty and not m_b.empty
                    and np.isfinite(m_a["mae"].iloc[0]) and np.isfinite(m_b["mae"].iloc[0])
                ):
                    delta = float(m_b["mae"].iloc[0]) - float(m_a["mae"].iloc[0])
                    st.metric("Paired Difference (Model B - Model A)", f"{delta:+.2f} kWh", delta_color="inverse")
                else:
                    st.metric("Paired Difference (Model B - Model A)", "N/A")

            st.dataframe(summary_df, width="stretch")

        # 168-Hour Actual vs Predicted Plot
        profile_df = prepare_profile_comparison(b_slice)
        if profile_df.empty or profile_df[["Model A (kWh)", "Model B (kWh)"]].dropna(how="all").empty:
            st.warning("No valid hourly predictions available to plot for this building.")
        else:
            st.markdown("#### 168-Hour Hourly Forecast Comparison: Actual vs. Model A vs. Model B")
            st.line_chart(profile_df)


if __name__ == "__main__":
    render_dashboard()
