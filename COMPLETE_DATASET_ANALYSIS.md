# 📊 Complete Dataset Analysis: Curitiba Transit System

### Digital Twin for Urban Mobility Systems
**Master Dataset File:** `curitiba_complete_features.parquet`  
**Location:** [`Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet`](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet)

---

## 1. Executive Summary & Master Dataset Specifications

This dataset represents the consolidated, model-ready longitudinal bus transit operations of **Curitiba, Brazil** — one of the world's most renowned Bus Rapid Transit (BRT) networks. It combines high-frequency GPS tracking, route schedules, GIS stop locations, calibrated boarding dwell physics, and road segment congestion metrics into a single unified Parquet dataset.

| Dataset Metric | Official Value | Description |
| :--- | :---: | :--- |
| **File Format** | **Apache Parquet (Snappy)** | Columnar, partitioned by operational date |
| **File Size on Disk** | **14.68 GB** | Highly compressed binary storage |
| **Total Record Count** | **525,599,854 rows** | Stop-to-stop bus transitions |
| **Operational Days** | **1,224 days** | Longitudinal records spanning multiple years |
| **Temporal Span** | **2017-01-26 to 2026-06-02** | Multi-year historical transit operations |
| **Row Groups** | **1,224 row groups** | Exactly 1 self-contained row group per day |
| **Total Features** | **38 columns** | Spatial, temporal, kinematic, and categorical |

---

## 2. Transit Network & Topology Scale

The dataset covers the entirety of Curitiba's integrated transit network (*Rede Integrada de Transporte - RIT*):

```
                        ┌──────────────────────────────────────────────┐
                        │        Curitiba RIT Transit Network          │
                        │    525.6M Observations across 1,224 Days     │
                        └──────────────────────┬───────────────────────┘
                                               │
        ┌──────────────────────┬───────────────┴───────────────┬──────────────────────┐
        ▼                      ▼                               ▼                      ▼
  295 Bus Lines          1,570 Vehicles                  8,366 Segments         7,086 Stops
  (Line Codes)        (Fleet Identifiers)               (Road Graph Links)   (Tube & Curbside)
```

* **Bus Lines (`line_code`):** **295 lines**, ranging from high-capacity express busways to neighborhood feeders.
* **Vehicle Fleet (`vehicle`):** **1,570 distinct vehicles**, including standard 12m buses, articulated 18m buses, and bi-articulated 28m BRT coaches.
* **Road Network Segments (`segment_id`):** **8,366 directed physical road links** connecting consecutive bus stop pairs.
* **Transit Stops (`from_stop_id`, `to_stop_id`):** **7,086 distinct stops**, including raised glass tube stations (*estações tubo*) and conventional curbside stops.

---

## 3. Target Variable Analysis: Travel Time (`travel_time_sec`)

The core prediction target for the Digital Twin is **`travel_time_sec`** — the time taken for a bus to depart one stop and arrive at the subsequent stop.

### Statistical Summary

| Metric | Seconds | Minutes | Interpretation |
| :--- | :---: | :---: | :--- |
| **Count** | **525,599,854** | — | Total observed transitions |
| **Mean** | **97.35 s** | ~1.62 min | Influenced by longer express segments |
| **Standard Deviation** | **456.71 s** | — | Long-tail variance due to layovers |
| **Minimum** | **0.01 s** | — | GPS jitter / simultaneous pings (filtered out) |
| **5th Percentile** | **15.00 s** | 0.25 min | Very short adjacent stops |
| **25th Percentile (Q1)**| **34.33 s** | ~0.57 min | Short urban hops |
| **50th Percentile (Median)** | **53.50 s** | ~0.89 min | **True typical travel time** |
| **75th Percentile (Q3)**| **89.33 s** | ~1.49 min | Moderate traffic / longer link |
| **95th Percentile** | **324.25 s** | ~5.40 min | Peak congestion or long suburban link |
| **99th Percentile** | **609.92 s** | ~10.16 min | Heavy congestion / express route |
| **Maximum** | **44,514 s** | ~12.3 hrs | Overnight parking / terminal holding |

### Recommended Outlier Filtering Rules for Modeling
To ensure physical realism during machine learning:
$$\text{Valid Travel Times} = [5.0\text{ s}, 600.0\text{ s}]$$
$$\text{Valid Distance} > 10.0\text{ m}$$
* Drops GPS teleportation artifacts ($<5\text{s}$)
* Drops terminal layovers and depot pauses ($>10\text{ minutes}$)

---

## 4. Kinematics & Physical Features

