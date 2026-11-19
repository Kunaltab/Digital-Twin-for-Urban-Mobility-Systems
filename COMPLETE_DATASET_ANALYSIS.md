# 🚍 Curitiba Transit Dataset: Complete Analysis Guide

> **Quick Summary:** This guide explains both the **Raw Hugging Face Dataset** (3 subfolders) and our **Master Compiled Feature Dataset** in simple, clear terms for all team members.

---

## 1. Quick File Map & Locations

| Dataset Stage | Folder / File Location | Size on Disk | Records / Files | Description |
| :--- | :--- | :---: | :---: | :--- |
| **Raw Hugging Face Data** | [`Datasets/CuritibaResearch_Bus-linear-interpolation/`](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Datasets/CuritibaResearch_Bus-linear-interpolation) | **4.97 GB** | 3,830 files (1,224 days) | The 3 original subfolders downloaded directly from Hugging Face |
| **Master Compiled Dataset** | [`Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet`](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet) | **14.68 GB** | 525,599,854 rows (38 cols) | Single unified master Parquet file with all engineered features |

---

## 2. The 3 Raw Subfolders (Hugging Face Download)

The raw dataset downloaded from Hugging Face contains **3 distinct subfolders**, partitioned by date (`YYYY/Month/DD-Month-YYYY/part-*.parquet`):

```
Datasets/CuritibaResearch_Bus-linear-interpolation/
├── 📁 bus_tracking/       (7 columns  | 1,224 daily files) ──► Dynamic GPS pings when buses visit stops
├── 📁 bus_lines/          (5 columns  | 1,303 daily files) ──► Line metadata, service categories, and bus colors
└── 📁 bus_itineraries/    (15 columns | 1,303 daily files) ──► Stop locations, coordinates (lat/lon), and distance
```

Across all 3 subfolders, there are **22 unique raw columns**:

### Subfolder 1: `bus_tracking` (7 Raw Columns)
*Records every time a bus visits a stop:*
1. `vehicle`: Bus registration plate / fleet ID (e.g. `BB609`).
2. `line_code`: Route number (e.g. `020`).
3. `itinerary_id`: Route variant code (e.g. `2703`).
4. `event_timestamp`: Exact timestamp the bus hit the stop (`2022-03-02 10:21:47`).
5. `id`: Stop identifier.
6. `seq`: Stop sequence index along the route ($1, 2, 3 \dots$).
7. `generated`: Boolean flag created by the dataset author:
   * `False` = Real, raw GPS ping directly from the bus hardware.
   * `True` = **Linearly interpolated** point inserted when the bus temporarily lost GPS signal.

### Subfolder 2: `bus_lines` (5 Raw Columns)
*Contains route metadata and vehicle types (already in the raw data!):*
1. `line_code`: Route code (e.g. `512`, `020`).
2. `line_name`: Official name of the route (e.g. `ITAMARATI`).
3. `service_category`: Service tier (`ALIMENTADOR`, `EXPRESSO`, `TRONCAL`, `INTERBAIRROS`).
4. `color`: Bus livery color (`LARANJA`, `VERMELHA`, `AMARELA`, `VERDE`, `PRATA`).
5. `card_only`: Payment mode (`S` = Cashless card-only, `N` = Accepts cash).

### Subfolder 3: `bus_itineraries` (15 Raw Columns)
*Contains the physical road network and stop topology:*
1. `line_code`: Route code.
2. `itinerary_id`: Route variant ID.
3. `id`: Departure stop ID.
4. `next_stop_id`: Arrival stop ID.
5. `name`: Human-readable name of the stop (e.g. `Praça Rui Barbosa`).
6. `latitude`: GPS latitude of the stop.
7. `longitude`: GPS longitude of the stop.
8. `number`: Street door/number location.
9. `line_way`: Route direction (`IDA` = Outbound, `VOLTA` = Inbound).
10. `type`: Station type (`Estação Tubo` raised glass tube station vs curbside).
11. `seq`: Stop position along the route.
12. `next_stop_latitude`: GPS latitude of next stop.
13. `next_stop_longitude`: GPS longitude of next stop.
14. `next_stop_delta_s`: **Physical road distance in meters** to the next stop!
15. `max_seq`: Total number of stops on this itinerary route.

---

### Raw Data Years Breakdown (Why 2021 Was Missing)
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

## 3. Raw Features vs. Features We Developed (In Our 38-Column Master Dataset)

When we compiled the 3 raw subfolders into our single master Parquet file (`curitiba_complete_features.parquet`), we ended up with **38 total features**:
* **18 features come directly from the Raw tables** (joined together).
* **20 features were Developed / Engineered by US** across Milestones 1 to 4.

