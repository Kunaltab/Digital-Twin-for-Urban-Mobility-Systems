# Code Directory: Pipelines & Notebooks

**Author:** Vishal Singh  
**Project:** Digital Twin for Urban Mobility Systems  

This folder contains the core data engineering scripts, compilation pipelines, and exploratory data analysis notebooks that power our project.

---

## What is in this folder?

Here is a quick overview of each script and what it is responsible for:

| File | Type | What It Does | Key Outputs |
| :--- | :--- | :--- | :--- |
| **`01_Raw_Dataset – Curitiba Bus Linear Interpolation.py`** | Python Script | Reorganizes raw Hugging Face Parquet snapshots into clean, human-readable date partitions (`YYYY/Mon/DD-Mon-YYYY`). | 3,830 partitioned Parquet files (~4.97 GB) in `Datasets/CuritibaResearch_Bus-linear-interpolation/` |
| **`02_Raw_Dataset – Delhi Bus Data_RealTime.py`** | Python Script | Real-time GTFS-RT protocol buffer ingestion client for Delhi bus transit (DIMTS/DTC), used for cross-city transferability tests. | Live vehicle position snapshots |
| **`03_Complete_Compiled_Curitibia Bus Data.py`** | Python Script | **Master Compilation Pipeline:** Merges all 3 raw tables across all available dates (2017–2026) into a single 38-feature master Parquet file. | `Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet` (14.68 GB, 525.6M rows) |
| **`03_EDA on Sample Data.ipynb`** | Jupyter Notebook | Preliminary exploratory data analysis and data-quality checks on sample segment data. | Summary tables and distribution plots |
| **`04_Digital_Twin_Concise_EDA.ipynb`** | Jupyter Notebook | Focused Exploratory Data Analysis covering travel-time distributions, correlations, hourly/daily patterns, and target leakage checks. | Summary CSVs and diagnostic plots |

---

## Deep Dive: The Master Compiler (`03_Complete_Compiled_Curitibia Bus Data.py`)

I wrote this script to solve a major headache: working with thousands of small raw Parquet files scattered across different dates was slow and error-prone. 

This master script takes the raw GPS tracking, route geometries, and line metadata, and compiles them into a single, clean, model-ready Parquet dataset.

### Key Engineering Choices I Made:
1. **Flat RAM Streaming with PyArrow:** Instead of loading gigabytes of data into RAM, the script processes one date at a time and streams the results directly to disk using `pyarrow.parquet.ParquetWriter(..., compression="snappy")`. Memory usage stays flat around ~200–400 MB.
2. **Fast Vectorized Segment Traversal:** Rather than using slow `for` loops across rows, I used Pandas vectorized `.shift(-1)` operations to pair departure and arrival timestamps. This processes ~800,000 stop transitions per second (~1.2s per operational day).
3. **Date-Aware Joining:** For every operational day, the script matches tracking pings with the exact route layout from that specific day. This prevents "route drift" where bus stops were moved or renamed over the years.
4. **Canonical 38-Feature Schema:** Unites dwell times, physical road distances, 5-minute time slots, rush-hour flags, and historical traffic baselines into one consistent table.

### Command-Line Usage:
```bash
# Run default full compilation (all available years and all lines)
python "Code/03_Complete_Compiled_Curitibia Bus Data.py"

# Compile specific years only (e.g. 2019 and 2020)
python "Code/03_Complete_Compiled_Curitibia Bus Data.py" --years 2019,2020

# Compile specific lines only (e.g. lines 020 and 021)
python "Code/03_Complete_Compiled_Curitibia Bus Data.py" --lines 020,021
```

*Note: 2021 was not included in the Hugging Face dataset release. If you specify `--years 2021`, the script will notify you that no matching dates were found.*

---

## Relationship Between `Code/` and `Progress/`

* **`Progress/`** contains sprint deliverables and working prototypes (e.g. Milestone 1 dwell time prototype, Milestone 2 link feature extraction, and Milestone 5 baseline models).
* **`Code/`** houses repository-wide production pipelines, dataset compilers, and shared exploratory analysis notebooks.