### Physical Distance (`distance_m`)
* **Median:** **312.4 meters**
* **Mean:** **445.2 meters**
* **Interquartile Range (IQR):** 236.7m to 433.5m
* **Insight:** Most urban stops in Curitiba are spaced roughly 300 to 450 meters apart, allowing convenient pedestrian walking catchments.

### Calibrated Dwell Time (`dwell_time_sec`)
* **Median:** **14.0 seconds**
* **Mean:** **13.7 seconds**
* **Range:** 0.0s to 22.0s
* **Insight:** Calibrated in Milestone 1 using official Curitiba transit operational guidelines:
  * Tube stations (*estações tubo*) with level boarding: ~10s to 14s.
  * Conventional curbside boarding with onboard fare validation: ~16s to 22s.

### Segment Speed (`speed_kmh`)
* **Median Operating Speed:** **21.5 km/h**
* **Interquartile Range:** 14.9 km/h to 30.2 km/h
* **Insight:** Typical operating commercial speed in mixed urban traffic. On dedicated BRT express corridors (*canaletas exclusivas*), speeds regularly reach 40–55 km/h.

---

## 5. Fleet Hierarchy & Service Categories

Curitiba organizes its public transport through distinct functional service tiers and color-coded vehicles:

| Service Category | Vehicle Color | Share of Total Records | Role in Urban Mobility |
| :--- | :--- | :---: | :--- |
| **ALIMENTADOR** | 🟧 **Orange (Laranja)** | **35.7%** | Feeder buses connecting outer residential neighborhoods to integration terminals. |
| **INTERBAIRROS** | 🟩 **Green (Verde)** | **21.1%** | Orbital / circumferential routes connecting districts without passing through downtown. |
| **CONVENCIONAL** | 🟨 **Yellow (Amarela)** | **19.8%** | Standard radial routes connecting inner neighborhoods to the central business district. |
| **EXPRESSO** | 🟥 **Red (Vermelha)** | **10.2%** | High-capacity bi-articulated BRT buses operating in dedicated central busways (*canaletas*). |
| **TRONCAL** | 🟨 **Yellow / Orange** | **6.2%** | Trunk lines linking high-density corridors directly into transport terminals. |
| **LINHA DIRETA** | ⬜ **Silver (Prata)** | **5.5%** | Express "Ligeirinho" buses with few stops, stopping only at raised tube stations. |
| **MADRUGUEIRO** | ⬛ **Black / Dark** | **0.7%** | Night owl services operating between midnight and 05:00 AM. |
| **OUTROS / SPECIAL**| 🟦 **Blue / White** | **0.8%** | Special services, tourist lines (*Jardineira*), and hospital loops. |

---

## 6. Temporal & Congestion Dynamics

### Rush Hour vs. Off-Peak Operations
* **Morning Peak (`AM_PEAK`):** **07:00 – 09:00**
  * Strong inbound directional asymmetry towards downtown employment centers.
* **Evening Peak (`PM_PEAK`):** **17:00 – 19:30**
  * Highest network-wide congestion, corridor queue spillovers, and longest travel times.
* **Off-Peak (`OFF_PEAK`):** **09:30 – 16:30 and 20:00 – 23:00**
  * Average speeds increase by **~18%** compared to peak congestion.

### 5-Minute Time Bins (`time_bin_5min`)
* The operational day is discretized into **288 five-minute bins** ($0 \dots 287$).
* For machine learning, cyclical features are engineered:
  $$\sin\left(\frac{2\pi \cdot \text{bin}}{288}\right), \quad \cos\left(\frac{2\pi \cdot \text{bin}}{288}\right)$$
  This guarantees that 23:55 (bin 287) and 00:00 (bin 0) are recognized as continuous in time.

---

## 7. Data Quality & Integrity Checks

1. **Completeness & Nulls:**
   * Core numerical features (`distance_m`, `travel_time_sec`, `departure_time`) have **0% missing values**.
   * Station names and line metadata have complete coverage through joined transit GTFS tables.
2. **GPS Interpolation (`is_interpolated`):**
   * **88.6%** of transitions are based on direct, contiguous GPS pings.
   * **11.4%** use linear trajectory interpolation where GPS pings experienced temporary transmission latency ($>30\text{s}$).
3. **Data Leakage Safeguards (Crucial for Modeling):**
   * **Target-Derived Columns:** `net_moving_sec`, `speed_kmh`, and `congestion_index` are computed from `travel_time_sec`.
   * **Rule:** Never use these three columns as inputs when training travel-time predictive models, as they leak the target answer.
