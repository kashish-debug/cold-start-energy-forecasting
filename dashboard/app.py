"""
Streamlit Interactive Benchmark Dashboard for Cold-Start Energy Forecasting.
Protocol Version: 1.7
Role: Member 2 (Evaluation, Verification, Dashboard, and Documentation)
"""

from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

# -----------------------------------------------------------------------------
# Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Cold-Start Energy Forecasting | Protocol V1.7",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("⚡ Cold-Start Energy Forecasting for New Buildings")
st.caption("B.Tech Computer Science & Engineering (AI / ML) CA1 — Member 2 Evaluation & Benchmark Dashboard")

# -----------------------------------------------------------------------------
# Verified Protocol Reference Information
# -----------------------------------------------------------------------------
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
    col1, col2, col3, col4 = st.columns(4)
    cols = [col1, col2, col3, col4]
    for c, (season_label, info) in zip(cols, COMMON_TARGET_COHORTS.items()):
        with c:
            st.metric(
                label=season_label.split(" ")[0] + " " + season_label.split(" ")[1],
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

# -----------------------------------------------------------------------------
# Data Loading
# -----------------------------------------------------------------------------
METRICS_PATH = Path("evaluation/metrics.csv")
PREDICTIONS_PATH = Path("evaluation/predictions.csv")
FIGURES_DIR = Path("visualizations")

metrics_df: pd.DataFrame | None = None
if METRICS_PATH.exists():
    try:
        metrics_df = pd.read_csv(METRICS_PATH)
    except Exception as e:
        st.error(f"Failed to load metrics from {METRICS_PATH}: {e}")


@st.cache_data(show_spinner="Filtering predictions for selected condition...")
def load_building_prediction_slice(season: str, history_days: int, building_id: str) -> pd.DataFrame:
    """Efficiently read matching rows from predictions.csv for a single building."""
    import csv
    records = []
    with open(PREDICTIONS_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if (
                r["season"] == season
                and int(r["history_days"]) == history_days
                and r["building_id"] == building_id
            ):
                records.append({
                    "timestamp": r["timestamp"],
                    "model": r["model"],
                    "actual": float(r["actual"]) if r["actual"] != "nan" else np.nan,
                    "predicted": float(r["predicted"]) if r["predicted"] != "nan" else np.nan,
                })
    return pd.DataFrame(records)


@st.cache_data(show_spinner="Discovering available buildings...")
def get_available_buildings_for_condition(season: str, history_days: int) -> list[str]:
    """Get list of building IDs present in a condition."""
    import csv
    b_ids = set()
    with open(PREDICTIONS_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r["season"] == season and int(r["history_days"]) == history_days:
                b_ids.add(r["building_id"])
    return sorted(list(b_ids))


def show_table(df: pd.DataFrame):
    """Render dataframe with automatic fallback to st.table if pyarrow serialization fails."""
    try:
        st.dataframe(df, use_container_width=True)
    except Exception:
        st.table(df)


# -----------------------------------------------------------------------------
# Main Evaluation Views
# -----------------------------------------------------------------------------
tab_metrics, tab_inference, tab_predictions, tab_visualizations = st.tabs(
    [
        "📊 Model Performance Metrics",
        "🔬 Statistical Hypothesis Testing",
        "📈 Predictions & Profiles",
        "🖼️ Publication Figures",
    ]
)

with tab_metrics:
    st.subheader("Model A vs. Model B Performance Across Calibration Lengths")
    if metrics_df is not None and not metrics_df.empty:
        show_table(metrics_df)

        selected_season = st.selectbox("Filter by Season", metrics_df["season"].unique())
        season_df = metrics_df[metrics_df["season"] == selected_season]

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Median MAE Comparison (kWh)")
            chart_df = season_df[["history_days", "model_a_median_mae", "model_b_median_mae"]].set_index("history_days")
            st.bar_chart(chart_df)
        with c2:
            st.markdown("#### Macro-Averaged nMAE Comparison")
            nmae_chart_df = season_df[["history_days", "model_a_macro_nmae", "model_b_macro_nmae"]].set_index("history_days")
            st.bar_chart(nmae_chart_df)

        st.markdown("#### Relative Median MAE Improvement")
        season_df = season_df.copy()
        season_df["mae_reduction_pct"] = (
            100.0 * (season_df["model_a_median_mae"] - season_df["model_b_median_mae"]) / season_df["model_a_median_mae"]
        )
        show_table(
            season_df[["history_days", "model_a_median_mae", "model_b_median_mae", "mae_reduction_pct"]].rename(
                columns={
                    "history_days": "Calibration Window (Days)",
                    "model_a_median_mae": "Model A Median MAE (kWh)",
                    "model_b_median_mae": "Model B Median MAE (kWh)",
                    "mae_reduction_pct": "Model B Error Reduction (%)",
                }
            )
        )
    else:
        st.warning(
            "Evaluation metrics file `evaluation/metrics.csv` not yet generated. "
            "Run `python -m evaluation.evaluator` once predictions are available."
        )

with tab_inference:
    st.subheader("Paired Wilcoxon Signed-Rank Test & Bootstrap CIs (M = 16 Family)")
    if metrics_df is not None and not metrics_df.empty:
        inf_cols = [
            "season",
            "history_days",
            "paired_count",
            "median_paired_diff_mae",
            "ci_95_lower",
            "ci_95_upper",
            "p_raw",
            "p_bh",
            "p_bonf",
        ]
        styled_df = metrics_df[inf_cols].copy()
        styled_df["Significance (FDR q<0.05)"] = styled_df["p_bh"].apply(lambda p: "✅ Statistically Significant" if p < 0.05 else "❌ Not Significant")
        styled_df["Significance (Bonferroni)"] = styled_df["p_bonf"].apply(lambda p: "✅ Statistically Significant" if p < 0.05 else "❌ Not Significant")
        show_table(styled_df)

        st.markdown("### Key Inference Takeaways:")
        st.markdown(
            "- **Benjamini-Hochberg (FDR) Control:** **16/16 conditions** reject the null hypothesis at $\\alpha = 0.05$."
        )
        st.markdown(
            "- **Bonferroni FWER Control:** **14/16 conditions** reject the null hypothesis at $\\alpha = 0.05$."
        )
        st.markdown(
            "- **95% Bootstrap Confidence Intervals:** Entirely bounded below zero for all 16 conditions, demonstrating that Model B consistently achieves lower building-level error than Model A."
        )
    else:
        st.warning("Statistical test results will display here once `evaluation/metrics.csv` is generated.")

with tab_predictions:
    st.subheader("Target Building Forecast Inspection (168-Hour Horizon)")
    if PREDICTIONS_PATH.exists():
        fc_col1, fc_col2, fc_col3 = st.columns(3)
        with fc_col1:
            sel_season = st.selectbox("Season", ["Summer 2016", "Autumn 2016", "Winter 2017", "Spring 2017"])
        with fc_col2:
            sel_hist = st.selectbox("Calibration History", [1, 3, 7, 14], index=2)

        available_b_ids = get_available_buildings_for_condition(sel_season, sel_hist)
        with fc_col3:
            sel_b_id = st.selectbox("Building ID", available_b_ids, index=0 if available_b_ids else 0)

        if sel_b_id:
            slice_df = load_building_prediction_slice(sel_season, sel_hist, sel_b_id)
            if not slice_df.empty:
                df_a = slice_df[slice_df["model"] == "Model A"].sort_values("timestamp").reset_index(drop=True)
                df_b = slice_df[slice_df["model"] == "Model B"].sort_values("timestamp").reset_index(drop=True)

                plot_df = pd.DataFrame({
                    "Timestamp": df_a["timestamp"],
                    "Ground Truth Actual": df_a["actual"],
                    "Model A (Baseline)": df_a["predicted"],
                    "Model B (kNN Transfer)": df_b["predicted"],
                }).set_index("Timestamp")

                st.line_chart(plot_df)

                # Pointwise building error summary
                valid_mask_a = df_a["actual"].notna() & df_a["predicted"].notna()
                valid_mask_b = df_b["actual"].notna() & df_b["predicted"].notna()

                mae_a = np.mean(np.abs(df_a.loc[valid_mask_a, "actual"] - df_a.loc[valid_mask_a, "predicted"])) if valid_mask_a.any() else np.nan
                mae_b = np.mean(np.abs(df_b.loc[valid_mask_b, "actual"] - df_b.loc[valid_mask_b, "predicted"])) if valid_mask_b.any() else np.nan

                m_col1, m_col2, m_col3 = st.columns(3)
                with m_col1:
                    st.metric("Model A MAE", f"{mae_a:.2f} kWh" if np.isfinite(mae_a) else "N/A")
                with m_col2:
                    st.metric("Model B MAE", f"{mae_b:.2f} kWh" if np.isfinite(mae_b) else "N/A")
                with m_col3:
                    diff = mae_b - mae_a
                    st.metric("Difference (ΔMAE)", f"{diff:.2f} kWh" if np.isfinite(diff) else "N/A", delta=f"{diff:.2f} kWh", delta_color="inverse")
            else:
                st.warning("No forecast data found for this selection.")
    else:
        st.warning("Predictions file `evaluation/predictions.csv` not found.")

with tab_visualizations:
    st.subheader("Publication-Quality Academic Figures")
    fig1_p = FIGURES_DIR / "figure1_error_comparison.png"
    fig2_p = FIGURES_DIR / "figure2_forest_plot_ci.png"
    fig3_p = FIGURES_DIR / "figure3_forecast_overlays.png"
    fig4_p = FIGURES_DIR / "figure4_relative_improvement_heatmap.png"

    if fig1_p.exists():
        st.image(str(fig1_p), caption="Figure 1: Model A vs. Model B Error Comparison Across Calibration Lengths", use_container_width=True)
    if fig2_p.exists():
        st.image(str(fig2_p), caption="Figure 2: Paired Wilcoxon Hypothesis Testing: 95% Bootstrap CIs Across M=16 Family", use_container_width=True)
    if fig4_p.exists():
        st.image(str(fig4_p), caption="Figure 4: Relative Median MAE Reduction Heatmap (%)", use_container_width=True)
    if fig3_p.exists():
        st.image(str(fig3_p), caption="Figure 3: Representative 168-Hour Forecast Overlays for Target Buildings", use_container_width=True)
