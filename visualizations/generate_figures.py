"""
Publication-Quality Figure Generator for Cold-Start Energy Forecasting.
Protocol Version: 1.7
Artifact Directory: visualizations/
"""

import os
import sys
from pathlib import Path

# Ensure writable matplotlib cache in sandbox
os.environ["MPLCONFIGDIR"] = os.path.join(os.environ.get("TEMP", "/tmp"), "mpl_cache")

from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "visualizations"
METRICS_PATH = PROJECT_ROOT / "evaluation" / "metrics.csv"
PREDICTIONS_PATH = PROJECT_ROOT / "evaluation" / "predictions.csv"

# Styling configuration
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.labelweight": "bold",
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.titlesize": 15,
    "figure.titleweight": "bold",
})

COLOR_MODEL_A = "#2b5c8f"  # Slate Blue
COLOR_MODEL_B = "#d95f02"  # Vivid Vermilion / Orange
COLOR_ACTUAL = "#1b9e77"   # Forest Green
COLOR_CI = "#7570b3"       # Purple


def generate_figure1_error_comparison(metrics_df: pd.DataFrame):
    """Figure 1: Mean MAE and Macro-nMAE across Seasons and Horizons."""
    print("Generating Figure 1: Error Comparison Bar Charts...")
    seasons = metrics_df["season"].unique()
    fig, axes = plt.subplots(2, 2, figsize=(14, 10), sharey="row")

    for idx, metric in enumerate(["median_mae", "macro_nmae"]):
        metric_label = "Median MAE (kWh)" if metric == "median_mae" else "Macro-Averaged nMAE"
        col_a = f"model_a_{metric}"
        col_b = f"model_b_{metric}"

        for s_idx, season in enumerate(seasons):
            row = idx
            col = s_idx % 2
            ax = axes[row, col] if len(seasons) <= 2 else axes[s_idx // 2, s_idx % 2]

    # Re-layout as 2 rows: Top = Median MAE, Bottom = Macro-nMAE across 4 seasons
    fig, axes = plt.subplots(2, 4, figsize=(18, 9), sharey="row")

    for col_idx, season in enumerate(["Summer 2016", "Autumn 2016", "Winter 2017", "Spring 2017"]):
        s_data = metrics_df[metrics_df["season"] == season].sort_values("history_days")
        x = np.arange(len(s_data))
        width = 0.35

        # Row 0: Median MAE
        ax_top = axes[0, col_idx]
        ax_top.bar(x - width/2, s_data["model_a_median_mae"], width, label="Model A (Baseline)", color=COLOR_MODEL_A, alpha=0.9)
        ax_top.bar(x + width/2, s_data["model_b_median_mae"], width, label="Model B (kNN Transfer)", color=COLOR_MODEL_B, alpha=0.9)
        ax_top.set_title(season)
        ax_top.set_xticks(x)
        ax_top.set_xticklabels([f"{d}d" for d in s_data["history_days"]])
        if col_idx == 0:
            ax_top.set_ylabel("Median MAE (kWh)")
            ax_top.legend(loc="upper right")
        ax_top.grid(True, linestyle="--", alpha=0.6)

        # Row 1: Macro nMAE
        ax_bot = axes[1, col_idx]
        ax_bot.bar(x - width/2, s_data["model_a_macro_nmae"], width, label="Model A", color=COLOR_MODEL_A, alpha=0.9)
        ax_bot.bar(x + width/2, s_data["model_b_macro_nmae"], width, label="Model B", color=COLOR_MODEL_B, alpha=0.9)
        ax_bot.set_xlabel("Calibration Length")
        ax_bot.set_xticks(x)
        ax_bot.set_xticklabels([f"{d}d" for d in s_data["history_days"]])
        if col_idx == 0:
            ax_bot.set_ylabel("Macro-nMAE")
        ax_bot.grid(True, linestyle="--", alpha=0.6)

    fig.suptitle("Model A vs. Model B Error Comparison Across Sparse Calibration Lengths", y=0.99)
    plt.tight_layout()
    output_path = OUTPUT_DIR / "figure1_error_comparison.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {output_path}")


