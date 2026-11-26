# Digital Twin for Urban Mobility Systems (DTUMOS)

**Author:** Vishal Singh  
**Research Focus:** Predicting bus arrival times and stop dwell times using low-frequency GPS tracking and transit network digital twins.  
**Primary Transit Network:** Curitiba, Brazil (World-famous Bus Rapid Transit network).

---

## What this project is about

Most transit apps (like Google Maps or local city transit apps) estimate bus arrival times using a naive formula: distance divided by speed. But in real-world public transit, buses spend a huge portion of their journey stopped at stations for passengers to board and exit. 

In this project, I built an end-to-end Digital Twin framework that models:
1. **Station Dwell Time:** The time a bus stays stopped at a station, calibrated by station design (raised tube stations vs street-level curbside stops).
2. **Road Travel Time:** The time a bus spends driving between stops, broken down into 5-minute time-of-day slots and adjusted for real-time congestion.

By combining calibrated dwell physics with chronological sequence modeling, our models predict bus arrival times with significantly higher accuracy than traditional static schedules.

---

## Complete Project Tree Structure

Here is the full directory tree of the repository with exact file and folder names:

```
Digital-Twin-for-Urban-Mobility-Systems/
├── COMPLETE_DATASET_ANALYSIS.md        # Full 38-feature guide (18 raw vs 20 engineered features)
├── Curitiba_Dataset_Change_Log.md      # Work log and dataset reorganization history
├── README.md                           # Main project documentation (you are here)
├── demo.ipynb                          # PyTorch deep sequence models (LSTM, Transformer, TCN, MLP)
├── requirements.txt                    # Python package dependencies
├── credentials_template.py             # Template for API keys (e.g. Delhi transit feed)
│
├── Code/                               # Master data pipelines and exploratory notebooks
│   ├── 01_Raw_Dataset – Curitiba Bus Linear Interpolation.py # Partitions raw Hugging Face data by date
│   ├── 02_Raw_Dataset – Delhi Bus Data_RealTime.py          # Real-time GTFS-RT client for Delhi transit
│   ├── 03_Complete_Compiled_Curitibia Bus Data.py           # Master compiler: builds 38-feature Parquet
│   ├── 03_EDA on Sample Data.ipynb                          # Preliminary sample data exploration
│   ├── 04_Digital_Twin_Concise_EDA.ipynb                    # Focused EDA notebook with 10 diagnostic figures
│   └── README.md                                            # Code inventory and compiler documentation
│
├── Datasets/                           # Local datasets directory (git-ignored)
│   ├── CuritibaResearch_Bus-linear-interpolation/ # Raw download from Hugging Face (4.97 GB, 3,830 files)
│   │   ├── bus_tracking/               # 1,224 daily Parquet files (GPS stop arrival pings)
│   │   ├── bus_lines/                  # 1,303 daily Parquet files (routes, categories, bus colors)
│   │   └── bus_itineraries/            # 1,303 daily Parquet files (stop coordinates, road distances)
│   ├── Processed/
│   │   └── Final_Complete_Curitiba_Compiled/
│   │       ├── curitiba_complete_features.parquet     # Master compiled file (14.68 GB, 525.6M rows, 38 cols)
│   │       └── curitiba_complete_features_sample.csv  # 1,000-row CSV preview
│   └── Delhi Bus Transit Data/         # Sample Delhi GTFS-RT ingestion files
│
├── Progress/                           # Sprint milestones and historical deliverables
│   ├── 1_Dwell Time MWE & Prototype – 01 Oct 2026/
│   │   ├── simple_mwe.py               # Working dwell extraction script (~1s runtime)
│   │   ├── prototype.html              # Interactive browser simulation of dwell physics
│   │   ├── FLOWCHART.md                # 4-step algorithm flowchart
│   │   ├── README.md                   # Milestone 1 findings (+14.4% accuracy boost)
│   │   └── data/                       # Sample Route 021 data for standalone testing
│   ├── 2_Segment Travel Times & Features – Oct 2026/
│   │   ├── extract_segment_features.py # 5-minute road link feature extractor
│   │   ├── segment_features_5min.parquet # Prototype link dataset (~549 runs)
│   │   ├── segment_features_sample.csv # 100-row preview
│   │   └── README.md                   # Explanation of 5-minute bins and congestion index
│   ├── 3_Full Scale Features & Preprocessing – Oct 2026/
│   │   ├── build_full_dataset.py       # Full-scale extraction pipeline across 88 buses
│   │   ├── full_segment_features_5min.parquet # 118,386 traversal samples (~3.1 MB)
│   │   ├── full_segment_features_sample.csv   # 100-row preview
│   │   └── README.md                   # Dataset analytics and traffic peak breakdowns
│   ├── 4_Complete Dataset Preparation/
│   │   ├── build_2020_complete_dataset.py     # Date-aware 2020 pipeline script (1,042 lines)
│   │   ├── date_aware_segment_features_sample.csv # 100-row preview
│   │   └── README.md                   # Date-matching logic to eliminate route drift
│   ├── 5_Baseline Travel Time Models/
│   │   ├── 05_Baseline_Travel_Time_Models.ipynb # Complete executed notebook (10 models)
│   │   ├── README.md                   # Scoreboard & insights (GBDT 21.1s MAE)
│   │   └── results/
│   │       ├── baseline_model_diagnostics.png # 3-panel visual error charts
│   │       └── metrics_comparison.csv  # Official comparison numbers
│   └── README.md                       # High-level summary of all sprint milestones
│
├── Minutes of Meeting/                 # Weekly team meeting agendas and mentor feedback
│   ├── 17 Sep 2026.md
│   ├── 21 Sep 2026.md
│   ├── 24 Sep 2026.md
│   ├── 24 Sep 2026 – How to find dwell time.md
│   ├── 28 Sep 2026.md
│   ├── 01 Oct 2026.md
│   ├── 05 Oct 2026.md
│   ├── 08 Oct 2026.md
│   ├── 12 Oct 2026.md
│   ├── 19 Nov 2026.md
│   └── 23 Nov 2026.md
│
├── Presentations/                      # Slide decks prepared for project reviews
│   └── Digital Twin – First Presentation (Literature Review).pptx
│
└── Resources/                          # Literature reviews, research papers, and Notion notes
```

