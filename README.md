# 🏧 ATM Cash Availability Analysis & Replenishment Optimization

> **College-Level Data Engineering Innovative Activity Project**  
> *A practical, end-to-end data pipeline and interactive analytics dashboard designed to monitor ATM cash liquidity, diagnose shortage vulnerabilities, and optimize replenishment schedules.*

---

## 📌 1. Project Overview

In commercial banking networks, maintaining optimal ATM cash availability is a critical operational balancing act. Running out of cash damages customer trust and incurs regulatory penalties, while overstocking ATMs ties up working capital and increases insurance risk. 

The **ATM Cash Availability Analysis** project builds a robust, reproducible, and beginner-friendly Data Engineering pipeline. It simulates 30 days of continuous multi-ATM cash telemetry across diverse urban hubs, cleans and validates transaction integrity, executes exploratory data analysis (EDA), and serves an interactive web dashboard via Streamlit and Plotly.

> [!NOTE]
> **Academic Prototype Notice**: All datasets and threshold classifications (`Critical < ₹5,000`, `Low ₹5,000 - ₹12,000`, `Sufficient ≥ ₹12,000`) are developed as academic simulation heuristics for educational demonstration and do not reflect proprietary bank policies.

---

## 🎯 2. Problem Statement & Objectives

### Problem Statement
Automated Teller Machines (ATMs) experience fluctuating customer demand driven by geographic location, day of the week, and time of day. Cash replenishment logistics (Cash-in-Transit / CIT vans) operate on scheduled routes rather than instantaneous dispatch. Without visibility into continuous cash balance trajectories, ATMs frequently experience stock-outs during peak evening and weekend rushes.

### Objectives
1. **Mathematical Balance Continuity**: Generate a realistic 1,200-record dataset for 8 ATMs over 30 days adhering strictly to accounting continuity (`Opening_Cash[t] = Remaining_Cash[t-1]`).
2. **Transparent Data Auditing**: Implement an automated data engineering pipeline to detect missing records, negative balances, formula mismatches, and continuity breaks without silent deletion.
3. **Exploratory Data Analysis**: Uncover peak demand hours, weekday vs. weekend patterns, and high-turnover geographic hubs using Matplotlib and Seaborn.
4. **Interactive Decision Dashboard**: Provide bank operations personnel with KPI metrics, dynamic time-series charts, and an ATM Alert Ranking Table in Streamlit.
5. **Operational Recommendations**: Deliver evidence-based tactical interventions to prioritize high-risk terminals and improve CIT route scheduling.

---

## 🛠️ 3. Technology Stack & Design Rationale

| Technology | Category | Role in Project | Rationale for Selection |
| :--- | :--- | :--- | :--- |
| **Python 3.10+** | Language | Core Execution Engine | Standard industry language for data engineering, high readability, rich library support. |
| **Pandas & NumPy** | Data Processing | Data Ingestion, Cleaning & Feature Engineering | Efficient vectorized operations, mathematical validation, temporal feature extraction. |
| **Matplotlib & Seaborn** | Static EDA | Publication-Ready Plotting | Standard statistical visualization libraries for headless report generation. |
| **Streamlit** | Web Framework | Interactive BI Dashboard | Pure Python rapid web dashboard framework; requires zero HTML/CSS/JS boilerplate. |
| **Plotly Express** | Visualization | Dynamic Web Charts | Interactive tooltips, zooming, panning, and modern responsive UI widgets. |
| **CSV** | Storage | Lightweight Local Data Store | Free, portable, human-readable format requiring no external database servers or credentials. |

---

## 🏗️ 4. Architecture & Data Engineering Workflow

```mermaid
flowchart TD
    A["Raw Data Generator<br/>(generate_dataset.py)"] -->|1,200 Records across 8 ATMs| B["Raw CSV Storage<br/>(data/atm_cash_availability.csv)"]
    B --> C["Data Cleaning & Validation Pipeline<br/>(data_cleaning.py)"]
    C -->|Continuity Verification & Feature Engineering| D["Cleaned CSV Storage<br/>(data/atm_cash_availability_cleaned.csv)"]
    D --> E["Exploratory Data Analysis<br/>(analysis.py)"]
    D --> F["Interactive Streamlit Dashboard<br/>(app.py)"]
    E -->|Generates 8 Statistical Charts| G["Visual Assets<br/>(charts/*.png)"]
    F -->|Filters, KPIs, Alert Table, CSV Export| H["End-User / College Staff Evaluator"]
```

### Core Mathematical Formula
At every observation slot $t$ for ATM $i$:

$$\text{Remaining\_Cash}_t = \text{Opening\_Cash}_t - \text{Withdrawals}_t + \text{Deposits}_t + \text{Cash\_Replenished}_t$$