def generate_figure2_forest_plot(metrics_df: pd.DataFrame):
    """Figure 2: Forest Plot of Median Paired Difference (Delta MAE) with 95% Bootstrap CIs."""
    print("Generating Figure 2: Paired Differences Forest Plot...")
    df = metrics_df.copy()
    df["condition"] = df["season"] + " (" + df["history_days"].astype(str) + "d)"
    df = df.iloc[::-1].reset_index(drop=True)  # Reverse so Summer is at the top

    fig, ax = plt.subplots(figsize=(10, 11))

    y_positions = np.arange(len(df))
    deltas = df["median_paired_diff_mae"].values
    ci_low = df["ci_95_lower"].values
    ci_high = df["ci_95_upper"].values
    errors = [deltas - ci_low, ci_high - deltas]

    ax.errorbar(
        deltas,
        y_positions,
        xerr=errors,
        fmt="o",
        color=COLOR_MODEL_B,
        ecolor=COLOR_CI,
        elinewidth=2.2,
        capsize=5,
        capthick=1.5,
        markersize=7,
        label="Median Paired Diff $\\Delta\\text{MAE}$ (95% Bootstrap CI)",
    )

    # Reference null hypothesis line
    ax.axvline(0, color="black", linestyle="--", linewidth=1.2, alpha=0.8, label="Null Hypothesis ($H_0: \\Delta\\text{MAE} = 0$)")

    ax.set_yticks(y_positions)
    ax.set_yticklabels(df["condition"])
    ax.set_xlabel("Median Paired Error Difference: $\\text{MAE}_{\\text{Model B}} - \\text{MAE}_{\\text{Model A}}$ (kWh)")
    ax.set_title("Paired Wilcoxon Hypothesis Testing: 95% Bootstrap CIs Across M=16 Family")

    # Annotate p-values on the right
    x_max = max(ci_high.max(), 0.2) + 0.1
    for i, (_, row) in enumerate(df.iterrows()):
        p_bh_str = f"p_BH = {row['p_bh']:.2e}" if row['p_bh'] < 0.001 else f"p_BH = {row['p_bh']:.3f}"
        bonf_mark = "*" if row['p_bonf'] < 0.05 else "(ns Bonf)"
        ax.text(
            0.05,
            i,
            f"{p_bh_str} {bonf_mark}",
            va="center",
            ha="left",
            fontsize=9,
            color="#333333",
            style="italic"
        )

    ax.legend(loc="lower left", frameon=True)
    ax.grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    output_path = OUTPUT_DIR / "figure2_forest_plot_ci.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {output_path}")


