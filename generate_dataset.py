"""
ATM Cash Availability Analysis - Realistic Dataset Generator
=============================================================
Author: Senior Data Engineering Team
Purpose: Generates a realistic, continuous, multi-ATM operational dataset
         for simulated bank ATM networks.

DISCLAIMER:
This dataset is synthetically generated for academic demonstration and
educational purposes. It does NOT represent proprietary or real banking data.
"""

import os
import sys
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

# Ensure UTF-8 support on Windows terminal
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Configurable Thresholds (Prototype standards)
THRESHOLD_CRITICAL = 5000     # ₹ < 5,000 is Critical
THRESHOLD_LOW = 12000         # ₹ 5,000 <= cash < 12,000 is Low
                              # ₹ >= 12,000 is Sufficient

# ATM Network Master Configuration
ATM_CONFIGS = [
    {
        "atm_id": "ATM_001",
        "location": "Commercial Hub - MG Road",
        "initial_cash": 75000,
        "base_withdrawal": 28000,
        "base_deposit": 8000,
        "time_multipliers": {"09:00": 0.6, "12:00": 1.3, "15:00": 1.4, "18:00": 1.7, "21:00": 1.2},
        "weekend_factor": 1.35,
        "replenish_trigger": 18000,
        "replenish_amount": 90000,
        "transit_hours": ["09:00", "15:00"],  # Cash-In-Transit service windows
    },
    {
        "atm_id": "ATM_002",
        "location": "IT Tech Park - Whitefield",
        "initial_cash": 80000,
        "base_withdrawal": 31000,
        "base_deposit": 7000,
        "time_multipliers": {"09:00": 0.7, "12:00": 1.6, "15:00": 0.9, "18:00": 1.9, "21:00": 1.4},
        "weekend_factor": 0.35,  # Minimal weekend traffic
        "replenish_trigger": 20000,
        "replenish_amount": 95000,
        "transit_hours": ["09:00", "15:00"],
    },
    {
        "atm_id": "ATM_003",
        "location": "Railway Station - Central",
        "initial_cash": 85000,
        "base_withdrawal": 36000,
        "base_deposit": 9000,
        "time_multipliers": {"09:00": 1.3, "12:00": 1.2, "15:00": 1.4, "18:00": 1.6, "21:00": 1.5},
        "weekend_factor": 1.45,  # Weekend travel rush
        "replenish_trigger": 22000,
        "replenish_amount": 110000,
        "transit_hours": ["09:00", "15:00"],
    },
    {
        "atm_id": "ATM_004",
        "location": "Airport Terminal 1",
        "initial_cash": 90000,
        "base_withdrawal": 32000,
        "base_deposit": 8500,
        "time_multipliers": {"09:00": 1.2, "12:00": 1.1, "15:00": 1.2, "18:00": 1.4, "21:00": 1.3},
        "weekend_factor": 1.25,
        "replenish_trigger": 20000,
        "replenish_amount": 95000,
        "transit_hours": ["09:00", "15:00"],
    },
    {
        "atm_id": "ATM_005",
        "location": "Shopping Mall - Phoenix",
        "initial_cash": 70000,
        "base_withdrawal": 30000,
        "base_deposit": 10000,
        "time_multipliers": {"09:00": 0.4, "12:00": 1.1, "15:00": 1.6, "18:00": 2.1, "21:00": 1.9},
        "weekend_factor": 1.9,  # Heavy weekend shopping
        "replenish_trigger": 20000,
        "replenish_amount": 100000,
        "transit_hours": ["09:00", "15:00"],
    },
    {
        "atm_id": "ATM_006",
        "location": "Hospital Complex - Apollo",
        "initial_cash": 65000,
        "base_withdrawal": 24000,
        "base_deposit": 7500,
        "time_multipliers": {"09:00": 1.1, "12:00": 1.2, "15:00": 1.1, "18:00": 1.2, "21:00": 1.0},
        "weekend_factor": 1.0,
        "replenish_trigger": 16000,
        "replenish_amount": 75000,
        "transit_hours": ["09:00", "15:00"],
    },
    {
        "atm_id": "ATM_007",
        "location": "Residential Area - Indiranagar",
        "initial_cash": 60000,
        "base_withdrawal": 20000,
        "base_deposit": 6500,
        "time_multipliers": {"09:00": 1.3, "12:00": 0.8, "15:00": 0.8, "18:00": 1.4, "21:00": 1.2},
        "weekend_factor": 1.15,
        "replenish_trigger": 15000,
        "replenish_amount": 70000,
        "transit_hours": ["09:00", "15:00"],
    },
    {
        "atm_id": "ATM_008",
        "location": "University Campus - North",
        "initial_cash": 55000,
        "base_withdrawal": 16000,
        "base_deposit": 4500,
        "time_multipliers": {"09:00": 0.8, "12:00": 1.5, "15:00": 1.4, "18:00": 1.0, "21:00": 0.5},
        "weekend_factor": 0.3,
        "replenish_trigger": 14000,
        "replenish_amount": 60000,
        "transit_hours": ["09:00", "15:00"],
    },
]

