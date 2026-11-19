# Milestone 4: Date-Aware & Multi-Line Production Dataset (Nov 2026)

## 📌 Overview

Following the dataset reorganization documented in [`Curitiba_Dataset_Change_Log.md`](../../Curitiba_Dataset_Change_Log.md), the project has unified all three Curitiba transit categories:
1. **`bus_itineraries/`**: Route stop sequences, GPS coordinates, and inter-stop link distances.
2. **`bus_tracking/`**: Automated Vehicle Location (AVL) GPS trajectories and timestamps.
3. **`bus_lines/`**: Operational metadata including transit service category, vehicle color/lane type, and fare payment mode.

This folder contains the **Date-Aware Multi-Line Feature Extraction Pipeline** and clean production datasets for downstream machine learning model development.

---

## 📂 Files & Datasets in this Milestone

| File / Dataset | Location | Format / Size | Description |
| :--- | :--- | :--- | :--- |
| **[`build_2020_complete_dataset.py`](build_2020_complete_dataset.py)** | `Progress/4_Complete Dataset Preparation/` | Python Script (1,042 lines) | Production multi-line date-aware pipeline (Milestone 4.10). Handles year 2020 calendar data, date-specific geometries, Haversine distances, 5-min bins, and exports consolidated Parquet/CSV. |
| **[`03_Complete_Compiled_Curitibia Bus Data.py`](../../Code/03_Complete_Compiled_Curitibia%20Bus%20Data.py)** | `Code/` | Python Script (565 lines) | Vectorized master compilation pipeline across all years (2017–2026) and lines into a single consolidated Parquet file (38 features). |
| **`curitiba_complete_features.parquet`** | `Datasets/Processed/Complete_Curitiba_Compiled/` | Parquet (Consolidated) | **Master Unified Corpus** across all Curitiba bus routes and years (2017–2026) with 38 engineered features and no artificial constraints. |
| **`curitiba_complete_features_sample.csv`** | `Datasets/Processed/Complete_Curitiba_Compiled/` | CSV (~330 KB, 1,000 rows) | 1,000-row preview of the master compiled dataset. |
| **`2020_complete_segment_features.parquet`** | `Datasets/Processed/2020_Baseline/` | Parquet (**97.9 MB**, 15,154,816 rows) | **The Master 2020 Production Dataset** for baseline ML & Deep Learning models. Covers complete calendar year 2020 for lines 020 & 021 across all operational days. |
| **`2020_complete_segment_features_sample.csv`** | `Datasets/Processed/2020_Baseline/` | CSV (~329 KB, 1,000 rows) | 1,000-row preview for inspection in Excel or VS Code. |
| **`date_aware_segment_features_5min.parquet`** | `Progress/4_Complete Dataset Preparation/` | Parquet (13.09 MB, 617,335 rows) | Initial multi-line test batch dataset across 30 dates. |
| **`date_aware_segment_features_sample.csv`** | `Progress/4_Complete Dataset Preparation/` | CSV (~35 KB, 100 rows) | 100-row preview of test batch. |

---

## 🔬 How Adding `bus_lines` Enhances the Digital Twin

### 1. Boarding Mechanics & Category-Aware Dwell Times
* Dwell times differ systematically by transit service category:
  * **`EXPRESSO` / `LIGEIRÃO` (Tube Stations):** Level pre-boarded boarding through wide doors $\implies$ fast, consistent dwell times (~10–12s).
  * **`INTERBAIRROS` (Ring Routes like 020, 021):** Standard circular route connecting neighborhoods (~12–14s).
  * **`CONVENCIONAL` / `ALIMENTADOR` (Feeder/Local):** Regular curbside stops with step climbing and high passenger turnover (~18–22s).
* **Payment Friction:** Card-only lines (`card_only == 'S'`) eliminate boarding delay caused by passengers paying cash and waiting for change.

### 2. Corridor Physics: Dedicated Busways vs. Mixed Traffic
* Bus color reflects operational priority:
  * **`VERMELHA` (Red):** Dedicated central busways with traffic-light preemption.
  * **`VERDE` (Green) / `AMARELA` (Yellow) / `LARANJA` (Orange):** Shared mixed traffic streets subject to rush-hour congestion.
* Models can now leverage `service_category` and `bus_color` to predict whether a delay is due to road gridlock or station passenger boarding.

### 3. Date-Aware Triplet Ingestion ($1,224$ matched dates)
* Every tracking date directory is joined with the exact route geometry and transit metadata for that specific date, preventing route drift across 2017–2026.

---

## 🧮 Complete Feature Dictionary

