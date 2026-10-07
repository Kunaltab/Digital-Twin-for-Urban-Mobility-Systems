# 📁 `2_Segment Travel Times & Features – Oct 2026/` — Milestone 2: 5-Minute Road Segment Feature Engineering

> [!NOTE]
> ### 🧭 Historical Context & Origin (Why This Milestone Exists)
> * **Created On:** 07 October 2026
> * **Meeting Reference:** [Minutes of Meeting — 01 Oct 2026 (Section 3: Data needed for better predictions)](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Minutes%20of%20Meeting/01%20Oct%202026.md#L31-L36) & [MOM — 05 Oct 2026 (Roadmap & Preprocessing)](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Minutes%20of%20Meeting/05%20October%202026.md#L14-L18).
> * **Core Recommendation:** *"Divide each bus route into smaller road segments... prepare segment-wise travel or traffic data in five-minute intervals, with the day and time attached."*
> * **Role in Project:** This milestone bridges raw GPS/AVL tracking data and machine learning modeling. It produces the **official training dataset** needed by Priya and Nishant to benchmark ANN, Kalman Filter, Random Forest, and Lasso regression models.

---

## 🗂️ Files in This Directory

| File | Purpose |
| :--- | :--- |
| **[`extract_segment_features.py`](extract_segment_features.py)** | Script that processes route itineraries and GPS pings, cuts trips into physical stop-to-stop links, bins into 5-minute intervals, and computes features. |
| **[`segment_features_5min.parquet`](segment_features_5min.parquet)** | The complete feature dataset saved in high-performance Snappy Parquet format. |
| **[`segment_features_sample.csv`](segment_features_sample.csv)** | A 100-row CSV preview for quick visual inspection in Excel, VS Code, or Numbers. |
| **[`README.md`](README.md)** | (You are here) Data dictionary, methodology, and modeling instructions. |

---

## 📊 Feature Schema & Data Dictionary

| Feature Name | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `trip_id` | `str` | Unique identifier for the vehicle trip | `TRIP_001_MB300` |
| `vehicle` | `str` | Vehicle fleet ID | `MB300` |
| `line_code` | `str` | Transit line code | `021` |
| `segment_id` | `str` | Unique identifier for the road link $(s \to s+1)$ | `SEG_001_002` |
| `from_stop_seq` | `int` | Sequence number of origin stop | `1` |
| `to_stop_seq` | `int` | Sequence number of destination stop | `2` |
| `from_stop_name` | `str` | Name of origin station | `Rua Ver. Garcia Rodrigues...` |
| `to_stop_name` | `str` | Name of destination station | `Rua Pedro Fabri, 241...` |
| `distance_m` | `float` | Road link distance in meters | `331.0` |
| `departure_time` | `datetime` | Observed departure timestamp | `2017-07-07 23:27:21` |
| `arrival_time` | `datetime` | Observed arrival timestamp | `2017-07-07 23:28:26` |
| **`travel_time_sec`** | `float` | **Target Variable ($y$):** Total traversal time across link | `64.8` |
| `dwell_time_sec` | `float` | Extracted dwell time at origin stop (from Milestone 1) | `11.9` |
| `net_moving_sec` | `float` | Pure driving time between stops (`travel_time - dwell_time`) | `52.9` |
| `speed_kmh` | `float` | Average vehicle speed across link in km/h | `18.39` |
| **`time_bin_5min`** | `int` | **5-minute bucket index** throughout the 24h day ($0 \dots 287$) | `281` |
| `time_slot` | `str` | Human-readable 5-minute interval string | `23:25-23:30` |
| `hour` | `int` | Hour of day ($0 \dots 23$) | `23` |
| `minute` | `int` | Minute of hour ($0 \dots 59$) | `27` |
| `day_of_week` | `str` | Day name | `Friday` |
| `day_index` | `int` | Day index (Monday = 0, Sunday = 6) | `4` |
| `is_weekend` | `int` | Binary flag (0 = Weekday, 1 = Weekend) | `0` |
| `is_peak_hour` | `int` | Binary flag (1 = Peak hour, 0 = Off-peak) | `0` |
| `peak_period` | `str` | Traffic category: Morning Peak, Evening Peak, or Off-Peak | `Off-Peak` |
| `segment_hist_mean_sec` | `float` | Baseline historical mean travel time for this specific road link | `68.2` |
| **`congestion_index`** | `float` | Ratio of actual travel time to historical mean ($>1.0$ is delayed) | `0.95` |

---

## 📈 Summary Analytics (Curitiba Line 021)

* **Total Samples Extracted:** 549 segment traversals across 112 unique road segments.
* **5-Minute Intervals Captured:** 138 distinct intervals throughout the day.
* **Traffic Insights by Period:**
  * **Morning Peak (07:00–09:30):** Avg Speed = **30.08 km/h** | Avg Travel Time = **44.87s** | Congestion Index = **0.70**
  * **Evening Peak (17:00–19:30):** Avg Speed = **19.37 km/h** | Avg Travel Time = **80.34s** | Congestion Index = **1.14**
  * **Off-Peak:** Avg Speed = **21.51 km/h** | Avg Travel Time = **75.42s** | Congestion Index = **0.99**

---

## 🚀 How to Run the Feature Extractor

To regenerate or update the feature dataset:
```bash
.venv/bin/python3 "Progress/2_Segment Travel Times & Features – Oct 2026/extract_segment_features.py"
```

## 🧠 How the Modeling Team (Priya & Nishant) Uses This

In Milestone 3 (or any Python script), load the dataset directly:

```python
import pandas as pd

# Load the feature dataset
df = pd.read_parquet("Progress/2_Segment Travel Times & Features – Oct 2026/segment_features_5min.parquet")

# Features for training
X = df[["distance_m", "time_bin_5min", "hour", "day_index", "is_peak_hour", "dwell_time_sec", "segment_hist_mean_sec"]]

# Target: segment travel time in seconds
y = df["travel_time_sec"]

print(f"Loaded {len(X)} training samples ready for ANN / ML models!")
```

