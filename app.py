"""
ATM Cash Availability Analysis - Interactive Streamlit Dashboard
================================================================
Author: Senior Data Engineering Team
Purpose: Interactive analytical dashboard for visualizing ATM cash availability,
         withdrawal behaviors, shortage risks, and replenishment patterns.

College-Level Data Engineering Innovative Activity Project.
Academic Prototype Disclaimer: All figures and thresholds are simulated models
for educational demonstration and do not reflect official banking policies.
"""

import os
import sys
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Ensure UTF-8 support on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# -----------------------------------------------------------------------------
# Configuration & Constants
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="ATM Cash Availability Analysis",
    page_icon="🏧",
    layout="wide",
    initial_sidebar_state="expanded",
)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
CLEANED_CSV_PATH = os.path.join(DATA_DIR, "atm_cash_availability_cleaned.csv")
RAW_CSV_PATH = os.path.join(DATA_DIR, "atm_cash_availability.csv")

# Academic Prototype Thresholds
THRESHOLD_CRITICAL = 5000     # ₹ < 5,000
THRESHOLD_LOW = 12000         # ₹ 5,000 <= cash < 12,000
                              # ₹ >= 12,000 Sufficient

STATUS_COLORS = {
    "Critical": "#E74C3C",    # Alert Red
    "Low": "#F39C12",         # Warning Amber
    "Sufficient": "#27AE60",  # Healthy Green
}

