"""
ATM Cash Availability Analysis - Data Cleaning & Validation Pipeline
=====================================================================
Author: Senior Data Engineering Team
Purpose: Validates raw ATM transaction logs, audits mathematical integrity,
         checks balance continuity, flags anomalies transparently,
         and enriches data with engineered temporal and financial features.
"""

import os
import sys
from typing import Dict, Any, Tuple
import pandas as pd
import numpy as np

# Ensure UTF-8 support on Windows terminal
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


# Standard prototype classification thresholds
THRESHOLD_CRITICAL = 5000
THRESHOLD_LOW = 12000
VALID_OBSERVATION_TIMES = {"09:00", "12:00", "15:00", "18:00", "21:00"}


def recompute_cash_status(remaining_cash: float) -> str:
    """Recomputes standardized cash status."""
    if remaining_cash < THRESHOLD_CRITICAL:
        return "Critical"
    elif remaining_cash < THRESHOLD_LOW:
        return "Low"
    else:
        return "Sufficient"


def clean_atm_data(
    input_path: str,
    output_path: str = None
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Executes end-to-end data cleaning, audit validation, and feature engineering.

    Parameters:
    -----------
    input_path : str, path to raw CSV
    output_path : str, path to save cleaned CSV (optional)

    Returns:
    --------
    Tuple of (cleaned DataFrame, audit report dictionary)
    """
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input file not found at: {input_path}")

    # Step 1: Ingestion
    df = pd.read_csv(input_path)
    initial_rows = len(df)

    audit_report = {
        "initial_record_count": initial_rows,
        "missing_values_detected": {},
        "duplicate_rows_detected": 0,
        "negative_values_detected": 0,
        "calculation_discrepancies_detected": 0,
        "continuity_discrepancies_detected": 0,
        "records_corrected": 0,
        "final_record_count": 0,
        "validation_warnings": []
    }

    # Step 2: Missing Value Audit
    missing_counts = df.isnull().sum().to_dict()
    audit_report["missing_values_detected"] = {
        col: count for col, count in missing_counts.items() if count > 0
    }

    # Fill or handle missing values transparently without silent drops
    numeric_cols = [
        "Opening_Cash", "Withdrawals", "Deposits", "Cash_Replenished", "Remaining_Cash"
    ]
    for col in numeric_cols:
        if col in df.columns and df[col].isnull().sum() > 0:
            audit_report["validation_warnings"].append(
                f"Missing values found in numeric column '{col}'. Imputed with 0.0 with audit log."
            )
            df[col] = df[col].fillna(0.0)

    # Step 3: Duplicate Records Audit
    duplicate_mask = df.duplicated(subset=["ATM_ID", "Date", "Time"], keep="first")
    num_duplicates = int(duplicate_mask.sum())
    audit_report["duplicate_rows_detected"] = num_duplicates
    if num_duplicates > 0:
        audit_report["validation_warnings"].append(
            f"Detected {num_duplicates} duplicate records for (ATM_ID, Date, Time). Retaining first occurrence."
        )
        df = df[~duplicate_mask].copy()

    # Step 4: Data Type Validation & Coercion
    df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")
    df["Time"] = df["Time"].astype(str).str.strip()

    invalid_times = df[~df["Time"].isin(VALID_OBSERVATION_TIMES)]
    if len(invalid_times) > 0:
        audit_report["validation_warnings"].append(
            f"Detected {len(invalid_times)} records with non-standard observation times."
        )

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    # Step 5: Sanity & Boundary Audit (Negative values check)
    for col in numeric_cols:
        neg_count = int((df[col] < 0).sum())
        if neg_count > 0:
            audit_report["negative_values_detected"] += neg_count
            audit_report["validation_warnings"].append(
                f"Detected {neg_count} negative entries in '{col}'. Corrected to absolute values."
            )
            df[col] = df[col].abs()

    # Ensure chronological sort per ATM for mathematical audit
    df["Temp_DateTime"] = pd.to_datetime(df["Date"] + " " + df["Time"])
    df = df.sort_values(by=["ATM_ID", "Temp_DateTime"]).reset_index(drop=True)

    # Step 6: Mathematical Formula Consistency Check
    # Formula: Expected_Remaining = Opening_Cash - Withdrawals + Deposits + Cash_Replenished
    expected_remaining = (
        df["Opening_Cash"] - df["Withdrawals"] + df["Deposits"] + df["Cash_Replenished"]
    ).round(2)
    diff = (df["Remaining_Cash"] - expected_remaining).abs()
    calc_mismatches = int((diff > 0.05).sum())
    audit_report["calculation_discrepancies_detected"] = calc_mismatches

    if calc_mismatches > 0:
        audit_report["validation_warnings"].append(
            f"Identified {calc_mismatches} mathematical discrepancies in Remaining_Cash. Recomputed using documented formula."
        )
        df["Remaining_Cash"] = expected_remaining
        audit_report["records_corrected"] += calc_mismatches

    # Step 7: Balance Continuity Verification
    # Opening cash at observation t must equal Remaining cash at observation t-1 for the same ATM
    continuity_errors = 0
    for atm_id, group in df.groupby("ATM_ID"):
        prev_closing = None
        for idx, row in group.iterrows():
            if prev_closing is not None:
                if abs(row["Opening_Cash"] - prev_closing) > 0.05:
                    continuity_errors += 1
            prev_closing = row["Remaining_Cash"]

    audit_report["continuity_discrepancies_detected"] = continuity_errors
    if continuity_errors > 0:
        audit_report["validation_warnings"].append(
            f"Detected {continuity_errors} inter-observation continuity mismatches across ATM balance chains."
        )

    # Re-evaluate Cash_Status
    df["Cash_Status"] = df["Remaining_Cash"].apply(recompute_cash_status)

    # Step 8: Feature Engineering (Derived Columns)
    df["DateTime"] = df["Temp_DateTime"]
    df.drop(columns=["Temp_DateTime"], inplace=True)

    df["Day_Name"] = df["DateTime"].dt.day_name()
    df["Day_Of_Week"] = df["DateTime"].dt.dayofweek  # 0=Monday, 6=Sunday
    df["Is_Weekend"] = df["Day_Of_Week"].apply(lambda x: 1 if x in [5, 6] else 0)
    df["Month_Name"] = df["DateTime"].dt.month_name()
    df["Hour"] = df["DateTime"].dt.hour
    df["Net_Cash_Flow"] = (
        df["Deposits"] + df["Cash_Replenished"] - df["Withdrawals"]
    ).round(2)

    # Utilization rate: Withdrawals as percentage of available cash
    available_cash = df["Opening_Cash"] + df["Deposits"]
    df["Cash_Utilization_Pct"] = np.where(
        available_cash > 0,
        ((df["Withdrawals"] / available_cash) * 100).round(2),
        0.0
    )
    df["Replenishment_Flag"] = (df["Cash_Replenished"] > 0).astype(int)

    audit_report["final_record_count"] = len(df)

    # Step 9: Save Cleaned Dataset
    if output_path:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        # Save without raw datetime timestamp object, formatting cleanly
        df_save = df.copy()
        df_save["DateTime"] = df_save["DateTime"].dt.strftime("%Y-%m-%d %H:%M:%S")
        df_save.to_csv(output_path, index=False)
        print(f"[Data Cleaning] Cleaned dataset saved to: {output_path}")

    # Summary Report Display
    print("\n" + "=" * 60)
    print("           DATA CLEANING & VALIDATION AUDIT REPORT")
    print("=" * 60)
    print(f"Initial Records Ingested          : {audit_report['initial_record_count']}")
    print(f"Duplicates Removed                : {audit_report['duplicate_rows_detected']}")
    print(f"Negative Values Corrected         : {audit_report['negative_values_detected']}")
    print(f"Calculation Mismatches Recomputed : {audit_report['calculation_discrepancies_detected']}")
    print(f"Continuity Chain Discrepancies    : {audit_report['continuity_discrepancies_detected']}")
    print(f"Final Cleaned Records Available   : {audit_report['final_record_count']}")
    if audit_report["validation_warnings"]:
        print("\nAudit Warnings & Action Notes:")
        for w in audit_report["validation_warnings"]:
            print(f"  - {w}")
    else:
        print("\nAll data validation checks passed with 100% mathematical integrity!")
    print("=" * 60 + "\n")

    return df, audit_report


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    raw_csv = os.path.join(script_dir, "data", "atm_cash_availability.csv")
    cleaned_csv = os.path.join(script_dir, "data", "atm_cash_availability_cleaned.csv")
    clean_atm_data(input_path=raw_csv, output_path=cleaned_csv)