---

## Detailed Directory Breakdown

Here is what each major folder in the project contains and why it exists:

### 1. `Progress/` (Milestones & Sprint Deliverables)
This folder documents how our system evolved sprint by sprint:
* **Milestone 1:** Proved that separating dwell time (passenger boarding) from moving time improves next-stop arrival accuracy by **+14.4%**.
* **Milestone 2:** Cut bus routes into stop-to-stop links and discretized the 24-hour day into **288 five-minute time slots**.
* **Milestone 3:** Scaled the pipeline to process 118,386 segment samples across 88 vehicles.
* **Milestone 4:** Solved "route drift" across multi-year data by pairing tracking dates with identical-date route layouts.
* **Milestone 5:** Built the sequence-aware baseline model suite (11 models, including Linear/Non-Linear Classical ML and PyTorch Trip LSTM), where **Trip LSTM achieved 21.92s MAE** (+57.9%) and **Random Forest achieved 24.78s MAE** (RMSE 45.32s, Adjusted $R^2 = 0.7135$), alongside 3-fold `GroupKFold` tree-depth tuning and a dwell-time ablation.
* **Milestone 6 (In Progress):** Preparing the Curitiba stop-segment graph structure for **Graph Neural Networks (GNN)** and **DCRNN** benchmarking against classical baselines (Random Forest, GBDT) using MAE, RMSE, and Adjusted $R^2$.

### 2. `Code/` (Production Scripts & EDA)
Houses the standalone engineering scripts that prepare data for the entire team:
* `01_Raw_Dataset – Curitiba Bus Linear Interpolation.py`: Organizes raw Parquet files by date.
* `02_Raw_Dataset – Delhi Bus Data_RealTime.py`: Ingestion client for live Delhi GTFS-RT transit feeds.
* `03_Complete_Compiled_Curitibia Bus Data.py`: Our master compiler that streams 1,224 dates into our single 14.68 GB Parquet file.
* `04_Digital_Twin_Concise_EDA.ipynb`: Exploratory data analysis notebook with 10 diagnostic figures.

### 3. `Datasets/` (Data Store - Git Ignored)
Contains all local data files:
* **Raw Hugging Face Data (`CuritibaResearch_Bus-linear-interpolation/`):** 4.97 GB across 3 tables (`bus_tracking`, `bus_lines`, `bus_itineraries`).
* **Master Compiled File (`Processed/Final_Complete_Curitiba_Compiled/`):** `curitiba_complete_features.parquet` (**14.68 GB**, **525,599,854 rows**, 38 features).
* **Delhi Transit Snapshots (`Delhi Bus Transit Data/`):** Sample real-time GTFS-RT CSV snapshots.

### 4. `Minutes of Meeting/` & `Presentations/`
* Contains meeting minutes from our weekly discussions with our mentor from September through November 2026.
* Contains our formal review slide deck ([`Presentations/Digital Twin – First Presentation (Literature Review).pptx`](Presentations/Digital%20Twin%20%E2%80%93%20First%20Presentation%20%28Literature%20Review%29.pptx)).

---

## Quick Start & Setup

### 1. Set up your Python environment
```bash
# Clone the repository and enter the directory
git clone https://github.com/vishall211/Digital-Twin-for-Urban-Mobility-Systems.git
cd "Digital-Twin-for-Urban-Mobility-Systems"

# Set up and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. How to safely load the master dataset
Because the master compiled file is 14.68 GB, loading the whole file at once with `pandas.read_parquet()` will consume ~50 GB of RAM. Always stream row groups using `pyarrow.parquet.ParquetFile`:

```python
import pyarrow.parquet as pq

# Open the file handle
file_path = "Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet"
pf = pq.ParquetFile(file_path)

# Load 1 full day of operations into memory in ~0.5s (~120 MB RAM):
cols = ['departure_time', 'vehicle', 'line_code', 'distance_m', 'dwell_time_sec', 'travel_time_sec']
df_day = pf.read_row_group(0, columns=cols).to_pandas()

print(f"Loaded {len(df_day):,} records for {df_day['departure_time'].iloc[0].strftime('%Y-%m-%d')}")
print(df_day.head())
```

### 3. Run the Milestone 5 Baseline Models
To see the official benchmark comparison (with Adjusted $R^2$, tree-depth CV, and dwell-time ablation across 11 models):
```bash
jupyter lab "Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb"
```
Click **"Run All"** — it executes through all 11 models (baselines, linear/non-linear classical ML, and PyTorch Trip LSTM) in under 20 seconds.