def generate_figure3_forecast_overlays(predictions_path: Path):
    """Figure 3: Representative 168-Hour Time-Series Overlays."""
    print("Generating Figure 3: Time-Series Overlays...")
    if not predictions_path.exists():
        print(f"Predictions path {predictions_path} not found. Skipping overlay figure.")
        return

    # Select representative buildings from Summer 2016 (7-day calibration)
    # We want 3 distinct buildings with complete forecast data
    chunks = []
    # Read only Summer 2016, 7d history to minimize memory
    with open(predictions_path, "r", encoding="utf-8") as f:
        import csv
        reader = csv.DictReader(f)
        for r in reader:
            if r["season"] == "Summer 2016" and r["history_days"] == "7":
                chunks.append(r)

    df_sample = pd.DataFrame(chunks)
    if df_sample.empty:
        print("No matching rows for Figure 3 sample.")
        return

    df_sample["actual"] = pd.to_numeric(df_sample["actual"], errors="coerce")
    df_sample["predicted"] = pd.to_numeric(df_sample["predicted"], errors="coerce")
    df_sample["timestamp"] = pd.to_datetime(df_sample["timestamp"])

    # Find 3 buildings with valid predictions in both Model A and Model B
    buildings_a = set(df_sample[df_sample["model"] == "Model A"]["building_id"])
    buildings_b = set(df_sample[df_sample["model"] == "Model B"]["building_id"])
    valid_buildings = sorted(list(buildings_a.intersection(buildings_b)))

    # Select 3 buildings from distinct sites
    selected_b_ids = []
    seen_sites = set()
    for b in valid_buildings:
        site = b.split("_")[0]
        if site not in seen_sites and len(selected_b_ids) < 3:
            # Check completeness
            b_df = df_sample[df_sample["building_id"] == b]
            if b_df["predicted"].notna().sum() >= 168 * 2:
                selected_b_ids.append(b)
                seen_sites.add(site)

    if len(selected_b_ids) < 3:
        selected_b_ids = valid_buildings[:3]

    fig, axes = plt.subplots(len(selected_b_ids), 1, figsize=(15, 3.5 * len(selected_b_ids)), sharex=False)
    if len(selected_b_ids) == 1:
        axes = [axes]

    for idx, b_id in enumerate(selected_b_ids):
        ax = axes[idx]
        b_data = df_sample[df_sample["building_id"] == b_id]

        actual_series = b_data[b_data["model"] == "Model A"].sort_values("timestamp")
        pred_a = b_data[b_data["model"] == "Model A"].sort_values("timestamp")
        pred_b = b_data[b_data["model"] == "Model B"].sort_values("timestamp")

        hours = np.arange(len(actual_series))

        ax.plot(hours, actual_series["actual"].values, label="Actual Ground Truth", color="black", linewidth=1.8, alpha=0.85)
        ax.plot(hours, pred_a["predicted"].values, label="Model A (Global Baseline)", color=COLOR_MODEL_A, linestyle="--", linewidth=1.6)
        ax.plot(hours, pred_b["predicted"].values, label="Model B (kNN Donor Transfer)", color=COLOR_MODEL_B, linewidth=2.0)

        site_name = b_id.split("_")[0]
        ax.set_title(f"Target Building: {b_id} (Site: {site_name}) — Summer 2016 Horizon (7d Calibration)")
        ax.set_ylabel("Power Demand (kWh)")
        ax.set_xlabel("Horizon Hour (0 to 167: Mon 00:00 to Sun 23:00)")
        ax.set_xlim(0, 167)
        ax.legend(loc="upper right", frameon=True)
        ax.grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    output_path = OUTPUT_DIR / "figure3_forecast_overlays.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {output_path}")


def generate_figure4_distribution_deltas(metrics_df: pd.DataFrame):
    """Figure 4: Summary Table Heatmap of Percentage Improvements."""
    print("Generating Figure 4: Relative Improvement Heatmap...")
    df = metrics_df.copy()
    # Compute percentage MAE reduction: 100 * (Model A - Model B) / Model A
    df["mae_reduction_pct"] = 100.0 * (df["model_a_median_mae"] - df["model_b_median_mae"]) / df["model_a_median_mae"]

    pivot_pct = df.pivot(index="season", columns="history_days", values="mae_reduction_pct")
    pivot_pct = pivot_pct.reindex(["Summer 2016", "Autumn 2016", "Winter 2017", "Spring 2017"])

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.heatmap(
        pivot_pct,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        cbar_kws={"label": "Median MAE Reduction (%)"},
        ax=ax,
        linewidths=1.0,
        linecolor="white",
        annot_kws={"size": 13, "weight": "bold"},
    )
    ax.set_title("Relative Median MAE Reduction: Model B over Model A Baseline (%)", pad=15)
    ax.set_xlabel("Sparse Calibration Length (Days)")
    ax.set_ylabel("Seasonal Forecast Origin")
    ax.set_xticklabels([f"{d} Days" for d in pivot_pct.columns])

    plt.tight_layout()
    output_path = OUTPUT_DIR / "figure4_relative_improvement_heatmap.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {output_path}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if not METRICS_PATH.exists():
        print(f"Error: {METRICS_PATH} not found.")
        sys.exit(1)

    metrics_df = pd.read_csv(METRICS_PATH)
    generate_figure1_error_comparison(metrics_df)
    generate_figure2_forest_plot(metrics_df)
    generate_figure3_forecast_overlays(PREDICTIONS_PATH)
    generate_figure4_distribution_deltas(metrics_df)
    print("\nAll publication-quality figures successfully generated in visualizations/!")


if __name__ == "__main__":
    main()