$$\text{Opening\_Cash}_{t+1} = \text{Remaining\_Cash}_t$$

$$\text{Withdrawals}_t \le \text{Opening\_Cash}_t + \text{Deposits}_t \quad (\text{Physical Dispense Boundary})$$

---

## 📂 5. Project Directory Structure

```
ATM-Cash-Availability-Analysis/
├── app.py                            # Streamlit interactive multi-tab dashboard
├── generate_dataset.py               # Continuous simulated dataset generator (1,200 rows)
├── data_cleaning.py                  # Ingestion, validation, auditing & feature engineering
├── analysis.py                       # Headless EDA script generating static Seaborn plots
├── requirements.txt                  # Python package dependencies
├── README.md                         # Detailed project documentation and execution guide
├── data/
│   ├── atm_cash_availability.csv     # Raw generated operational dataset
│   └── atm_cash_availability_cleaned.csv # Cleaned & audited dataset with derived features
└── charts/                           # Saved high-resolution static EDA visualizations
    ├── 01_atm_withdrawals.png
    ├── 02_location_withdrawals.png
    ├── 03_hourly_demand.png
    ├── 04_daywise_demand.png
    ├── 05_cash_status_breakdown.png
    ├── 06_avg_remaining_cash.png
    ├── 07_replenishment_analysis.png
    └── 08_daily_trend.png
```

---

## 📊 6. Dataset Schema & Telemetry

The dataset consists of **1,200 observations** (8 ATMs × 30 days × 5 observations/day at 09:00, 12:00, 15:00, 18:00, and 21:00).

| Column Name | Data Type | Description |
| :--- | :--- | :--- |
| `ATM_ID` | `string` | Unique terminal identifier (`ATM_001` to `ATM_008`) |
| `Date` | `string (YYYY-MM-DD)` | Date of observation |
| `Time` | `string (HH:MM)` | Observation slot (`09:00`, `12:00`, `15:00`, `18:00`, `21:00`) |
| `Location` | `string` | Urban hub (e.g. Commercial Hub, IT Park, Railway Station) |
| `Opening_Cash` | `float` | Available cash balance at the start of the observation slot (₹) |
| `Withdrawals` | `float` | Cumulative customer cash dispensed during the slot (₹) |
| `Deposits` | `float` | Cash deposited by customers via cash deposit module (₹) |
| `Cash_Replenished`| `float` | Capital added by CIT cash-in-transit security van (₹) |
| `Remaining_Cash` | `float` | Balance at observation close: `Opening - With + Dep + Repl` (₹) |
| `Cash_Status` | `string` | Prototype liquidity status: `Critical`, `Low`, `Sufficient` |
| `DateTime` *(Derived)* | `datetime` | Full timestamp object for time-series operations |
| `Day_Name` *(Derived)* | `string` | Day of week (`Monday` .. `Sunday`) |
| `Hour` *(Derived)* | `integer` | Numeric hour (`9`, `12`, `15`, `18`, `21`) |
| `Is_Weekend` *(Derived)* | `integer` | Binary indicator (`1` if Saturday/Sunday, else `0`) |
| `Net_Cash_Flow` *(Derived)* | `float` | `Deposits + Replenished - Withdrawals` (₹) |
| `Cash_Utilization_Pct` *(Derived)* | `float` | Ratio of dispensed cash against total available cash (%) |

---

## ⚡ 7. Installation & Execution Guide

### Prerequisites
- Python 3.10, 3.11, 3.12, or 3.13 installed on Windows.
- Standard internet connection for initial `pip install`.

### Step 1: Open Terminal or VS Code
Open PowerShell or Command Prompt, then navigate into the project directory:
```powershell
cd "c:\Users\Dell\OneDrive\Desktop\Project\ATM-Cash-Availability-Analysis"
```

### Step 2: Install Required Dependencies
Install the required free, open-source libraries:
```powershell
pip install -r requirements.txt
```

### Step 3: Run the Data Pipeline
Execute the continuous dataset generator, followed by the audit and cleaning pipeline:
```powershell
# 1. Generate 1,200 continuous observations
python generate_dataset.py

# 2. Run data validation & feature engineering
python data_cleaning.py

# 3. Generate static EDA charts and print console analytics
python analysis.py
```

### Step 4: Launch the Interactive Streamlit Dashboard
```powershell
streamlit run app.py
```
> The dashboard will automatically launch in your default web browser at `http://localhost:8501`.

---

## 💻 8. VS Code Execution Instructions

1. Open VS Code: `File -> Open Folder...` and select `ATM-Cash-Availability-Analysis`.
2. Open an integrated terminal (`Ctrl + \`` or `Terminal -> New Terminal`).
3. Ensure your Python interpreter is selected (`Ctrl + Shift + P` -> `Python: Select Interpreter`).
4. Run scripts directly using the terminal or right-clicking and choosing **Run Python -> Run in Terminal**.
5. Launch the dashboard by typing:
   ```powershell
   streamlit run app.py
   ```

