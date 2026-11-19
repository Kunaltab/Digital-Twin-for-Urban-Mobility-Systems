# Code Directory — Pipeline Scripts & Exploratory Notebooks

This folder contains the core data engineering, ingestion, data cleaning, exploratory analysis, and master dataset compilation pipelines for the **Digital Twin for Urban Mobility Systems (DTUMOS)** project.

---

## 📂 Scripts & Notebooks Inventory

| File | Type | Primary Purpose | Key Outputs / Artifacts |
| :--- | :--- | :--- | :--- |
| **[`Complete_Compiled_Curitibia Bus Data.py`](Complete_Compiled_Curitibia%20Bus%20Data.py)** | Python Script (565 lines) | **Master Unified Compilation Pipeline.** Processes all available years (2017–2026) and all Curitiba bus routes into a single consolidated Parquet file with zero artificial filters. | `Datasets/Processed/Complete_Curitiba_Compiled/curitiba_complete_features.parquet` (38 features)<br/>`curitiba_complete_features_sample.csv` (1,000 rows) |
| **[`01_Raw_Dataset – Curitiba Bus Linear Interpolation.py`](01_Raw_Dataset%20%E2%80%93%20Curitiba%20Bus%20Linear%20Interpolation.py)** | Python Script | Reorganizes raw Hugging Face Parquet snapshots into human-readable date partitions (`YYYY/Mon/DD-Mon-YYYY`) across itineraries, tracking, and lines. | 3,830 partitioned Parquet files (~5.1 GB) in `Datasets/CuritibaResearch_Bus-linear-interpolation/` |
| **[`02_Clean_Sample_Dataset.py`](02_Clean_Sample_Dataset.py)** | Python Script | Performs data quality audits, detects duplicate keys, and correlates `next_stop_delta_s` against geodesic Haversine distance ($R^2 > 0.99$). | Data validation reports & distance audit metrics |
| **[`Raw_Dataset – Delhi Bus Data_RealTime.py`](Raw_Dataset%20%E2%80%93%20Delhi%20Bus%20Data_RealTime.py)** | Python Script | Real-time GTFS-RT Protocol Buffer ingestion client for Delhi bus transit (DIMTS/DTC) for cross-city transferability tests. | Live vehicle position snapshots |
| **[`03_EDA on Sample Data.ipynb`](03_EDA%20on%20Sample%20Data.ipynb)** | Jupyter Notebook (62 cells) | Deep Exploratory Data Analysis covering ping intervals, route layouts, speed distributions, and stop arrival times. | Comprehensive charts & distribution histograms |
| **[`Digital_Twin_Concise_EDA.ipynb`](Digital_Twin_Concise_EDA.ipynb)** | Jupyter Notebook (25 cells) | Executive summary EDA highlighting dwell time mechanics, rush hour drops, and corridor comparisons for stakeholder reviews. | Visual dashboards and key findings |

---

## 🌟 Master Compilation Pipeline: `Complete_Compiled_Curitibia Bus Data.py`

This script was designed to eliminate the limitations of small sample batches and provide machine learning researchers (Priya & Nishant) with an unconstrained, production-grade dataset for training arrival-time prediction and digital twin models.

### Key Architectural Highlights:
1. **Zero Artificial Constraints:** By default, processes all 1,224 available observation dates (2017–2026) and all Curitiba bus routes.
2. **High-Performance Vectorization:** Replaces row-by-row iteration with vectorized Pandas shift operations (`shift(-1)`), boosting extraction speed to **~800,000 segment traversals per second** (~1.2 seconds per operational day).
3. **Flat RAM Streaming via PyArrow:** Streams processed batches date-by-date directly to disk using `pyarrow.parquet.ParquetWriter(..., compression="snappy")`. This guarantees memory usage remains flat (~200–400 MB) even when processing gigabytes of raw GPS tracking.
4. **Canonical 38-Feature Schema:** Consolidates all engineered features from Milestones 1 through 4 into a unified format:
   * **Target ($y$):** `travel_time_sec` (inter-stop traversal duration).
   * **Dwell & Physics (Milestone 1):** `dwell_time_sec` (category-aware dwell priors), `net_moving_sec` (pure road driving time).
   * **Segment Dynamics (Milestone 2):** `segment_id`, `from_stop_id`, `to_stop_id`, `from_stop_seq`, `to_stop_seq`, `from_stop_name`, `to_stop_name`, `distance_m`, `speed_kmh`, `time_bin_5min`, `time_slot`, `is_peak_hour`, `peak_period`, `segment_hist_mean_sec`, `congestion_index`.
   * **Vehicle Trips (Milestone 3):** `trip_id`, `vehicle`, `line_code`.
   * **Operational & Calendar Metadata (Milestone 4):** `service_date`, `line_name`, `itinerary_id`, `service_category`, `bus_color`, `card_only`, `direction`, `hour`, `minute`, `day_of_week`, `day_index`, `is_weekend`, `month`, `year`, `is_interpolated`.

### Command-Line Usage:
```bash
# Run default full compilation (all years, all lines)
python "Code/Complete_Compiled_Curitibia Bus Data.py"

# Compile specific years only (e.g., 2020 and 2021)
python "Code/Complete_Compiled_Curitibia Bus Data.py" --years 2020,2021

# Compile specific bus lines only (e.g., lines 020 and 021)
python "Code/Complete_Compiled_Curitibia Bus Data.py" --lines 020,021

# Adjust batch commit size (default: 50 dates per flush)
python "Code/Complete_Compiled_Curitibia Bus Data.py" --chunk-size 100
```

---

## 🔗 Relationship Between `Code/` and `Progress/`

* **`Progress/`** contains milestone-specific sprint deliverables and historical progression (e.g. M1 dwell prototype, M2 5-min link features, M3 multi-vehicle scaling, and M4 date-aware 2020 baseline dataset).
* **`Code/`** houses repository-wide production scripts, ingestion utilities, master compilers, and shared exploratory analysis notebooks.
