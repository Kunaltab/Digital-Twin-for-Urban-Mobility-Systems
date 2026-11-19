# 🚍 Curitiba Transit Dataset: Complete Analysis Guide

> **Quick Summary:** This document explains everything you need to know about our compiled dataset in **simple, beginner-friendly terms**.  
> **Master File:** [`curitiba_complete_features.parquet`](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet) (Size: **14.7 GB** | Rows: **525.6 Million** | Days: **1,224 Days** | Total Features: **38**).

---

## 1. What is This Dataset About?

Every single row in this dataset represents **one bus travelling from one stop to the next stop**:

$$\text{Bus Leaves Stop A} \xrightarrow{\quad \text{Travel Time (Seconds)} \quad} \text{Bus Arrives at Stop B}$$

* **What we want to predict (The Target):** `travel_time_sec` (how many seconds the bus takes between Stop A and Stop B).
* **Where does it come from?** The public bus system of **Curitiba, Brazil** (one of the world's most famous bus rapid transit networks).

---

## 2. Raw Features vs. Features We Developed

To build our Digital Twin, we combined raw transit data with **new features we engineered ourselves** across Milestones 1 to 4.

```
┌──────────────────────────────────────┐       ┌──────────────────────────────────────┐
│       1. Raw Features (11)           │       │    2. Features We Developed (27)     │
│  What came directly from Curitiba    │  ───► │  What WE calculated and engineered   │
│  GPS pings and bus line schedules    │       │  across Milestones 1, 2, 3, and 4    │
└──────────────────────────────────────┘       └──────────────────────────────────────┘
```

### A. Raw Features (Came from the Original Raw Data)
These features were recorded directly by the GPS hardware on the buses or provided by the transit agency:

| Feature Name | Type | What It Means |
| :--- | :---: | :--- |
| `vehicle` | Text | Bus registration code (e.g. `BA002`) |
| `line_code` | Text | Bus route number (e.g. `342`, `203`, `500`) |
| `line_name` | Text | Name of the route (e.g. `BAIRRO ALTO / BOA VISTA`) |
| `itinerary_id` | Text | Unique code for the specific path/direction the bus runs |
| `from_stop_id` | Text | ID number of the departure stop |
| `to_stop_id` | Text | ID number of the arrival stop |
| `from_stop_seq` | Number | Stop order number along the route (1st stop, 2nd stop, etc.) |
| `to_stop_seq` | Number | Next stop order number along the route |
| `from_stop_name`| Text | Name of the departure stop (e.g. `Terminal Bairro Alto`) |
| `to_stop_name` | Text | Name of the arrival stop |
| `departure_time`| Date/Time| Exact time the bus left the departure stop |
| `arrival_time` | Date/Time| Exact time the bus arrived at the arrival stop |

---

### B. Features We Developed (Engineered by Us)
We engineered **27 additional features** to give machine learning models deep knowledge of physics, traffic, and time:

| What We Built | Features Created | Why We Built It |
| :--- | :--- | :--- |
| **Milestone 1: Physics & Dwell** | `dwell_time_sec`<br>`net_moving_sec`<br>`speed_kmh` | Calculated how long passengers spend boarding/exiting (`dwell_time_sec`) vs pure moving time (`net_moving_sec`) and speed in km/h. |
| **Milestone 2: Road Links & Time Bins** | `segment_id`<br>`distance_m`<br>`direction`<br>`time_bin_5min`<br>`time_slot`<br>`hour`, `minute`<br>`is_peak_hour`<br>`peak_period` | • Connected stops into unique road links (`segment_id`).<br>• Calculated physical road distance in meters (`distance_m`).<br>• Split the 24-hour day into 288 5-minute time slots.<br>• Flagged morning & evening rush hours (`is_peak_hour`). |
| **Milestone 3: Longitudinal Trips** | `trip_id` | Grouped consecutive stop rows into whole continuous bus journeys across the day. |
| **Milestone 4: Fleet & Traffic Baseline** | `service_category`<br>`bus_color`<br>`card_only`<br>`service_date`<br>`month`, `year`<br>`day_of_week`, `day_index`<br>`is_weekend`<br>`segment_hist_mean_sec`<br>`congestion_index`<br>`is_interpolated` | • Extracted vehicle types (Express, Feeder, Circular) and colors.<br>• Added calendar features (weekdays vs weekends).<br>• Calculated historical baseline average speed for every road link (`segment_hist_mean_sec`).<br>• Detected traffic jams (`congestion_index`).<br>• Flagged GPS quality gaps (`is_interpolated`). |

---

## 3. Numerical vs. Categorical Features

For anyone building machine learning or deep learning models, here is the exact separation of all **38 columns**:

### A. Numerical Features (18 Columns)
*These are numbers (seconds, meters, indexes, flags) you can do math on:*

| Column Name | Unit / Range | What It Represents |
| :--- | :---: | :--- |
| **`travel_time_sec`** | **Seconds ($5 - 600\text{s}$)** | **TARGET VARIABLE:** Time taken to travel between stops |
| `distance_m` | Meters ($10 - 13,000\text{m}$) | Road distance between stops |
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
| `is_interpolated` | $0 \text{ or } 1$ | 1 if GPS was smoothly filled in, 0 if raw GPS |

---

### B. Categorical Features (20 Columns)
*These are text labels, categories, or IDs that need encoding (e.g. One-Hot, Label Encoding, or Embeddings):*

| Column Name | Examples | What It Represents |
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

## 4. Key Data Insights (In Plain English)

### 1. How Long Does a Bus Take Between Two Stops?
* **Median Travel Time:** **53.5 seconds** (~0.9 minutes).
* **Mean Travel Time:** **97.3 seconds** (~1.6 minutes).
* Most trips between consecutive stops take between **35 seconds and 90 seconds**.

### 2. How Far Apart are Bus Stops?
* **Median Distance:** **312 meters**.
* Most stops are separated by **230 meters to 430 meters**, which represents a comfortable 3-to-5 minute walking distance for passengers.

### 3. How Fast Do the Buses Move?
* **Average Speed:** **21.5 km/h** in standard city traffic.
* Red BRT Express buses on dedicated central lanes reach speeds of **40 to 55 km/h**.

### 4. What Kinds of Buses are in the Dataset?
Curitiba uses color-coded buses:
* 🟧 **Orange (Alimentador - 35.7%):** Feeder buses bringing passengers from outer suburbs into terminals.
* 🟩 **Green (Interbairros - 21.1%):** Circular buses connecting neighborhoods around the city without going downtown.
* 🟨 **Yellow (Convencional - 19.8%):** Regular buses connecting inner neighborhoods to downtown.
* 🟥 **Red (Expresso BRT - 10.2%):** Giant bi-articulated red buses running on dedicated busways with raised tube stations.
* ⬜ **Silver (Linha Direta - 5.5%):** Fast "Ligeirinho" buses that only stop at select tube stations.

---

## 5. Golden Rules for Anyone Building Models on This Data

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
> The best feature for predicting the next stop's travel time is **how long the bus took at the previous stop** (`prev_travel_time_sec`). If the bus is running late right now, it will probably be late at the next stop too!

---

## 6. How to Load the Data in Python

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
