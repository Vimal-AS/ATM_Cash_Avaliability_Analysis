"""
ATM Cash Availability Analysis - Exploratory Data Analysis (EDA) Pipeline
========================================================================
Author: Senior Data Engineering Team
Purpose: Conducts in-depth exploratory data analysis on cleaned ATM logs,
         evaluates withdrawal patterns, identifies cash depletion risks,
         and generates publication-quality Matplotlib & Seaborn visualizations.
"""

import os
import sys
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend safe for all environments
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure UTF-8 support on Windows terminal
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


# Prototype classification thresholds
THRESHOLD_CRITICAL = 5000
THRESHOLD_LOW = 12000


def load_cleaned_data(filepath: str) -> pd.DataFrame:
    """Loads cleaned ATM operational dataset."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(
            f"Cleaned dataset not found at '{filepath}'. Please run data_cleaning.py first."
        )
    df = pd.read_csv(filepath)
    df["Date"] = pd.to_datetime(df["Date"])
    df["DateTime"] = pd.to_datetime(df["DateTime"])
    return df


def run_comprehensive_eda(
    input_csv: str,
    output_charts_dir: str = None,
    show_plots: bool = False
) -> dict:
    """
    Executes end-to-end statistical analysis and chart generation.

    Parameters:
    -----------
    input_csv : str, path to cleaned CSV dataset
    output_charts_dir : str, path to directory where PNG charts will be saved
    show_plots : bool, whether to call plt.show() during execution

    Returns:
    --------
    dict containing computed analytical summaries
    """
    df = load_cleaned_data(input_csv)

    if output_charts_dir:
        os.makedirs(output_charts_dir, exist_ok=True)

    # Configure plotting aesthetics
    sns.set_theme(style="whitegrid", palette="muted")
    plt.rcParams.update({
        "font.family": "sans-serif",
        "figure.titlesize": 14,
        "axes.titlesize": 12,
        "axes.labelsize": 11,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
    })

    results = {}

    print("\n" + "=" * 75)
    print("      ATM CASH AVAILABILITY ANALYSIS - EXPLORATORY DATA ANALYSIS (EDA)")
    print("=" * 75)

    # 1. Total Cash Withdrawals by ATM
    atm_withdrawals = df.groupby(["ATM_ID", "Location"])["Withdrawals"].agg(["sum", "mean", "count"]).reset_index()
    atm_withdrawals.columns = ["ATM_ID", "Location", "Total_Withdrawals", "Avg_Per_Slot", "Transactions"]
    atm_withdrawals = atm_withdrawals.sort_values(by="Total_Withdrawals", ascending=False)
    results["atm_withdrawals"] = atm_withdrawals

    print("\n[1] TOTAL WITHDRAWALS BY ATM:")
    print("-" * 75)
    for _, row in atm_withdrawals.iterrows():
        print(f"  • {row['ATM_ID']} ({row['Location']}): ₹{row['Total_Withdrawals']:,.2f} | Avg/slot: ₹{row['Avg_Per_Slot']:,.2f}")

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=atm_withdrawals, x="ATM_ID", y="Total_Withdrawals", hue="ATM_ID", palette="Blues_r", legend=False, ax=ax)
    ax.set_title("Total Cash Withdrawals by ATM (30 Days)", weight="bold")
    ax.set_xlabel("ATM Identifier")
    ax.set_ylabel("Total Withdrawals (₹)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"₹{x*1e-5:.1f}L"))
    plt.tight_layout()
    if output_charts_dir:
        fig.savefig(os.path.join(output_charts_dir, "01_atm_withdrawals.png"), dpi=300)
    if show_plots:
        plt.show()
    plt.close(fig)

    # 2. Total Withdrawals by Location
    loc_withdrawals = df.groupby("Location")["Withdrawals"].sum().sort_values(ascending=False).reset_index()
    results["loc_withdrawals"] = loc_withdrawals

    print("\n[2] TOTAL WITHDRAWALS BY LOCATION:")
    print("-" * 75)
    for _, row in loc_withdrawals.iterrows():
        print(f"  • {row['Location']:<30} : ₹{row['Withdrawals']:,.2f}")

    fig, ax = plt.subplots(figsize=(11, 5))
    sns.barplot(data=loc_withdrawals, y="Location", x="Withdrawals", hue="Location", palette="crest", legend=False, ax=ax)
    ax.set_title("Cash Demand Distribution Across ATM Locations", weight="bold")
    ax.set_xlabel("Total Withdrawals (₹)")
    ax.set_ylabel("Location Category")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"₹{x*1e-5:.1f}L"))
    plt.tight_layout()
    if output_charts_dir:
        fig.savefig(os.path.join(output_charts_dir, "02_location_withdrawals.png"), dpi=300)
    if show_plots:
        plt.show()
    plt.close(fig)

    # 3. Peak Withdrawal Time Analysis
    time_demand = df.groupby("Time")["Withdrawals"].agg(["sum", "mean"]).reset_index()
    time_demand = time_demand.sort_values(by="Time")
    peak_time_row = time_demand.loc[time_demand["sum"].idxmax()]
    results["time_demand"] = time_demand
    results["peak_time"] = peak_time_row["Time"]

    print("\n[3] WITHDRAWAL INTENSITY BY TIME OF DAY:")
    print("-" * 75)
    for _, row in time_demand.iterrows():
        print(f"  • Slot {row['Time']} | Total: ₹{row['sum']:,.2f} | Average: ₹{row['mean']:,.2f}")
    print(f"  >>> PEAK WITHDRAWAL SLOT: {peak_time_row['Time']} with ₹{peak_time_row['sum']:,.2f} total demand.")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.lineplot(data=time_demand, x="Time", y="sum", marker="o", color="#d95f02", linewidth=2.5, markersize=8, ax=ax)
    ax.set_title("Aggregated Withdrawal Volume by Observation Slot", weight="bold")
    ax.set_xlabel("Observation Timestamp (HH:MM)")
    ax.set_ylabel("Total Demand (₹)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"₹{x*1e-5:.1f}L"))
    plt.tight_layout()
    if output_charts_dir:
        fig.savefig(os.path.join(output_charts_dir, "03_hourly_demand.png"), dpi=300)
    if show_plots:
        plt.show()
    plt.close(fig)

    # 4. Day-wise Withdrawal Demand
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    day_demand = df.groupby("Day_Name")["Withdrawals"].agg(["sum", "mean"]).reindex(day_order).reset_index()
    results["day_demand"] = day_demand

    print("\n[4] DAY-WISE WITHDRAWAL DEMAND (WEEKLY PATTERN):")
    print("-" * 75)
    for _, row in day_demand.iterrows():
        print(f"  • {row['Day_Name']:<10} : Total ₹{row['sum']:,.2f} | Mean per slot: ₹{row['mean']:,.2f}")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    sns.barplot(data=day_demand, x="Day_Name", y="sum", hue="Day_Name", palette="magma", legend=False, ax=ax)
    ax.set_title("Weekly Withdrawal Demand Profile (Day of Week)", weight="bold")
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Aggregate Withdrawals (₹)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"₹{x*1e-5:.1f}L"))
    plt.tight_layout()
    if output_charts_dir:
        fig.savefig(os.path.join(output_charts_dir, "04_daywise_demand.png"), dpi=300)
    if show_plots:
        plt.show()
    plt.close(fig)

    # 5. ATMs with Low and Critical Cash Observations
    cash_status_counts = pd.crosstab(df["ATM_ID"], df["Cash_Status"], margins=False).fillna(0)
    for col in ["Critical", "Low", "Sufficient"]:
        if col not in cash_status_counts.columns:
            cash_status_counts[col] = 0
    cash_status_counts["Total_Vulnerable"] = cash_status_counts["Critical"] + cash_status_counts["Low"]
    cash_status_counts = cash_status_counts.sort_values(by=["Critical", "Low"], ascending=False).reset_index()
    results["cash_status_counts"] = cash_status_counts

    print("\n[5] ATM CASH AVAILABILITY & SHORTAGE ALERT AUDIT:")
    print("-" * 75)
    for _, row in cash_status_counts.iterrows():
        print(f"  • {row['ATM_ID']} -> Critical: {int(row['Critical']):2d} | Low: {int(row['Low']):2d} | Sufficient: {int(row['Sufficient']):3d} | At-Risk Total: {int(row['Total_Vulnerable'])}")

    fig, ax = plt.subplots(figsize=(10, 5))
    status_df_plot = cash_status_counts.melt(id_vars=["ATM_ID"], value_vars=["Critical", "Low", "Sufficient"], var_name="Status", value_name="Observations")
    palette_colors = {"Critical": "#e74c3c", "Low": "#f39c12", "Sufficient": "#2ecc71"}
    sns.barplot(data=status_df_plot, x="ATM_ID", y="Observations", hue="Status", palette=palette_colors, ax=ax)
    ax.set_title("Distribution of Cash Availability Status per ATM", weight="bold")
    ax.set_xlabel("ATM Identifier")
    ax.set_ylabel("Count of Observations")
    plt.legend(title="Cash Status")
    plt.tight_layout()
    if output_charts_dir:
        fig.savefig(os.path.join(output_charts_dir, "05_cash_status_breakdown.png"), dpi=300)
    if show_plots:
        plt.show()
    plt.close(fig)

    # 6. Average Remaining Cash by ATM
    avg_remaining = df.groupby(["ATM_ID", "Location"])["Remaining_Cash"].agg(["mean", "min", "max"]).reset_index()
    avg_remaining.columns = ["ATM_ID", "Location", "Avg_Remaining", "Min_Recorded", "Max_Recorded"]
    avg_remaining = avg_remaining.sort_values(by="Avg_Remaining", ascending=True)
    results["avg_remaining"] = avg_remaining

    print("\n[6] AVERAGE REMAINING CASH LIQUIDITY BY ATM:")
    print("-" * 75)
    for _, row in avg_remaining.iterrows():
        print(f"  • {row['ATM_ID']} ({row['Location']}): Avg ₹{row['Avg_Remaining']:,.2f} | Min ₹{row['Min_Recorded']:,.2f} | Max ₹{row['Max_Recorded']:,.2f}")

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=avg_remaining, x="ATM_ID", y="Avg_Remaining", hue="ATM_ID", palette="viridis", legend=False, ax=ax)
    ax.axhline(THRESHOLD_LOW, color="orange", linestyle="--", linewidth=1.5, label="Low Threshold (₹12,000)")
    ax.axhline(THRESHOLD_CRITICAL, color="red", linestyle="--", linewidth=1.5, label="Critical Threshold (₹5,000)")
    ax.set_title("Average Buffer Cash Remaining per ATM", weight="bold")
    ax.set_xlabel("ATM Identifier")
    ax.set_ylabel("Average Remaining Cash (₹)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"₹{x*1e-3:.0f}k"))
    ax.legend()
    plt.tight_layout()
    if output_charts_dir:
        fig.savefig(os.path.join(output_charts_dir, "06_avg_remaining_cash.png"), dpi=300)
    if show_plots:
        plt.show()
    plt.close(fig)

    # 7. Cash Replenishment Frequency
    replenish_summary = df.groupby("ATM_ID").agg(
        Replenishment_Events=("Replenishment_Flag", "sum"),
        Total_Cash_Injected=("Cash_Replenished", "sum"),
        Avg_Injection=("Cash_Replenished", lambda x: x[x > 0].mean() if (x > 0).any() else 0.0)
    ).reset_index().sort_values(by="Replenishment_Events", ascending=False)
    results["replenish_summary"] = replenish_summary

    print("\n[7] CASH REPLENISHMENT FREQUENCY & CAPITAL INJECTIONS:")
    print("-" * 75)
    for _, row in replenish_summary.iterrows():
        print(f"  • {row['ATM_ID']} -> {int(row['Replenishment_Events'])} replenishment runs | Total Injected: ₹{row['Total_Cash_Injected']:,.2f}")

    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.barplot(data=replenish_summary, x="ATM_ID", y="Replenishment_Events", hue="ATM_ID", palette="coolwarm", legend=False, ax=ax)
    ax.set_title("Cash Replenishment Intervention Count by ATM", weight="bold")
    ax.set_xlabel("ATM Identifier")
    ax.set_ylabel("Replenishment Interventions")
    plt.tight_layout()
    if output_charts_dir:
        fig.savefig(os.path.join(output_charts_dir, "07_replenishment_analysis.png"), dpi=300)
    if show_plots:
        plt.show()
    plt.close(fig)

    # 8. Daily Withdrawal Trend
    daily_trend = df.groupby("Date")["Withdrawals"].sum().reset_index()
    results["daily_trend"] = daily_trend

    print("\n[8] 30-DAY NETWORK WITHDRAWAL TREND:")
    print("-" * 75)
    print(f"  • Network Total Withdrawals : ₹{daily_trend['Withdrawals'].sum():,.2f}")
    print(f"  • Daily Average Withdrawals  : ₹{daily_trend['Withdrawals'].mean():,.2f}")
    print(f"  • Peak Withdrawal Day        : {daily_trend.loc[daily_trend['Withdrawals'].idxmax(), 'Date'].strftime('%Y-%m-%d')} (₹{daily_trend['Withdrawals'].max():,.2f})")

    fig, ax = plt.subplots(figsize=(12, 5))
    sns.lineplot(data=daily_trend, x="Date", y="Withdrawals", color="#2c3e50", marker="s", markersize=6, ax=ax)
    ax.set_title("Daily Overall Network Cash Withdrawal Trajectory", weight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Total Daily Withdrawals (₹)")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"₹{x*1e-5:.1f}L"))
    plt.xticks(rotation=45)
    plt.tight_layout()
    if output_charts_dir:
        fig.savefig(os.path.join(output_charts_dir, "08_daily_trend.png"), dpi=300)
    if show_plots:
        plt.show()
    plt.close(fig)

    print("=" * 75)
    print(f"[EDA Complete] Visualizations saved to: {output_charts_dir}")
    print("=" * 75 + "\n")

    return results


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    cleaned_data_path = os.path.join(script_dir, "data", "atm_cash_availability_cleaned.csv")
    charts_output_dir = os.path.join(script_dir, "charts")
    run_comprehensive_eda(cleaned_data_path, charts_output_dir)