| Column Name | Category | Description | Example |
| :--- | :--- | :--- | :--- |
| **`travel_time_sec`** | **Target ($y$)** | Total traversal duration between consecutive stops (seconds). | `68.2` |
| `trip_id` | Identifier | Unique identifier per vehicle run (`TRIP_<chunk>_<veh>`). | `TRIP_00124_MB300` |
| `service_date` | Temporal | Date of observation from source partition (`DD-Mon-YYYY`). | `02-Mar-2022` |
| `vehicle` | Identifier | Bus vehicle ID. | `MB300` |
| `line_code` | Line Metadata | Bus line code identifier. | `021` |
| `line_name` | Line Metadata | Full official route name. | `INTERBAIRROS II (ANTI-HORÁRIO)` |
| `itinerary_id` | Line Metadata | Unique route itinerary identifier. | `021-1` |
| `service_category` | Line Metadata | Transit category (`INTERBAIRROS`, `EXPRESSO`, `ALIMENTADOR`). | `INTERBAIRROS` |
| `bus_color` | Line Metadata | Operational color/corridor code (`VERDE`, `VERMELHA`, `LARANJA`). | `VERDE` |
| `card_only` | Line Metadata | Fare collection mode (`S` = Card only, `N` = Cash + Card). | `N` |
| `direction` | Spatial | Travel direction (e.g. `Anti-Horario`, `Horario`). | `Anti-Horario` |
| `segment_id` | Spatial ID | Unique road segment ID (`SEG_<line>_<from>_<to>`). | `SEG_021_001_002` |
| `from_stop_id` | Spatial ID | Unique departure stop ID. | `110023` |
| `to_stop_id` | Spatial ID | Unique arrival stop ID. | `110024` |
| `from_stop_seq` | Spatial ID | Starting stop sequence index. | `1` |
| `to_stop_seq` | Spatial ID | Destination stop sequence index. | `2` |
| `from_stop_name` | Metadata | Departure stop name. | `Rua Ver. Garcia Rodrigues...` |
| `to_stop_name` | Metadata | Destination stop name. | `Rua Pedro Fabri, 241...` |
| `distance_m` | Physical | Physical road link length in meters. | `331.0` |
| `departure_time` | Temporal | Traversal departure timestamp (ns precision). | `2022-03-02 07:18:22` |
| `arrival_time` | Temporal | Traversal arrival timestamp (ns precision). | `2022-03-02 07:19:30` |
| `dwell_time_sec` | Physical | Category-aware dynamic station dwell time (seconds). | `12.0` |
| `net_moving_sec` | Physical | Net on-road driving time ($\Delta t - \text{dwell}$). | `56.2` |
| `speed_kmh` | Physical | Traversal speed in km/h. | `18.5` |
| `hour` | Temporal | Hour of departure ($0 \dots 23$). | `7` |
| `minute` | Temporal | Minute of departure ($0 \dots 59$). | `18` |
| `time_bin_5min` | Temporal | 5-minute time bin index ($0 \dots 287$). | `87` |
| `time_slot` | Temporal | Human-readable 5-minute window. | `07:15-07:20` |
| `day_of_week` | Calendar | Day name (`Monday` ... `Sunday`). | `Wednesday` |
| `day_index` | Calendar | Day index ($0 = \text{Monday}, \dots, 6 = \text{Sunday}$). | `2` |
| `is_weekend` | Calendar | $1$ for Saturday/Sunday, $0$ for weekdays. | `0` |
| `is_peak_hour` | Traffic Context | $1$ for morning/evening peak, $0$ for off-peak. | `1` |
| `peak_period` | Traffic Context | Morning Peak, Evening Peak, or Off-Peak. | `Morning Peak (07:00-09:30)` |
| `segment_hist_mean_sec` | Traffic Context | Baseline average travel time for this link (weekend-stratified). | `72.1` |
| `congestion_index` | Traffic Context | Delay ratio ($>1.0 \implies$ congested, $<1.0 \implies$ free-flow). | `0.95` |
| `month` | Calendar | Calendar month ($1 \dots 12$). | `3` |
| `year` | Calendar | Calendar year ($2017 \dots 2026$). | `2022` |
| `is_interpolated` | Quality Flag | $1$ if either bounding point was interpolated, $0$ for raw GPS. | `0` |

---

## 🚀 Python Loading & Train/Test Split (Priya & Nishant)

```python
import pandas as pd

# Option A: Load Master All-Years Unified Parquet Dataset (Curitiba Entire Corpus)
df = pd.read_parquet("Datasets/Processed/Complete_Curitiba_Compiled/curitiba_complete_features.parquet")

# Option B: Load Master Year 2020 Production Dataset (15,154,816 rows)
# df = pd.read_parquet("Datasets/Processed/2020_Baseline/2020_complete_segment_features.parquet")

# Option C: Load Multi-Line Test Batch Dataset (617,335 rows)
# df = pd.read_parquet("Progress/4_Complete Dataset Preparation/date_aware_segment_features_5min.parquet")

# 1. Chronological Train/Test split (CRITICAL: prevents temporal data leakage)
df = df.sort_values("departure_time").reset_index(drop=True)
split_idx = int(0.70 * len(df))
train_df = df.iloc[:split_idx].copy()
test_df  = df.iloc[split_idx:].copy()

# 2. Model Features & Target
features = [
    "distance_m",
    "dwell_time_sec",           # Stop Dwell Time (Milestone 1)
    "service_category",
    "bus_color",
    "card_only",
    "time_bin_5min",
    "hour",
    "minute",
    "day_index",
    "is_weekend",
    "is_peak_hour",
    "segment_hist_mean_sec",    # Segment Traffic Baseline (Milestone 2 & 4)
    "congestion_index",         # Congestion Delay Ratio (Milestone 2 & 4)
    "is_interpolated",          # Quality Flag (Milestone 4)
]
target = "travel_time_sec"

X_train, y_train = train_df[features], train_df[target]
X_test,  y_test  = test_df[features],  test_df[target]

print(f"Loaded {len(X_train):,} training samples and {len(X_test):,} testing samples.")
```
