# 🚍 Curitiba Transit Dataset: Complete Analysis Guide

> **Quick Summary:** This document provides a complete, easy-to-understand analysis of both our **Raw Hugging Face Dataset** and our **Compiled Feature-Engineered Dataset**. It is designed so that anyone joining the project can understand the data structure immediately.

---

## 1. Quick File Map & Dataset Locations

| Dataset Stage | Folder / File Location | Size on Disk | Records / Files | Description |
| :--- | :--- | :---: | :---: | :--- |
| **Raw Hugging Face Data** | [`Datasets/CuritibaResearch_Bus-linear-interpolation/`](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Datasets/CuritibaResearch_Bus-linear-interpolation) | **4.97 GB** | 3,830 files (1,224 days) | Original 3-table transit download from Hugging Face |
| **Master Compiled Dataset** | [`Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet`](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet) | **14.68 GB** | 525,599,854 rows (38 cols) | Single unified master Parquet file with all engineered features |

---

## 2. Understanding the Raw Hugging Face Dataset

The raw dataset downloaded from Hugging Face is stored under `Datasets/CuritibaResearch_Bus-linear-interpolation/`.  
It is split into **three separate tables** organized by date (`YYYY/Month/DD-Month-YYYY/part-*.parquet`):

```
Datasets/CuritibaResearch_Bus-linear-interpolation/
├── 📁 bus_tracking/       (1,224 daily files) ──► Raw bus GPS pings when arriving at stops
├── 📁 bus_itineraries/    (1,303 daily files) ──► Physical stop locations, coordinates (lat/lon), and distance
└── 📁 bus_lines/          (1,303 daily files) ──► Line metadata, service categories (Expresso, Feeder), and bus colors
```

### Table 1: `bus_tracking` (Dynamic Bus Movements)
Records each time a bus visits a stop:
* `vehicle`: Bus fleet ID (e.g., `BB609`).
* `line_code`: Route number (e.g., `020`).
* `itinerary_id`: Route variant code (e.g., `2703`).
* `event_timestamp`: Exact timestamp the bus hit the stop (e.g., `2022-03-02 10:21:47`).
* `id`: Stop identifier.
* `seq`: Stop sequence index along the route ($1, 2, 3 \dots$).
* `generated`: **Boolean flag** created by the Hugging Face dataset author:
  * `False`: A real, raw GPS ping directly from the bus hardware.
  * `True`: A **linearly interpolated** point inserted when the bus temporarily lost GPS signal.

### Table 2: `bus_itineraries` (GIS Road Geometry & Stops)
Contains the physical road network and bus stop coordinates:
* `line_code`, `itinerary_id`: Route codes.
* `id`, `next_stop_id`: ID of the current stop and the next stop.
* `name`: Human-readable name of the stop (e.g., `Praça Rui Barbosa`).
* `latitude`, `longitude`: Exact GPS coordinates of the stop.
* `line_way`: Route direction (`IDA` = Outbound, `VOLTA` = Inbound).
* `type`: Station type (`Estação Tubo` raised glass tube station vs curbside).
* `next_stop_delta_s`: **Physical road distance in meters** to the next stop!
* `max_seq`: Total number of stops on this itinerary.

### Table 3: `bus_lines` (Operational Line Metadata)
Contains service types and vehicle liveries:
* `line_code`: Route code (e.g., `512`).
* `line_name`: Route name (e.g., `ITAMARATI`).
* `service_category`: Service tier (`ALIMENTADOR`, `EXPRESSO`, `TRONCAL`, `INTERBAIRROS`).
* `color`: Livery color (`LARANJA`, `VERMELHA`, `AMARELA`, `VERDE`, `PRATA`).
* `card_only`: `S` (Cashless / card-only) or `N` (Accepts cash).

---

### Raw Data Year Breakdown (Why 2021 Was Missing)
The raw dataset spans **1,224 operational days**:
* **2017:** 315 days
* **2018:** 341 days
* **2019:** 337 days
* **2020:** 212 days
* **2022:** 4 days
* **2024:** 11 days
* **2025:** 2 days
* **2026:** 2 days

> [!NOTE]
> **Why downloading `--years 2021` previously threw an error:** The Hugging Face dataset author did not publish 2021 data in this release. All other years (2017 through 2026) are present and compiled.

---

## 3. Raw Features vs. Features We Developed

To train Digital Twin AI models, we took the 3 raw tables and merged them into a single file while engineering **27 brand-new features**:

```
┌──────────────────────────────────────┐       ┌──────────────────────────────────────┐
│       1. Raw Features (11)           │       │    2. Features We Developed (27)     │
│  What came directly from Curitiba    │  ───► │  What WE calculated and engineered   │
│  GPS pings and bus line schedules    │       │  across Milestones 1, 2, 3, and 4    │
└──────────────────────────────────────┘       └──────────────────────────────────────┘
```