---

## ☁️ 9. Google Colab / Jupyter Compatibility Notes

The data engineering scripts (`generate_dataset.py`, `data_cleaning.py`, `analysis.py`) are 100% compatible with Google Colab and Jupyter Notebooks without modification:

1. Upload the project folder to Google Drive or directly to the Colab session files.
2. In a Colab cell, install dependencies:
   ```python
   !pip install pandas numpy matplotlib seaborn streamlit plotly
   ```
3. Run the analysis scripts in code cells:
   ```python
   !python generate_dataset.py
   !python data_cleaning.py
   !python analysis.py
   ```
4. To view the Streamlit dashboard inside Colab, run Streamlit with `localtunnel` or `ngrok`:
   ```python
   !streamlit run app.py & npx localtunnel --port 8501
   ```

---

## 🖥️ 10. Dashboard Features & College Demonstration Guide

When presenting to college staff, highlight the following key modules:

1. **Header & Prototype Notice**: Clearly explains the academic scope and the standardized threshold rubric.
2. **Dynamic Sidebar Slicers**:
   - Multi-select ATM terminals.
   - Filter by location category (e.g. IT Park vs. Shopping Mall).
   - Interactive date window slider.
   - Cash status filter (`All`, `Critical`, `Low`, `Sufficient`).
3. **KPI Summary Cards**:
   - Total Net Cash Dispensed (₹).
   - Average Remaining Cash Buffer (₹).
   - Count of Low-Cash Incidents (₹5k - ₹12k).
   - Count of Critical-Cash Incidents (< ₹5k).
   - CIT Replenishment Run Count and Total Injected Capital.
4. **Interactive Plotly Visualizations**:
   - **ATM Terminal Bar Chart**: Horizontal ranked comparison colored by location.
   - **Liquidity Donut Chart**: Proportions of Sufficient vs. At-Risk observation slots.
   - **Daily Network Trend**: 30-day time series tracking total network outflow.
   - **Time-of-Day Intensity Chart**: Highlights peak customer demand at 18:00 (Evening rush).
   - **Day-of-Week Profile**: Contrasts weekday office patterns against weekend retail surges.
5. **ATM Alert & Depletion Ranking Table**:
   - Prioritizes terminals with recurring Critical and Low balances.
   - Assigns priority badges (`🔴 HIGH RISK`, `🟠 MEDIUM RISK`, `🟢 HEALTHY`).
   - Supplies prescribed tactical interventions (e.g. "Increase reload volume by 25%").
6. **Data Audit Explorer & One-Click CSV Export**:
   - Full tabular view of all audited records.
   - Instant CSV download button for offline auditing.

---

## 📈 11. Key Analytical Findings

From the 30-day simulation of 8 ATMs:
- **Peak Outflow Terminal**: `ATM_003` (Railway Station - Central) dispenses over ₹72.9 Lakhs across the 30 days due to high passenger volume.
- **Peak Time-of-Day Window**: The **18:00 (6:00 PM)** slot experiences the highest withdrawal velocity (over ₹99.4 Lakhs network-wide), followed by 21:00.
- **Vulnerability Root Cause**: ATMs that experience high evening withdrawals without a mid-afternoon (15:00) CIT reload dip into **Low** or **Critical** cash balances overnight until the 09:00 morning van arrives.
- **Weekend vs. Weekday Dynamics**:
  - `ATM_005` (Shopping Mall) surges by **190%** on Saturdays and Sundays.
  - `ATM_002` (IT Tech Park) drops by **65%** on weekends as tech employees work offsite.

---

## 🔮 12. Limitations & Future Enhancements

| Current Prototype Limitation | Future Engineering Enhancement |
| :--- | :--- |
| **Heuristic Replenishment Rules** | Integrate machine learning forecasting models (SARIMA, Facebook Prophet, or LSTM) to predict next-day slot demand. |
| **Static CSV Storage** | Migrate backend to PostgreSQL or DuckDB with automated SQL-based ingestion pipelines. |
| **Fixed Route Simulation** | Implement a Traveling Salesperson Problem (TSP) / Vehicle Routing Problem (VRP) optimization solver using Google OR-Tools to dynamically route CIT vans. |
| **Simulated Sensor Feed** | Connect to live IoT / MQTT message brokers to ingest real-time hardware cassette telemetry. |

---

## 👨‍💻 Project Metadata
- **Project Name:** ATM Cash Availability Analysis
- **Author:** Senior Python Developer & Data Engineering Mentor
- **Type:** College-Level Data Engineering Innovative Activity
- **License:** Open-Source Academic License (MIT)