OBSERVATION_TIMES = ["09:00", "12:00", "15:00", "18:00", "21:00"]


def determine_cash_status(remaining_cash: float) -> str:
    """Classifies ATM cash availability into standardized prototype categories."""
    if remaining_cash < THRESHOLD_CRITICAL:
        return "Critical"
    elif remaining_cash < THRESHOLD_LOW:
        return "Low"
    else:
        return "Sufficient"


def generate_atm_dataset(
    start_date: str = "2026-09-01",
    num_days: int = 30,
    random_seed: int = 42,
    output_path: str = None
) -> pd.DataFrame:
    """
    Generates a realistic, continuous ATM cash operational dataset.

    Rules strictly enforced:
    1. Continuity: Opening_Cash[t] == Remaining_Cash[t-1] for each ATM.
    2. Realism: Withdrawals cannot exceed total available cash (Opening_Cash + Deposits).
    3. Formula:
       Remaining_Cash = Opening_Cash - Withdrawals + Deposits + Cash_Replenished
    4. Replenishment: Realistically dispatched during CIT transit windows or emergency runs.
    """
    np.random.seed(random_seed)
    random.seed(random_seed)

    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    all_records = []

    for config in ATM_CONFIGS:
        atm_id = config["atm_id"]
        location = config["location"]
        current_cash = float(config["initial_cash"])
        replenishment_pending = False

        for day_idx in range(num_days):
            current_day = start_dt + timedelta(days=day_idx)
            date_str = current_day.strftime("%Y-%m-%d")
            is_weekend = current_day.weekday() in (5, 6)

            for time_str in OBSERVATION_TIMES:
                opening_cash = round(current_cash, 2)

                # Compute location-time adjusted demand
                time_mult = config["time_multipliers"].get(time_str, 1.0)
                weekend_mult = config["weekend_factor"] if is_weekend else 1.0

                # Normal random variance around base withdrawal
                rand_variation = np.random.normal(1.0, 0.16)
                demand_factor = max(0.25, time_mult * weekend_mult * rand_variation)

                raw_withdrawal = round(config["base_withdrawal"] * demand_factor, -2)
                raw_deposit = round(
                    max(500, config["base_deposit"] * (0.8 + 0.4 * np.random.rand())), -2
                )

                # Rule: Withdrawals cannot exceed currently available cash (Opening + Deposits)
                max_allowable_withdrawal = opening_cash + raw_deposit
                if raw_withdrawal > max_allowable_withdrawal:
                    withdrawals = float(max_allowable_withdrawal)
                else:
                    withdrawals = float(raw_withdrawal)

                deposits = float(raw_deposit)

                # Interim balance before potential cash replenishment
                interim_balance = opening_cash - withdrawals + deposits

                # Replenishment dispatch logic:
                # If balance is critically low, flag for next transit run.
                # Replenishment executes when CIT van arrives during scheduled transit windows (09:00, 15:00)
                # or emergency if cash drops below critical threshold.
                cash_replenished = 0.0

                if interim_balance < config["replenish_trigger"]:
                    replenishment_pending = True

                # Cash transit van arrives during scheduled logistics windows (09:00, 15:00)
                # If demand was severe, balance may drop into Critical (< ₹5,000) during late slots
                # Emergency CIT protocol is triggered if balance drops below ₹2,000.
                if (replenishment_pending and time_str in config["transit_hours"]) or interim_balance < 2000:
                    cash_replenished = float(config["replenish_amount"])
                    replenishment_pending = False

                # Exact documented accounting formula
                remaining_cash = round(
                    opening_cash - withdrawals + deposits + cash_replenished, 2
                )

                # Strict boundary guarantee: balance cannot be negative
                remaining_cash = max(0.0, remaining_cash)

                # Determine cash status based on standard thresholds
                cash_status = determine_cash_status(remaining_cash)

                record = {
                    "ATM_ID": atm_id,
                    "Date": date_str,
                    "Time": time_str,
                    "Location": location,
                    "Opening_Cash": opening_cash,
                    "Withdrawals": withdrawals,
                    "Deposits": deposits,
                    "Cash_Replenished": cash_replenished,
                    "Remaining_Cash": remaining_cash,
                    "Cash_Status": cash_status,
                }
                all_records.append(record)

                # The closing cash becomes the opening cash for the very next observation
                current_cash = remaining_cash

    df = pd.DataFrame(all_records)

    # Sort strictly by ATM_ID, Date, Time to maintain audit sequence
    df["DateTime_Sort"] = pd.to_datetime(df["Date"] + " " + df["Time"])
    df = df.sort_values(by=["ATM_ID", "DateTime_Sort"]).drop(columns=["DateTime_Sort"]).reset_index(drop=True)

    if output_path:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"[Dataset Generator] Successfully generated {len(df)} records across {len(ATM_CONFIGS)} ATMs.")
        print(f"[Dataset Generator] File saved to: {output_path}")

    return df


if __name__ == "__main__":
    # Standard output relative to current script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    target_csv = os.path.join(script_dir, "data", "atm_cash_availability.csv")
    generate_atm_dataset(output_path=target_csv)