### A. Raw Features (11 Columns)
Directly inherited from the raw files:
1. `vehicle` (Fleet ID)
2. `line_code` (Route number)
3. `line_name` (Route name)
4. `itinerary_id` (Route variant)
5. `from_stop_id` (Departure stop ID)
6. `to_stop_id` (Arrival stop ID)
7. `from_stop_seq` (Departure stop order index)
8. `to_stop_seq` (Arrival stop order index)
9. `from_stop_name` (Departure stop name)
10. `to_stop_name` (Arrival stop name)
11. `departure_time` & `arrival_time` (Raw timestamps)

### B. Developed Features (27 Columns)
Engineered by our team across project milestones:
* **Milestone 1 (Physics & Dwell):**
  * `dwell_time_sec`: Passenger boarding dwell time calibrated by bus type.
  * `net_moving_sec`: Pure transit time excluding stop dwell.
  * `speed_kmh`: Commercial speed along the segment.
* **Milestone 2 (Spatial Links & Time Discretization):**
  * `segment_id`: Unique identifier for each road link (`from_stop` $\to$ `to_stop`).
  * `distance_m`: Physical road segment distance in meters.
  * `direction`: Outbound vs Inbound direction (`IDA`/`VOLTA`).
  * `time_bin_5min`: 288 daily 5-minute time slots ($0 \dots 287$).
  * `time_slot`: Named daily period (`MORNING_PEAK`, `EVENING_PEAK`, `MIDDAY`).
  * `hour`, `minute`: Clock time of departure.
  * `is_peak_hour`: Binary rush hour flag (1 during 7–9 AM and 5–7:30 PM).
  * `peak_period`: Category label (`AM_PEAK`, `PM_PEAK`, `OFF_PEAK`).
* **Milestone 3 (Longitudinal Trips):**
  * `trip_id`: Unified journey ID connecting consecutive stops driven by a vehicle.
* **Milestone 4 (Operational Baselines & Data Quality):**
  * `service_category`: Extracted service tier (Feeder, BRT Express, etc.).
  * `bus_color`: Vehicle livery color.
  * `card_only`: Payment mode flag.
  * `service_date`: Date string (`YYYY-MM-DD`).
  * `month`, `year`: Calendar partition values.
  * `day_of_week`, `day_index`: Monday through Sunday.
  * `is_weekend`: Binary flag (1 for Saturday/Sunday, 0 for weekdays).
  * `segment_hist_mean_sec`: Long-term historical average travel time for this specific road link.
  * `congestion_index`: Real-time traffic congestion ratio ($\text{actual} \div \text{historical baseline}$).
  * `is_interpolated`: Data quality flag (1 if linear interpolation was used, 0 if raw GPS).

---

## 4. Numerical vs. Categorical Features

For machine learning and deep learning pipelines, here is the complete 38-column catalog split by data type:

### 🔢 Numerical Features (18 Columns)
*Features you can perform mathematical calculations on (time, distance, counts, flags):*

| Column Name | Unit / Range | What It Represents |
| :--- | :---: | :--- |
| **`travel_time_sec`** | **Seconds ($5 - 600\text{s}$)** | **TARGET VARIABLE:** Duration taken to travel between stops |
| `distance_m` | Meters ($10 - 13,000\text{m}$) | Road distance between the two stops |
| `dwell_time_sec` | Seconds ($0 - 22\text{s}$) | Passenger boarding time at the stop |
| `net_moving_sec` | Seconds | Travel time minus dwell time (*target-derived*) |
| `speed_kmh` | km/h | Average vehicle speed on this link (*target-derived*) |
| `segment_hist_mean_sec` | Seconds | Historical average time for this link in the past |
| `congestion_index` | Ratio (e.g. $1.0 = \text{normal}$) | Ratio of current travel time vs past history (*target-derived*) |
| `from_stop_seq` | $1, 2, 3 \dots$ | Sequence number of the departure stop |
| `to_stop_seq` | $2, 3, 4 \dots$ | Sequence number of the arrival stop |
| `hour` | $0 \dots 23$ | Hour of departure |
| `minute` | $0 \dots 59$ | Minute of departure |
| `time_bin_5min` | $0 \dots 287$ | 5-minute slot index of the day |
| `day_index` | $0 \dots 6$ | Day index ($0 = \text{Monday}, 6 = \text{Sunday}$) |
| `month` | $1 \dots 12$ | Calendar month |
| `year` | $2017 \dots 2026$ | Operational year |
| `is_weekend` | $0 \text{ or } 1$ | 1 for Saturday & Sunday, 0 for weekdays |
| `is_peak_hour` | $0 \text{ or } 1$ | 1 during rush hour (7-9 AM, 5-7:30 PM), 0 otherwise |
| `is_interpolated` | $0 \text{ or } 1$ | 1 if GPS was linearly interpolated, 0 if raw GPS |