```
┌────────────────────────────────────────────────────────┐
│           Master Compiled Dataset (38 Features)        │
├───────────────────────────┬────────────────────────────┤
│   18 Raw Inherited (47%)  │  20 Developed / Built (53%)│
│   From the 3 raw tables   │  Engineered by our team    │
└───────────────────────────┴────────────────────────────┘
```

### A. The 18 Raw Features Inherited from the 3 Tables

| # | Feature Name in Master File | Origin in Raw Subfolders | What It Means |
| :-: | :--- | :--- | :--- |
| **1** | `vehicle` | `bus_tracking.vehicle` | Bus registration code / fleet ID |
| **2** | `line_code` | `bus_tracking.line_code` | Bus route number |
| **3** | `itinerary_id` | `bus_tracking.itinerary_id` | Route variant code |
| **4** | `departure_time` | `bus_tracking.event_timestamp` (at stop 1) | Departure timestamp |
| **5** | `arrival_time` | `bus_tracking.event_timestamp` (at stop 2) | Arrival timestamp |
| **6** | `from_stop_id` | `bus_tracking.id` / `bus_itineraries.id` | ID of departure stop |
| **7** | `from_stop_seq` | `bus_tracking.seq` / `bus_itineraries.seq` | Stop position order number |
| **8** | `is_interpolated` | `bus_tracking.generated` (bool $\to$ 0/1) | Quality flag: 1 if interpolated, 0 if raw GPS |
| **9** | `line_name` | `bus_lines.line_name` | Route name in Portuguese |
| **10**| `service_category` | `bus_lines.service_category` | Service tier (Alimentador, Expresso, etc.) |
| **11**| `bus_color` | `bus_lines.color` | Livery color (Orange, Red, Green, etc.) |
| **12**| `card_only` | `bus_lines.card_only` | Cashless card-only indicator |
| **13**| `to_stop_id` | `bus_itineraries.next_stop_id` | ID of next stop |
| **14**| `to_stop_seq` | `bus_itineraries.seq + 1` | Position of next stop |
| **15**| `from_stop_name` | `bus_itineraries.name` (at departure) | Name of departure stop |
| **16**| `to_stop_name` | `bus_itineraries.name` (at arrival) | Name of arrival stop |
| **17**| `direction` | `bus_itineraries.line_way` | `IDA` (Outbound) or `VOLTA` (Inbound) |
| **18**| `distance_m` | `bus_itineraries.next_stop_delta_s` | Road distance between stops in meters |

---

### B. The 20 Features We Developed (Engineered by Us)

| # | Feature Name | Milestone | Why We Built It & What It Means |
| :-: | :--- | :---: | :--- |
| **1** | **`travel_time_sec`** | Core Target | **THE PREDICTION TARGET:** Arrival time minus departure time in seconds. |
| **2** | `trip_id` | Milestone 3 | Groups consecutive stop rows into whole continuous bus journeys across the day. |
| **3** | `segment_id` | Milestone 2 | Unique code for each road link (`from_stop_id` $\to$ `to_stop_id`). |
| **4** | `dwell_time_sec` | Milestone 1 | Boarding dwell physics calibrated by station type (tube station vs curbside). |
| **5** | `net_moving_sec` | Milestone 1 | Pure moving time excluding passenger boarding dwell (*target-derived*). |
| **6** | `speed_kmh` | Milestone 1 | Vehicle operating speed on this link in km/h (*target-derived*). |
| **7** | `service_date` | Milestone 4 | Calendar date string (`YYYY-MM-DD`). |
| **8** | `hour` | Milestone 2 | Hour of departure ($0 \dots 23$). |
| **9** | `minute` | Milestone 2 | Minute of departure ($0 \dots 59$). |
| **10**| `time_bin_5min` | Milestone 2 | 288 daily 5-minute time slots ($0 \dots 287$). |
| **11**| `time_slot` | Milestone 2 | Readable time period (`MORNING_PEAK`, `MIDDAY`, `NIGHT`, etc.). |
| **12**| `day_of_week` | Milestone 4 | Day of week name (`Monday`, `Tuesday`, etc.). |
| **13**| `day_index` | Milestone 4 | Day index ($0 = \text{Monday}, 6 = \text{Sunday}$). |
| **14**| `month` | Milestone 4 | Calendar month ($1 \dots 12$). |
| **15**| `year` | Milestone 4 | Operational year ($2017 \dots 2026$). |
| **16**| `is_weekend` | Milestone 4 | Binary flag: 1 for Saturday/Sunday, 0 for weekdays. |
| **17**| `is_peak_hour` | Milestone 2 | Binary flag: 1 during morning (7-9 AM) and evening (5-7:30 PM) rush hours. |
| **18**| `peak_period` | Milestone 2 | Rush hour categorical label (`AM_PEAK`, `PM_PEAK`, `OFF_PEAK`). |
| **19**| `segment_hist_mean_sec`| Milestone 4 | Historical average travel time for this specific road segment. |
| **20**| `congestion_index` | Milestone 2 | Ratio of observed time vs historical baseline (*target-derived*). |

