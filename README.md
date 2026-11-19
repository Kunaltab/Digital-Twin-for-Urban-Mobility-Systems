# Digital Twin for Urban Mobility Systems (DTUMOS)

A research project focused on predicting bus arrival times and estimating stop dwell times (the time buses spend stopped for passengers) using low-frequency GPS tracking data.

---

## What this project is about

Standard transit apps usually predict bus arrival times using simple distance and speed, ignoring how long the bus actually stays stopped at stations. By calculating dwell time at each bus stop and dividing routes into 5-minute road segments, our models achieve much higher arrival time accuracy.

---

## Folder Structure

```
.
├── Progress/                     # Sprint milestones and deliverables
│   ├── 1_Dwell Time MWE & Prototype – 01 Oct 2026/
│   │   ├── simple_mwe.py         # Working dwell time script (~1 sec to run)
│   │   ├── prototype.html        # Interactive animated browser demo
│   │   ├── FLOWCHART.md          # 4-step diagram of how the system works
│   │   └── data/                 # Sample data for route 021
│   │
│   ├── 2_Segment Travel Times & Features – Oct 2026/
│   │   ├── extract_segment_features.py     # Generates 5-minute road features
│   │   ├── segment_features_5min.parquet   # Prototype dataset (~549 runs)
│   │   └── segment_features_sample.csv     # 100-row preview in CSV
│   │
│   ├── 3_Full Scale Features & Preprocessing – Oct 2026/
│   │   ├── build_full_dataset.py           # Full-scale pipeline script
│   │   ├── full_segment_features_5min.parquet # Production dataset (118,386 runs, ~3.1 MB)
│   │   └── full_segment_features_sample.csv   # 100-row preview in CSV
│   │
│   ├── 4_Complete Dataset Preparation/     # Milestone 4.10: Year 2020 complete dataset (15.15M samples)
│   │   ├── build_2020_complete_dataset.py  # Production pipeline script (1,042 lines)
│   │   ├── date_aware_segment_features_5min.parquet # Multi-line test dataset (617k runs, ~13.1 MB)
│   │   ├── date_aware_segment_features_sample.csv   # 100-row preview in CSV
│   │   └── README.md                       # Complete pipeline & schema documentation
│   │
│   └── 5_Baseline Travel Time Models/      # Milestone 5: Leak-free baseline model benchmark suite
│       ├── 05_Baseline_Travel_Time_Models.ipynb # Complete, self-contained modeling notebook (9 models)
│       ├── README.md                       # Benchmark leaderboard & insights
│       └── results/                        # Metrics CSV & diagnostic plots
│
├── Code/                         # Dataset preparation and compilation scripts
│   ├── 01_Raw_Dataset – Curitiba Bus Linear Interpolation.py # Organizes raw data from Hugging Face
│   ├── 02_Raw_Dataset – Delhi Bus Data_RealTime.py           # Real-time GTFS-RT ingestion for Delhi
│   ├── 03_Complete_Compiled_Curitibia Bus Data.py            # Master pipeline: compiles all years/lines (38 features)
│   └── 04_Digital_Twin_Concise_EDA.ipynb                     # Clean, focused Exploratory Data Analysis
├── Datasets/                     # Local data folder (git-ignored)
│   ├── CuritibaResearch_Bus-linear-interpolation/ # Raw 3,830 partitioned Parquet files (~5.1 GB across 2017–2026)
│   ├── Processed/
│   │   ├── Complete_Curitiba_Compiled/ # Master compiled single Parquet dataset (38 features)
│   │   └── 2020_Baseline/              # Master 2020 dataset (15,154,816 rows, ~97.9 MB)
│   └── Delhi Bus Transit Data/   # Local test ingestion folder
├── Minutes of Meeting/           # Team meeting notes from each week
├── Resources/                    # Research papers, preliminary reports, and Notion exports
├── Curitiba_Dataset_Change_Log.md # Work log and dataset reorganization history
└── requirements.txt              # Python dependencies
```

---

## Quick Start