### 🏷️ Categorical Features (20 Columns)
*Labels, IDs, names, and text that need encoding (embeddings or label encoding):*

| Column Name | Example Value | What It Represents |
| :--- | :--- | :--- |
| `trip_id` | `TRIP_2017_0000001` | Unique ID for each complete bus trip |
| `service_date` | `2017-01-26` | Date of the bus operation |
| `vehicle` | `BA002`, `AL301` | Bus vehicle registration plate / fleet ID |
| `line_code` | `342`, `203`, `500` | Route number |
| `line_name` | `BAIRRO ALTO / BOA VISTA` | Route name in Portuguese |
| `itinerary_id` | `1024-1` | Specific path variant of the route |
| `service_category`| `ALIMENTADOR`, `EXPRESSO` | Bus service tier (Feeder, BRT Express, etc.) |
| `bus_color` | `LARANJA`, `VERMELHA` | Bus color (indicates service type) |
| `card_only` | `True`, `False` | Whether cash is accepted or card-only |
| `direction` | `IDA`, `VOLTA` | Direction of route (Outbound vs Inbound) |
| `segment_id` | `1024_1025` | Unique code for the road link connecting 2 stops |
| `from_stop_id` | `25001` | Unique ID of departure stop |
| `to_stop_id` | `25002` | Unique ID of arrival stop |
| `from_stop_name` | `Terminal Bairro Alto` | Name of departure stop |
| `to_stop_name` | `Rua Alberico Flores` | Name of arrival stop |
| `departure_time` | `2017-01-26 10:18:51` | Departure timestamp |
| `arrival_time` | `2017-01-26 10:19:18` | Arrival timestamp |
| `time_slot` | `MORNING_PEAK`, `MIDDAY` | Readable time of day period |
| `day_of_week` | `Monday`, `Tuesday` | Day of week name |
| `peak_period` | `AM_PEAK`, `PM_PEAK`, `OFF_PEAK` | Specific rush hour category |

---

## 5. Key Plain-English Data Facts

1. **How Long Does a Bus Take Between Two Stops?**
   * **Median Travel Time:** **53.5 seconds** (~0.9 minutes).
   * **Mean Travel Time:** **97.3 seconds** (~1.6 minutes).
   * Most stops take between **35 seconds and 90 seconds**.
2. **How Far Apart are Bus Stops?**
   * **Median Distance:** **312 meters**.
   * Urban stops are separated by roughly a 3-to-4 minute walk.
3. **How Fast Do Buses Move?**
   * **Median Speed:** **21.5 km/h** in mixed traffic.
   * Red Express BRT buses reach **40 to 55 km/h** on dedicated central busways.
4. **Fleet Composition by Color:**
   * 🟧 **Orange (Alimentador - 35.7%):** Outer suburban feeders.
   * 🟩 **Green (Interbairros - 21.1%):** Circular routes between neighborhoods.
   * 🟨 **Yellow (Convencional - 19.8%):** Radial buses into downtown.
   * 🟥 **Red (Expresso BRT - 10.2%):** Bi-articulated buses on dedicated corridors.
   * ⬜ **Silver (Linha Direta - 5.5%):** Express tube-to-tube "Ligeirinho" buses.

---

## 6. Golden Rules for Anyone Building Models

> [!WARNING]
> ### 🛑 1. Do NOT Leak the Target Answer!
> Three columns were calculated **using the actual travel time**:
> * `net_moving_sec`
> * `speed_kmh`
> * `congestion_index`
>
> If you give these to your model as inputs, your model is cheating because it is seeing the answer! **Always drop these 3 columns before training.**

> [!IMPORTANT]
> ### ⏱️ 2. Always Split by Time (Chronologically)!
> Never use `train_test_split(..., shuffle=True)`.  
> In the real world, models use **past data** to predict **future buses**. Always train on earlier dates/trips and test on later dates/trips.

> [!TIP]
> ### 🔄 3. Use the Connected Trip Sequence!
> The single best feature for predicting the next stop's travel time is **how long the bus took at the previous stop** (`prev_travel_time_sec`). If the bus is running late right now, it will probably be late at the next stop too!

---

## 7. How to Load the Data in Python

```python
import pyarrow.parquet as pq

# 1. Connect to the master parquet file
pf = pq.ParquetFile("Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet")

# 2. Load 1 full day of operations into memory in ~0.5 seconds:
cols_to_use = ['departure_time', 'vehicle', 'line_code', 'distance_m', 'travel_time_sec']
df_day = pf.read_row_group(0, columns=cols_to_use).to_pandas()

print(f"Loaded {len(df_day):,} records!")
print(df_day.head())
```