4. **Trip Continuity:**
   * Sorting by `['service_date', 'vehicle', 'itinerary_id', 'departure_time']` reconstructs **30,500+ true connected bus trips per day**, enabling sequential lag features (`prev_travel_time_sec`) and deep sequence models (LSTM, Transformers).

---

## 8. Complete 38-Column Feature Catalog

| # | Column Name | Data Type | Role in Pipeline | Description |
| :-: | :--- | :---: | :---: | :--- |
| **1** | `trip_id` | `string` | Identifier | Unique identifier for the bus trip |
| **2** | `service_date` | `string` | Partition Key | Operational date (`YYYY-MM-DD`) |
| **3** | `vehicle` | `string` | Entity ID | Unique bus fleet identification code (e.g., `BA002`) |
| **4** | `line_code` | `string` | Categorical | Route number identifier (e.g., `342`, `203`, `500`) |
| **5** | `line_name` | `string` | Metadata | Human-readable route name |
| **6** | `itinerary_id` | `string` | Route Variant | Specific route direction and path variation ID |
| **7** | `service_category` | `string` | Categorical | Service tier (`ALIMENTADOR`, `EXPRESSO`, `TRONCAL`, etc.) |
| **8** | `bus_color` | `string` | Categorical | Livery color representing service function |
| **9** | `card_only` | `boolean` | Operational | True if the line only accepts contactless transit cards |
| **10**| `direction` | `string` | Spatial | Route direction (`IDA` = outbound, `VOLTA` = inbound) |
| **11**| `segment_id` | `string` | Graph Edge | Unique road link ID (`from_stop_id` $\to$ `to_stop_id`) |
| **12**| `from_stop_id` | `string` | Graph Node | Identifier of the departure bus stop |
| **13**| `to_stop_id` | `string` | Graph Node | Identifier of the arrival bus stop |
| **14**| `from_stop_seq` | `int32` | Sequence | Stop sequence order number at departure |
| **15**| `to_stop_seq` | `int32` | Sequence | Stop sequence order number at arrival |
| **16**| `from_stop_name` | `string` | Metadata | Human-readable name of departure stop |
| **17**| `to_stop_name` | `string` | Metadata | Human-readable name of arrival stop |
| **18**| `distance_m` | `float64` | **Core Feature** | Physical road segment length in meters |
| **19**| `departure_time` | `timestamp`| Temporal | Actual timestamp when bus left departure stop |
| **20**| `arrival_time` | `timestamp`| Temporal | Actual timestamp when bus arrived at next stop |
| **21**| `travel_time_sec` | `float64` | **Target (y)** | Total travel duration between stops in seconds |
| **22**| `dwell_time_sec` | `float64` | Physical Feature| Calibrated passenger boarding & alighting dwell time |
| **23**| `net_moving_sec` | `float64` | Target-Derived | Travel time minus dwell time (*do not use as input*) |
| **24**| `speed_kmh` | `float64` | Target-Derived | Segment travel speed in km/h (*do not use as input*) |
| **25**| `hour` | `int32` | Temporal | Hour of departure ($0 \dots 23$) |
| **26**| `minute` | `int32` | Temporal | Minute of departure ($0 \dots 59$) |
| **27**| `time_bin_5min` | `int32` | Temporal | 5-minute discretized daily time slot ($0 \dots 287$) |
| **28**| `time_slot` | `string` | Categorical | Period of day (`MORNING_PEAK`, `EVENING_PEAK`, etc.) |
| **29**| `day_of_week` | `string` | Temporal | Day of week name (`Monday`, `Tuesday`, etc.) |
| **30**| `day_index` | `int32` | Temporal | Day of week index ($0 = \text{Monday}, 6 = \text{Sunday}$) |
| **31**| `is_weekend` | `int32` | Binary Flag | 1 for Saturday/Sunday, 0 for weekdays |
| **32**| `is_peak_hour` | `int32` | Binary Flag | 1 during morning or evening peak rush hours |
| **33**| `peak_period` | `string` | Categorical | Peak designation (`AM_PEAK`, `PM_PEAK`, `OFF_PEAK`) |
| **34**| `segment_hist_mean_sec`| `float64` | Prior Feature | Long-term historical average travel time for this link |
| **35**| `congestion_index` | `float64` | Target-Derived | Observed travel time $\div$ historical mean (*target-derived*) |
| **36**| `month` | `int32` | Temporal | Calendar month ($1 \dots 12$) |
| **37**| `year` | `int32` | Temporal | Operational year |
| **38**| `is_interpolated` | `int32` | Quality Flag | 1 if trajectory was linearly interpolated, 0 if raw GPS |