### 1. Set up the Python environment
```bash
# Activate your virtual environment
source .venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### 2. Run the Dwell Time benchmark (Milestone 1)
```bash
python "Progress/1_Dwell Time MWE & Prototype – 01 Oct 2026/simple_mwe.py"
```
Or double-click [`Progress/1_Dwell Time MWE & Prototype – 01 Oct 2026/prototype.html`](Progress/1_Dwell%20Time%20MWE%20%26%20Prototype%20%E2%80%93%2001%20Oct%202026/prototype.html) to open the interactive simulation in your browser.

### 3. Generate 5-Minute Segment Features (Milestone 2)
```bash
python "Progress/2_Segment Travel Times & Features – Oct 2026/extract_segment_features.py"
```
This processes the route into stop-to-stop segments and creates `segment_features_5min.parquet` for model training.

### 4. Build Date-Aware 2020 Baseline Dataset (Milestone 4)
```bash
python "Progress/4_Complete Dataset Preparation/build_2020_complete_dataset.py"
```
Extracts all 2020 operational days across core BRT lines, generating `2020_complete_segment_features.parquet` (15.15M samples, 97.9 MB).

### 5. Compile Master Single Parquet Dataset (All Years & Lines)
```bash
python "Code/03_Complete_Compiled_Curitibia Bus Data.py"
```
Compiles raw Curitiba data across all years (2017–2026) and lines into a single, unified Parquet file (`curitiba_complete_features.parquet`) with all 38 engineered features, streaming directly via `pyarrow.parquet.ParquetWriter` for flat memory usage.

### 6. Train & Evaluate Baseline Models (Milestone 5)
```bash
jupyter lab "Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb"
```
Runs the leak-free, chronological evaluation of 9 baseline models (Random Forest, Histogram GBDT, Historical Averages, ANN, Ridge, and State-Space filter) and outputs the benchmark leaderboard and diagnostic curves.

---

## Datasets

1. **Curitiba BRT (Brazil) — Main Transit Corpus:**
   * **Raw Partitions:** ~5.1 GB (3,830 Parquet files across 2017–2026) organized by `bus_itineraries/`, `bus_tracking/`, and `bus_lines/` in `Datasets/CuritibaResearch_Bus-linear-interpolation/`.
   * **2020 Baseline Dataset (Milestone 4):**
     * File: `Datasets/Processed/2020_Baseline/2020_complete_segment_features.parquet` (15,154,816 rows, ~97.9 MB).
     * Script: [`Progress/4_Complete Dataset Preparation/build_2020_complete_dataset.py`](Progress/4_Complete%20Dataset%20Preparation/build_2020_complete_dataset.py)
   * **Master Compiled Single Parquet Dataset (Complete Corpus):**
     * File: `Datasets/Processed/Complete_Curitiba_Compiled/curitiba_complete_features.parquet`
     * Preview: `Datasets/Processed/Complete_Curitiba_Compiled/curitiba_complete_features_sample.csv` (1,000 rows)
     * Script: [`Code/03_Complete_Compiled_Curitibia Bus Data.py`](Code/03_Complete_Compiled_Curitibia%20Bus%20Data.py)
     * Contains all **38 engineered features** combining dwell times (M1), segment speeds & congestion (M2), vehicle trips (M3), and date-aware transit metadata (M4) with zero artificial line or year filters.
   * **Quick Loading in Python:**
     ```python
     import pandas as pd
     # Load master compiled dataset
     df = pd.read_parquet("Datasets/Processed/Complete_Curitiba_Compiled/curitiba_complete_features.parquet")
     print(f"Loaded {len(df):,} records with {df.shape[1]} features.")
     ```

2. **Delhi Bus Transit Data (India):**
   * Generalization testing corpus for Delhi DIMTS/DTC transit operations.
   * Ingestion script: [`Code/02_Raw_Dataset – Delhi Bus Data_RealTime.py`](Code/02_Raw_Dataset%20%E2%80%93%20Delhi%20Bus%20Data_RealTime.py).
   * Live streaming collection is automated in a dedicated repository using GitHub Actions and cron jobs: [Delhi-Bus-Data-Automation](https://github.com/vishall211/Delhi-Bus-Data-Automation).
