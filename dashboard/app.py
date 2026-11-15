"""
Streamlit Interactive Dashboard for Cold-Start Energy Forecasting.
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

metrics_df: pd.DataFrame | None = None
if METRICS_PATH.exists():
    try:
        metrics_df = pd.read_csv(METRICS_PATH)
    except Exception as e:
        st.error(f"Failed to load metrics from {METRICS_PATH}: {e}")

# -----------------------------------------------------------------------------
# Main Evaluation Views
# -----------------------------------------------------------------------------
tab_metrics, tab_inference, tab_predictions = st.tabs(
    ["📊 Model Performance Metrics", "🔬 Statistical Hypothesis Testing", "📈 Predictions & Profiles"]
)

with tab_metrics:
    st.subheader("Model A vs. Model B Performance Across Calibration Lengths")
    if metrics_df is not None and not metrics_df.empty:
        st.dataframe(metrics_df, use_container_width=True)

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
        st.dataframe(metrics_df[inf_cols], use_container_width=True)
    else:
        st.warning("Statistical test results will display here once `evaluation/metrics.csv` is generated.")

with tab_predictions:
    st.subheader("Target Building Forecast Inspection")
    if PREDICTIONS_PATH.exists():
        st.info(f"Loaded predictions from `{PREDICTIONS_PATH}`.")
    else:
        st.warning(
            "Predictions file `evaluation/predictions.csv` not yet generated. "
            "Predictions will be ingested here upon pipeline execution."
        )
