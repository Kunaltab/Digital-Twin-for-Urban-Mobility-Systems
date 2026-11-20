# Digital Twin for Urban Mobility Systems (DTUMOS)

**Author:** Vishal Singh  
**Research Focus:** Predicting bus arrival times and stop dwell times using GPS tracking and road network digital twins.  
**Key Transit System:** Curitiba, Brazil (World-renowned Bus Rapid Transit network).

---

## What this project is about

Most public transit apps (like Google Maps or local transit apps) predict bus arrival times using a simple formula: distance divided by speed. But in the real world, buses don't just drive; they spend a huge portion of their trip stopped at bus stops for passengers to get on and off. 

In this project, I built a Digital Twin framework that models both:
1. **Dwell Time:** The actual time a bus stays stopped at a station.
2. **Moving Time:** The time a bus spends traveling between consecutive stops, split into 5-minute time-of-day slots.

By combining calibrated dwell physics with road traffic features, our models predict bus arrival times with significantly higher accuracy than standard static baselines.

---

## Project Structure

Here is how the repository is organized:

```
.
├── Progress/                           # Sprint milestones and deliverables
│   ├── 1_Dwell Time MWE & Prototype/   # Milestone 1: Proved dwell time extraction (+14.4% accuracy boost)
│   ├── 2_Segment Travel Times/         # Milestone 2: 5-minute road segment feature pipeline
│   ├── 3_Full Scale Features/          # Milestone 3: Scaled extraction across 88 vehicles (118k samples)
│   ├── 4_Complete Dataset Prep/        # Milestone 4: Date-aware pipeline and master dataset compiler
│   ├── 5_Baseline Travel Time Models/  # Milestone 5: Sequence-aware benchmark suite (10 models)
│   └── README.md                       # Overview of all milestone deliverables
│
├── Code/                               # Core pipeline scripts and exploratory notebooks
│   ├── 01_Raw_Dataset_Reorganize.py    # Organizes raw Hugging Face data by date
│   ├── 02_Raw_Dataset_Delhi_RealTime.py# GTFS-RT ingestion client for Delhi bus data
│   ├── 03_Complete_Compiled_Curitiba.py# Master compiler: builds the 38-feature master Parquet
│   ├── 04_Digital_Twin_Concise_EDA.ipynb# Exploratory Data Analysis notebook
│   └── README.md                       # Documentation for code and scripts
│
├── COMPLETE_DATASET_ANALYSIS.md        # Full guide explaining all 38 features (raw vs engineered)
├── Curitiba_Dataset_Change_Log.md      # Data reorganization log and version history
└── requirements.txt                    # Python dependencies
```

---

## The Datasets

We work primarily with the Curitiba transit network, with supplementary data from Delhi for cross-city transfer testing:

### 1. Curitiba Bus Rapid Transit (Main Corpus)
* **Raw Hugging Face Data:** Stored in `Datasets/CuritibaResearch_Bus-linear-interpolation/` (~4.97 GB, 3,830 Parquet files across 1,224 operational days). Split into 3 subfolders: `bus_tracking`, `bus_lines`, and `bus_itineraries`.
* **Master Compiled Parquet File:** Stored in `Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet` (**14.68 GB**, **525,599,854 rows**).
* **Detailed Feature Breakdown:** See [`COMPLETE_DATASET_ANALYSIS.md`](COMPLETE_DATASET_ANALYSIS.md) for the complete guide explaining all 38 columns (18 raw inherited columns vs 20 engineered columns).

### 2. Delhi Bus Transit Data (India)
* Used for testing whether our models transfer cleanly to another transit network.
* Uses real-time GTFS-RT protocol buffers from Delhi DIMTS/DTC.
* Automated collection is running separately via GitHub Actions: [Delhi-Bus-Data-Automation](https://github.com/vishall211/Delhi-Bus-Data-Automation).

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
Because the master compiled file is 14.68 GB, loading the whole file at once with `pandas.read_parquet()` will consume ~50 GB of RAM and crash your laptop. 

Always stream it one day at a time using `pyarrow.parquet.ParquetFile`:

```python
import pyarrow.parquet as pq

# Open the file handle
file_path = "Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet"
pf = pq.ParquetFile(file_path)

# Load 1 full day of operations into memory in ~0.5s (~120 MB RAM):
cols = ['departure_time', 'vehicle', 'line_code', 'distance_m', 'dwell_time_sec', 'travel_time_sec']
df_day = pf.read_row_group(0, columns=cols).to_pandas()

print(f"Loaded {len(df_day):,} records!")
print(df_day.head())
```

### 3. Run the Milestone 5 Baseline Models
To see the official benchmark comparison (where GBDT achieved a 21.13s MAE, beating historical averages by +38.6%):
```bash
jupyter lab "Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb"
```
Click **"Run All"** — it executes through all 10 models (baselines, tree models, and a PyTorch Trip LSTM) in under 15 seconds.
