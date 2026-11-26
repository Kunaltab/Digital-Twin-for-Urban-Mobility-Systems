# Project Milestones & Progress

**Maintainer:** Vishal Singh  
**Project:** Digital Twin for Urban Mobility Systems  
This folder tracks our progress week by week, following our team meetings and tasks assigned by our mentor.

---

## Roadmap

```
Progress/
├── README.md                                          <-- (You are here)
│
├── 1_Dwell Time MWE & Prototype – 01 Oct 2026/        <-- [Done] Proved dwell time extraction (+14.4% accuracy boost)
│   ├── simple_mwe.py                                  <-- Python code for the demo
│   ├── prototype.html                                 <-- Interactive browser demo
│   ├── FLOWCHART.md                                   <-- 4-step diagram of how it works
│   └── data/                                          <-- Sample data for route 021
│
├── 2_Segment Travel Times & Features – Oct 2026/      <-- [Done] Prototype 5-minute road segment features
│   ├── extract_segment_features.py                    <-- Feature extraction script
│   ├── segment_features_5min.parquet                  <-- Prototype dataset (~549 runs)
│   └── segment_features_sample.csv                    <-- 100-row preview
│
├── 3_Full Scale Features & Preprocessing – Oct 2026/  <-- [Done] Full-scale dataset (118,386 samples) for ML models
│   ├── build_full_dataset.py                          <-- Production pipeline script
│   ├── full_segment_features_5min.parquet             <-- Full-scale training dataset (~3.1 MB)
│   └── full_segment_features_sample.csv               <-- 100-row preview
│
├── 4_Complete Dataset Preparation/                    <-- [Done] 2020 dataset and full multi-year pipeline
│   ├── build_2020_complete_dataset.py                 <-- Production pipeline script (1,049 lines)
│   ├── date_aware_segment_features_sample.csv         <-- 100-row preview
│   └── README.md                                      <-- Pipeline & schema documentation
│
├── 5_Baseline Travel Time Models/                     <-- [Done] Sequence-aware baseline model suite (11 models)
│   ├── 05_Baseline_Travel_Time_Models.ipynb           <-- Self-contained modeling notebook
│   ├── README.md                                      <-- Leaderboard & findings
│   └── results/                                       <-- metrics_comparison.csv & diagnostic PNGs
│
├── 6_Deep Learning & Sequence Models/                 <-- [In Progress] Graph Neural Networks (GNN / DCRNN), LSTM, Transformer, TCN
```

---

## Milestone Details

### 1. Dwell Time MWE & Prototype (01 Oct 2026)
* **Goal:** Prove that we can calculate bus stop dwell time (passenger boarding/alighting time) from GPS pings, and see if it actually improves arrival time predictions.
* **How it works:** We put a 30-meter stop zone (15m before and 15m after each stop). Inside that zone the bus is stopped for passengers; between stops it is driving on the road.
* **Result:** Adding dwell time reduced arrival prediction error from **29.5s to 25.2s** (a **14.4% improvement**).
* **Meeting Reference:** [Minutes of Meeting — 01 Oct 2026](../Minutes%20of%20Meeting/01%20Oct%202026.md)

---

### 2. Segment Travel Times & Features Prototype (07 Oct 2026)
* **Goal:** Break down the bus route into stop-to-stop road links and calculate travel times in 5-minute intervals on a small verified working sample.
* **Why this matters:** I wanted to test and debug the feature extraction logic in 2 seconds before running it on millions of rows.
* **Result:** Extracted 549 segment runs across 112 road segments. Evening peak speeds dropped to ~19 km/h compared to ~30 km/h in the morning.
* **Meeting Reference:** [Minutes of Meeting — 01 Oct 2026 (Section 3)](../Minutes%20of%20Meeting/01%20Oct%202026.md)

---

### 3. Full-Scale Feature Dataset (12 Oct 2026)
* **Goal:** Scale the extraction pipeline across multiple days and vehicles.
* **Result:** Extracted **118,386 segment traversal samples** across **88 bus vehicles** covering **240 out of 288 daily 5-minute bins**.
* **Deliverable:** `full_segment_features_5min.parquet` (~3.1 MB).

---

### 4. Date-Aware Complete Dataset Preparation (Nov 2026)
* **Goal:** Ingest the date-partitioned Curitiba dataset from Hugging Face, pairing daily tracking with identical-date route layouts and operational metadata.
* **Why this matters:** Curitiba changed several route shapes and stop locations between 2017 and 2026. Matching tracking with the route file from that exact same date prevents "route drift".
* **Deliverables:**
  * Master All-Years Compiler: [`Code/03_Complete_Compiled_Curitibia Bus Data.py`](../Code/03_Complete_Compiled_Curitibia%20Bus%20Data.py)
  * Master Parquet Output: `Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet` (14.68 GB, 525M rows across 1,224 days).
  * 38-feature unified schema combining dwell times, physical road distances, 5-minute time bins, rush hours, and congestion baselines.

---

### 5. Baseline Travel Time Models (Nov 2026)
* **Goal:** Test whether machine learning actually beats simple historical averages and physics formulas, using strict chronological splitting to prevent data leakage.
* **Approach:** Structured each bus trip as a connected sequence of stops, passing the previous stop's actual travel time (`prev_travel_time_sec`) forward.
* **Top Performers:** **Trip LSTM** achieved **21.92s MAE** (+57.9% over median guessing), while **Random Forest** achieved **24.78s MAE** with the highest **Adjusted $R^2 = 0.7135$** (followed by GBDT at **27.99s MAE**). Includes 3-fold `GroupKFold` tree-depth tuning, SVM (`SVR`), and a dwell-time ablation study.
* **Deliverables:**
  * Complete interactive notebook: [`Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb`](5_Baseline%20Travel%20Time%20Models/05_Baseline_Travel_Time_Models.ipynb)
  * Findings & scoreboard: [`Progress/5_Baseline Travel Time Models/README.md`](5_Baseline%20Travel%20Time%20Models/README.md)
  * Results CSV: `Progress/5_Baseline Travel Time Models/results/metrics_comparison.csv`

---

### 6. Deep Learning & Graph-Based Sequence Models (In Progress)
* **Goal:** Model corridor-wide delay propagation on the full Curitiba dataset using **Graph Neural Networks (GNNs)**, **Diffusion Convolutional Recurrent Neural Networks (DCRNN)**, and sequence architectures (LSTM, causal Transformers, and TCNs as prototyped in `demo.ipynb`).
* **Next Steps (from 19 Nov & 23 Nov 2026 Meetings):**
  * Prepare the Curitiba stop-and-segment network as a graph (nodes and edges) for GNN/DCRNN training.
  * Benchmark against implemented classical baselines (such as Random Forest and GBDT) using **MAE**, **RMSE**, and **Adjusted $R^2$**.
  * Structure the methodology around three sub-objectives: data preparation, model architecture, and evaluation.