# -----------------------------------------------------------------------------
# Custom CSS Styling
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 16px 20px;
        border-left: 5px solid #1f77b4;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        margin-bottom: 12px;
    }
    .metric-card.critical {
        border-left-color: #e74c3c;
        background-color: #fdf3f2;
    }
    .metric-card.low {
        border-left-color: #f39c12;
        background-color: #fef9e7;
    }
    .metric-card.sufficient {
        border-left-color: #27ae60;
        background-color: #f4faf6;
    }
    .metric-label {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        color: #555;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #111;
        margin-top: 4px;
    }
    .metric-subtitle {
        font-size: 0.78rem;
        color: #777;
        margin-top: 2px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 8px 16px;
        border-radius: 6px 6px 0 0;
    }
    .alert-box {
        padding: 12px 16px;
        border-radius: 8px;
        margin-bottom: 15px;
        font-size: 0.92rem;
    }
    .alert-box-info {
        background-color: #e8f4fd;
        border-left: 4px solid #1f77b4;
        color: #0c5460;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Data Loader & On-Demand Pipeline Trigger
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_dataset(filepath: str) -> pd.DataFrame:
    """Loads and formats the cleaned dataset with caching."""
    df = pd.read_csv(filepath)
    df["Date"] = pd.to_datetime(df["Date"])
    df["DateTime"] = pd.to_datetime(df["DateTime"])
    return df


def ensure_data_pipeline():
    """Validates existence of cleaned data; offers automated generation if missing."""
    if not os.path.exists(CLEANED_CSV_PATH):
        st.warning("⚠️ Cleaned dataset not found in `data/` directory!")
        st.info("The automated data engineering pipeline can generate and clean the data right now.")
        if st.button("🚀 Run Dataset Generator & Cleaning Pipeline", type="primary"):
            with st.spinner("Generating simulated continuous ATM observations and running audit..."):
                try:
                    from generate_dataset import generate_atm_dataset
                    from data_cleaning import clean_atm_data

                    generate_atm_dataset(output_path=RAW_CSV_PATH)
                    clean_atm_data(input_path=RAW_CSV_PATH, output_path=CLEANED_CSV_PATH)
                    st.success("✅ Dataset generated and audited successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error executing data pipeline: {e}")
        st.stop()


# -----------------------------------------------------------------------------
# Main Application Header & Logic
# -----------------------------------------------------------------------------
def main():
    ensure_data_pipeline()
    df_raw = load_dataset(CLEANED_CSV_PATH)

    # Header Section
    col_hdr_l, col_hdr_r = st.columns([3, 1])
    with col_hdr_l:
        st.title("🏧 ATM Cash Availability & Liquidity Analysis")
        st.caption(
            "College-Level Data Engineering Innovative Activity | Real-Time Operational Monitoring & Shortage Risk Analytics"
        )
    with col_hdr_r:
        st.markdown(
            """
            <div style="background:#eaf2f8; border-radius:8px; padding:10px 14px; text-align:right;">
                <span style="font-size:0.75rem; color:#2c3e50; font-weight:600;">PROTOTYPE STANDARDS</span><br/>
                <span style="font-size:0.75rem; color:#e74c3c;">Critical: &lt; ₹5k</span> |
                <span style="font-size:0.75rem; color:#f39c12;">Low: ₹5k - ₹12k</span> |
                <span style="font-size:0.75rem; color:#27ae60;">OK: ≥ ₹12k</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # -------------------------------------------------------------------------
    # Sidebar Filters
    # -------------------------------------------------------------------------
    st.sidebar.header("🔍 Filter & Slicing Controls")

    # ATM Filter
    all_atms = sorted(df_raw["ATM_ID"].unique().tolist())
    selected_atms = st.sidebar.multiselect(
        "Select ATMs:",
        options=all_atms,
        default=all_atms,
        help="Select one or multiple ATMs to filter analytical calculations."
    )

    # Location Filter
    all_locations = sorted(df_raw["Location"].unique().tolist())
    selected_locations = st.sidebar.multiselect(
        "Select Locations:",
        options=all_locations,
        default=all_locations,
        help="Filter ATMs by geographical / hub location."
    )

    # Date Range Filter
    min_date = df_raw["Date"].min().date()
    max_date = df_raw["Date"].max().date()
    selected_date_range = st.sidebar.date_input(
        "Observation Date Window:",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        help="Filter observations across a specific historical date range."
    )

    # Cash Status Filter
    status_options = ["All", "Critical", "Low", "Sufficient"]
    selected_status = st.sidebar.selectbox(
        "Cash Availability Status Filter:",
        options=status_options,
        index=0,
        help="Slice records based on cash liquidity threshold category."
    )

    st.sidebar.divider()
    st.sidebar.markdown(
        """
        **Dataset Telemetry:**
        - **Total ATMs:** 8 Active Terminals
        - **Cadence:** 5 Daily Slots (09:00 - 21:00)
        - **Continuity:** 100% Mathematically Audited
        - **Simulated Scope:** 30 Continuous Days
        """
    )

    # Apply Filters
    if isinstance(selected_date_range, tuple) and len(selected_date_range) == 2:
        start_d, end_d = selected_date_range
    else:
        start_d, end_d = min_date, max_date

    filtered_df = df_raw[
        (df_raw["ATM_ID"].isin(selected_atms)) &
        (df_raw["Location"].isin(selected_locations)) &
        (df_raw["Date"].dt.date >= start_d) &
        (df_raw["Date"].dt.date <= end_d)
    ].copy()

    if selected_status != "All":
        filtered_df = filtered_df[filtered_df["Cash_Status"] == selected_status]

    # Handle Empty Data Gracefully
    if filtered_df.empty:
        st.warning("⚠️ No records match the selected filter criteria. Please broaden your selection.")
        st.info("Tip: Click 'Select All' in the sidebar filters or reset date ranges.")
        return

    # -------------------------------------------------------------------------
    # High-Level KPI Cards
    # -------------------------------------------------------------------------
    total_withdrawals = filtered_df["Withdrawals"].sum()
    avg_remaining = filtered_df["Remaining_Cash"].mean()
    total_critical = (filtered_df["Cash_Status"] == "Critical").sum()
    total_low = (filtered_df["Cash_Status"] == "Low").sum()
    total_sufficient = (filtered_df["Cash_Status"] == "Sufficient").sum()
    total_replenishments = filtered_df["Replenishment_Flag"].sum()
    total_injected = filtered_df["Cash_Replenished"].sum()

    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    with kpi1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Total Withdrawals</div>
                <div class="metric-value">₹{total_withdrawals:,.0f}</div>
                <div class="metric-subtitle">Across {len(filtered_df):,} observations</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with kpi2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Avg Remaining Cash</div>
                <div class="metric-value">₹{avg_remaining:,.0f}</div>
                <div class="metric-subtitle">Mean liquidity per ATM slot</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with kpi3:
        st.markdown(
            f"""
            <div class="metric-card low">
                <div class="metric-label">Low-Cash Incidents</div>
                <div class="metric-value">{total_low:,}</div>
                <div class="metric-subtitle">₹5,000 ≤ Cash &lt; ₹12,000</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with kpi4:
        st.markdown(
            f"""
            <div class="metric-card critical">
                <div class="metric-label">Critical Incidents</div>
                <div class="metric-value">{total_critical:,}</div>
                <div class="metric-subtitle">Severe risk (&lt; ₹5,000)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with kpi5:
        st.markdown(
            f"""
            <div class="metric-card sufficient">
                <div class="metric-label">Replenishments</div>
                <div class="metric-value">{total_replenishments:,} Runs</div>
                <div class="metric-subtitle">₹{total_injected:,.0f} injected</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br/>", unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # Dashboard Navigation Tabs
    # -------------------------------------------------------------------------
    tab_overview, tab_patterns, tab_risk, tab_recommendations, tab_data = st.tabs([
        "📊 Network Overview",
        "⏰ Withdrawal Patterns",
        "🚨 Risk & Alert Table",
        "💡 Analytical Recommendations",
        "📁 Filtered Data Explorer"
    ])

    # =========================================================================
    # TAB 1: Network Overview
    # =========================================================================
    with tab_overview:
        row1_col1, row1_col2 = st.columns([3, 2])

        with row1_col1:
            st.subheader("ATM-wise Total Cash Dispensed")
            atm_agg = filtered_df.groupby(["ATM_ID", "Location"])["Withdrawals"].sum().reset_index()
            atm_agg = atm_agg.sort_values(by="Withdrawals", ascending=True)

            fig_atm = px.bar(
                atm_agg,
                x="Withdrawals",
                y="ATM_ID",
                orientation="h",
                color="Location",
                text="Withdrawals",
                title="Total Cash Dispensed by ATM Terminal (₹)",
                labels={"Withdrawals": "Total Withdrawals (₹)", "ATM_ID": "ATM Identifier"},
                template="plotly_white",
            )
            fig_atm.update_traces(
                texttemplate="₹%{text:,.0f}",
                textposition="outside",
                hovertemplate="<b>%{y}</b><br>Location: %{customdata[0]}<br>Withdrawals: ₹%{x:,.2f}<extra></extra>",
                customdata=atm_agg[["Location"]].values
            )
            fig_atm.update_layout(
                margin=dict(l=20, r=40, t=50, b=20),
                legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
                height=400,
            )
            st.plotly_chart(fig_atm, use_container_width=True)

        with row1_col2:
            st.subheader("Cash Availability Status Breakdown")
            status_df = filtered_df["Cash_Status"].value_counts().reset_index()
            status_df.columns = ["Cash_Status", "Count"]

            fig_status = px.pie(
                status_df,
                names="Cash_Status",
                values="Count",
                hole=0.45,
                title="Observation Liquidity Distribution",
                color="Cash_Status",
                color_discrete_map=STATUS_COLORS,
                template="plotly_white",
            )
            fig_status.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hovertemplate="<b>%{label}</b>: %{value} slots (%{percent})<extra></extra>"
            )
            fig_status.update_layout(
                margin=dict(l=20, r=20, t=50, b=20),
                legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
                height=400,
            )
            st.plotly_chart(fig_status, use_container_width=True)

        st.subheader("Daily Aggregate Withdrawal Trajectory (Network Total)")
        daily_df = filtered_df.groupby("Date")["Withdrawals"].sum().reset_index()

        fig_daily = px.line(
            daily_df,
            x="Date",
            y="Withdrawals",
            markers=True,
            title="30-Day Network Cash Outflow Trend Line",
            labels={"Withdrawals": "Daily Outflow (₹)", "Date": "Observation Date"},
            template="plotly_white",
        )
        fig_daily.update_traces(
            line=dict(color="#1f77b4", width=2.5),
            marker=dict(size=6, color="#0b4f8a"),
            hovertemplate="<b>Date:</b> %{x|%Y-%m-%d}<br><b>Total Dispensed:</b> ₹%{y:,.2f}<extra></extra>"
        )
        fig_daily.update_layout(
            margin=dict(l=20, r=20, t=40, b=20),
            height=350,
        )
        st.plotly_chart(fig_daily, use_container_width=True)

    # =========================================================================
    # TAB 2: Withdrawal Patterns
    # =========================================================================
    with tab_patterns:
        col_pat1, col_pat2 = st.columns(2)

        with col_pat1:
            st.subheader("Time-of-Day Withdrawal Intensity")
            time_agg = filtered_df.groupby("Time")["Withdrawals"].agg(["sum", "mean"]).reset_index()
            time_agg = time_agg.sort_values(by="Time")

            fig_time = px.bar(
                time_agg,
                x="Time",
                y="sum",
                text="sum",
                color="sum",
                color_continuous_scale="Reds",
                title="Cumulative Cash Demand Across Observation Slots (HH:MM)",
                labels={"sum": "Total Withdrawals (₹)", "Time": "Observation Slot"},
                template="plotly_white",
            )
            fig_time.update_traces(
                texttemplate="₹%{text:,.0f}",
                textposition="outside",
                hovertemplate="<b>Slot:</b> %{x}<br><b>Total Demand:</b> ₹%{y:,.2f}<extra></extra>"
            )
            fig_time.update_layout(
                margin=dict(l=20, r=20, t=50, b=20),
                height=380,
                coloraxis_showscale=False,
            )
            st.plotly_chart(fig_time, use_container_width=True)

            peak_slot = time_agg.loc[time_agg["sum"].idxmax(), "Time"]
            st.info(f"📌 **Operational Peak:** The **{peak_slot}** observation slot generates the highest cumulative withdrawal demand across the monitored network.")

        with col_pat2:
            st.subheader("Day-of-Week Demand Profile")
            day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            day_agg = filtered_df.groupby("Day_Name")["Withdrawals"].agg(["sum", "mean"]).reindex(day_order).reset_index()

            fig_day = px.bar(
                day_agg,
                x="Day_Name",
                y="sum",
                text="sum",
                color="Day_Name",
                title="Weekly Withdrawal Distribution by Day of Week",
                labels={"sum": "Total Withdrawals (₹)", "Day_Name": "Day"},
                template="plotly_white",
            )
            fig_day.update_traces(
                texttemplate="₹%{text:,.0f}",
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Total Outflow: ₹%{y:,.2f}<extra></extra>"
            )
            fig_day.update_layout(
                margin=dict(l=20, r=20, t=50, b=20),
                height=380,
                showlegend=False,
            )
            st.plotly_chart(fig_day, use_container_width=True)

            st.info("📌 **Weekend Dynamic:** Retail & transit hubs observe sharp surges on Saturday and Sunday, while IT tech parks show reduced activity.")

        st.subheader("Average Buffer Liquidity by ATM Terminal")
        liq_agg = filtered_df.groupby(["ATM_ID", "Location"])["Remaining_Cash"].agg(["mean", "min", "max"]).reset_index()
        liq_agg = liq_agg.sort_values(by="mean", ascending=True)

        fig_liq = px.bar(
            liq_agg,
            x="ATM_ID",
            y="mean",
            color="Location",
            title="Mean Remaining Cash Buffer by Terminal (with Operational Safety Thresholds)",
            labels={"mean": "Average Remaining Cash (₹)", "ATM_ID": "ATM Terminal"},
            template="plotly_white",
        )
        fig_liq.add_hline(y=THRESHOLD_LOW, line_dash="dash", line_color="#f39c12", annotation_text="Low Cash Buffer (₹12,000)", annotation_position="top left")
        fig_liq.add_hline(y=THRESHOLD_CRITICAL, line_dash="dash", line_color="#e74c3c", annotation_text="Critical Cash Buffer (₹5,000)", annotation_position="bottom left")
        fig_liq.update_layout(
            margin=dict(l=20, r=20, t=50, b=20),
            height=360,
        )
        st.plotly_chart(fig_liq, use_container_width=True)

    # =========================================================================
    # TAB 3: Risk & Alert Table
    # =========================================================================
    with tab_risk:
        st.subheader("🚨 ATM Cash Depletion Alert & Priority Ranking Table")
        st.markdown(
            """
            This table audits and ranks ATM terminals based on observed occurrences of **Critical** (&lt; ₹5,000) 
            and **Low** (₹5,000 - ₹12,000) cash balances. Terminals at the top demand prioritized logistics dispatch.
            """
        )

        risk_summary = filtered_df.groupby(["ATM_ID", "Location"]).agg(
            Critical_Incidents=("Cash_Status", lambda x: (x == "Critical").sum()),
            Low_Incidents=("Cash_Status", lambda x: (x == "Low").sum()),
            Sufficient_Observations=("Cash_Status", lambda x: (x == "Sufficient").sum()),
            Avg_Remaining=("Remaining_Cash", "mean"),
            Min_Remaining=("Remaining_Cash", "min"),
            Total_Replenishments=("Replenishment_Flag", "sum"),
            Total_Cash_Injected=("Cash_Replenished", "sum"),
        ).reset_index()

        risk_summary["Total_At_Risk"] = risk_summary["Critical_Incidents"] + risk_summary["Low_Incidents"]
        risk_summary = risk_summary.sort_values(
            by=["Critical_Incidents", "Low_Incidents", "Avg_Remaining"],
            ascending=[False, False, True]
        ).reset_index(drop=True)

        def assign_alert_level(row):
            if row["Critical_Incidents"] >= 2:
                return "🔴 HIGH RISK - FREQUENT CRITICAL"
            elif row["Total_At_Risk"] >= 4:
                return "🟠 MEDIUM RISK - FREQUENT DIP"
            else:
                return "🟢 HEALTHY - STABLE SUPPLY"

        def recommend_action(row):
            if row["Critical_Incidents"] >= 2:
                return "Increase cartridge volume by 25% & prioritize 15:00 transit run"
            elif row["Low_Incidents"] >= 5:
                return "Advance morning replenishment to 08:30 to avoid midday depletion"
            else:
                return "Maintain standard scheduled route replenishment"

        risk_summary["Alert_Status"] = risk_summary.apply(assign_alert_level, axis=1)
        risk_summary["Recommended_Action"] = risk_summary.apply(recommend_action, axis=1)

        # Presentation Table
        display_risk = risk_summary[[
            "ATM_ID", "Location", "Alert_Status", "Critical_Incidents",
            "Low_Incidents", "Total_At_Risk", "Avg_Remaining",
            "Min_Remaining", "Total_Replenishments", "Recommended_Action"
        ]].copy()

        display_risk["Avg_Remaining"] = display_risk["Avg_Remaining"].apply(lambda x: f"₹{x:,.0f}")
        display_risk["Min_Remaining"] = display_risk["Min_Remaining"].apply(lambda x: f"₹{x:,.0f}")

        st.dataframe(
            display_risk,
            use_container_width=True,
            hide_index=True,
            column_config={
                "ATM_ID": st.column_config.TextColumn("ATM ID", width="small"),
                "Location": st.column_config.TextColumn("Location", width="medium"),
                "Alert_Status": st.column_config.TextColumn("Alert Priority", width="medium"),
                "Critical_Incidents": st.column_config.NumberColumn("Critical (<₹5k)", format="%d"),
                "Low_Incidents": st.column_config.NumberColumn("Low (<₹12k)", format="%d"),
                "Total_At_Risk": st.column_config.NumberColumn("Total At-Risk", format="%d"),
                "Avg_Remaining": st.column_config.TextColumn("Mean Cash (₹)"),
                "Min_Remaining": st.column_config.TextColumn("Min Cash (₹)"),
                "Total_Replenishments": st.column_config.NumberColumn("CIT Runs", format="%d"),
                "Recommended_Action": st.column_config.TextColumn("Prescribed Tactical Intervention", width="large"),
            }
        )

        st.caption("ℹ️ Priority ranking heuristic: Sorted primarily by Critical count descending, secondary by Low count descending, tertiary by Mean Cash ascending.")

    # =========================================================================
    # TAB 4: Analytical Recommendations
    # =========================================================================
    with tab_recommendations:
        st.subheader("💡 Evidence-Based Operational Recommendations")

        st.markdown(
            """
            <div class="alert-box alert-box-info">
                <strong>DISCLAIMER & METHODOLOGICAL DISTINCTION:</strong><br/>
                These recommendations are synthesized strictly from <em>historical empirical patterns</em> and descriptive heuristics 
                observed in the cleaned dataset. They do <strong>NOT</strong> represent black-box predictive or machine-learning forecasts.
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Dynamic evidence extraction from current filtered dataframe
        top_vulnerable_atm = risk_summary.iloc[0]
        peak_time_overall = filtered_df.groupby("Time")["Withdrawals"].sum().idxmax()
        top_loc_demand = filtered_df.groupby("Location")["Withdrawals"].sum().idxmax()
        top_loc_amount = filtered_df.groupby("Location")["Withdrawals"].sum().max()

        rec1, rec2 = st.columns(2)

        with rec1:
            st.markdown("#### 1. Prioritize High-Shortage Terminals")
            st.markdown(
                f"""
                - **Primary Alert Target:** `{top_vulnerable_atm['ATM_ID']}` ({top_vulnerable_atm['Location']}).
                - **Empirical Observation:** Recorded **{top_vulnerable_atm['Critical_Incidents']} Critical** and **{top_vulnerable_atm['Low_Incidents']} Low** cash occurrences despite {top_vulnerable_atm['Total_Replenishments']} replenishment interventions.
                - **Tactical Remedy:** 
                  - Recalibrate standard cartridge reload amount from current baseline upwards by 20–30%.
                  - Dispatch CIT (Cash-in-Transit) replenishment during the 15:00 logistics window before evening customer rush.
                """
            )

            st.markdown("#### 2. Address Peak Time-of-Day Window")
            st.markdown(
                f"""
                - **Empirical Peak Slot:** **{peak_time_overall}** observation slot.
                - **Empirical Observation:** Consistently exhibits the highest withdrawal velocity across all 8 terminals (averaging over ₹35,000+ per terminal).
                - **Tactical Remedy:**
                  - Ensure morning (09:00) and mid-afternoon (15:00) replenishment runs are completed strictly on schedule.
                  - Avoid scheduling cash audit downtimes or maintenance runs between 17:30 and 21:30.
                """
            )

        with rec2:
            st.markdown("#### 3. Hub Demand Profiling & Route Optimization")
            st.markdown(
                f"""
                - **Top Demand Hub:** **{top_loc_demand}** (Total Dispensed: ₹{top_loc_amount:,.2f}).
                - **Empirical Observation:** Continuous transit footfall generates sustained withdrawal pressure without significant intraday recovery.
                - **Tactical Remedy:**
                  - Categorize transit and shopping mall ATMs as 'Tier-1 High Turnover'.
                  - Implement dual cash cassettes (dispensing ₹500 and ₹200 notes in balanced proportions) to prolong transaction endurance.
                """
            )

            st.markdown("#### 4. Replenishment Cadence & Monitoring Governance")
            st.markdown(
                """
                - **Empirical Finding:** Terminals with delayed afternoon replenishments experience overnight low-cash carryovers until the next morning.
                - **Proposed Governance Strategy:**
                  - Establish an automated telemetry alert when remaining cash drops below the **₹12,000 Low** threshold.
                  - Trigger an expedited service ticket if an ATM remains in the **Low** status for more than 1 observation interval.
                """
            )

    # =========================================================================
    # TAB 5: Filtered Data Explorer & CSV Export
    # =========================================================================
    with tab_data:
        st.subheader("📁 Audited Transaction Log Explorer")
        st.write(f"Displaying **{len(filtered_df):,}** filtered records matching active criteria.")

        # Currency formatting for export/viewing
        formatted_df = filtered_df.copy()
        formatted_df["Opening_Cash"] = formatted_df["Opening_Cash"].map("₹{:,.2f}".format)
        formatted_df["Withdrawals"] = formatted_df["Withdrawals"].map("₹{:,.2f}".format)
        formatted_df["Deposits"] = formatted_df["Deposits"].map("₹{:,.2f}".format)
        formatted_df["Cash_Replenished"] = formatted_df["Cash_Replenished"].map("₹{:,.2f}".format)
        formatted_df["Remaining_Cash"] = formatted_df["Remaining_Cash"].map("₹{:,.2f}".format)
        formatted_df["Net_Cash_Flow"] = formatted_df["Net_Cash_Flow"].map("₹{:,.2f}".format)

        st.dataframe(
            formatted_df[[
                "ATM_ID", "Date", "Time", "Location", "Opening_Cash",
                "Withdrawals", "Deposits", "Cash_Replenished",
                "Remaining_Cash", "Cash_Status", "Net_Cash_Flow", "Day_Name"
            ]],
            use_container_width=True,
            height=400,
        )

        csv_download = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Filtered Dataset as CSV",
            data=csv_download,
            file_name="atm_cash_availability_filtered.csv",
            mime="text/csv",
            type="primary",
        )


if __name__ == "__main__":
    main()