---

## 4. Numerical vs. Categorical Features

For anyone building machine learning or deep learning models, here is the exact separation of all **38 columns**:

### 🔢 Numerical Features (18 Columns)
*Features you can perform mathematical calculations on (time, distance, counts, flags):*

| Column Name | Unit / Range | Origin | What It Represents |
| :--- | :---: | :---: | :--- |
| **`travel_time_sec`** | **Seconds ($5 - 600\text{s}$)** | **Developed** | **TARGET VARIABLE:** Duration taken to travel between stops |
| `distance_m` | Meters ($10 - 13,000\text{m}$) | Raw | Road distance between the two stops |
| `dwell_time_sec` | Seconds ($0 - 22\text{s}$) | Developed | Passenger boarding time at the stop |
| `net_moving_sec` | Seconds | Developed | Travel time minus dwell time (*target-derived*) |
| `speed_kmh` | km/h | Developed | Average vehicle speed on this link (*target-derived*) |
| `segment_hist_mean_sec` | Seconds | Developed | Historical average time for this link in the past |
| `congestion_index` | Ratio (e.g. $1.0 = \text{normal}$) | Developed | Ratio of current travel time vs past history (*target-derived*) |
| `from_stop_seq` | $1, 2, 3 \dots$ | Raw | Sequence number of the departure stop |
| `to_stop_seq` | $2, 3, 4 \dots$ | Raw | Sequence number of the arrival stop |
| `hour` | $0 \dots 23$ | Developed | Hour of departure |
| `minute` | $0 \dots 59$ | Developed | Minute of departure |
| `time_bin_5min` | $0 \dots 287$ | Developed | 5-minute slot index of the day |
| `day_index` | $0 \dots 6$ | Developed | Day index ($0 = \text{Monday}, 6 = \text{Sunday}$) |
| `month` | $1 \dots 12$ | Developed | Calendar month |
| `year` | $2017 \dots 2026$ | Developed | Operational year |
| `is_weekend` | $0 \text{ or } 1$ | Developed | 1 for Saturday & Sunday, 0 for weekdays |
| `is_peak_hour` | $0 \text{ or } 1$ | Developed | 1 during rush hour (7-9 AM, 5-7:30 PM), 0 otherwise |
| `is_interpolated` | $0 \text{ or } 1$ | Raw | 1 if GPS was linearly interpolated, 0 if raw GPS |

---

### 🏷️ Categorical Features (20 Columns)
*Labels, IDs, names, and text that need encoding (e.g., embeddings or label encoding):*

| Column Name | Example Value | Origin | What It Represents |
| :--- | :--- | :---: | :--- |
| `trip_id` | `TRIP_2017_0000001` | Developed | Unique ID for each complete bus trip |
| `service_date` | `2017-01-26` | Developed | Date of the bus operation |
| `vehicle` | `BA002`, `BB609` | Raw | Bus vehicle registration plate / fleet ID |
| `line_code` | `342`, `203`, `500` | Raw | Route number |
| `line_name` | `BAIRRO ALTO / BOA VISTA` | Raw | Route name in Portuguese |
| `itinerary_id` | `1024-1` | Raw | Specific path variant of the route |
| `service_category`| `ALIMENTADOR`, `EXPRESSO` | Raw | Bus service tier (Feeder, BRT Express, etc.) |
| `bus_color` | `LARANJA`, `VERMELHA` | Raw | Bus color (indicates service type) |
| `card_only` | `True`, `False` | Raw | Whether cash is accepted or card-only |
| `direction` | `IDA`, `VOLTA` | Raw | Direction of route (Outbound vs Inbound) |
| `segment_id` | `1024_1025` | Developed | Unique code for the road link connecting 2 stops |
| `from_stop_id` | `25001` | Raw | Unique ID of departure stop |
| `to_stop_id` | `25002` | Raw | Unique ID of arrival stop |
| `from_stop_name` | `Terminal Bairro Alto` | Raw | Name of departure stop |
| `to_stop_name` | `Rua Alberico Flores` | Raw | Name of arrival stop |
| `departure_time` | `2017-01-26 10:18:51` | Raw | Departure timestamp |
| `arrival_time` | `2017-01-26 10:19:18` | Raw | Arrival timestamp |
| `time_slot` | `MORNING_PEAK`, `MIDDAY` | Developed | Readable time of day period |
| `day_of_week` | `Monday`, `Tuesday` | Developed | Day of week name |
| `peak_period` | `AM_PEAK`, `PM_PEAK`, `OFF_PEAK` | Developed | Specific rush hour category |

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
4. **Fleet Composition by Color (from `bus_lines`):**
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
