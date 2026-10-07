# 🚌 Digital Twin for Urban Mobility Systems (DTUMOS)

> Real-Time Transit Trajectory Estimation, Stop Dwell Time Extraction, and Bus Arrival Prediction.

---

## 🗺️ Project Directory Map (Why Folders Exist)

| Directory / File | Description & Origin |
| :--- | :--- |
| **[`Current/`](Current/)** | **Milestone 1 Prototype & MWE (Created 28 Sep – 01 Oct 2026):**<br/>The working benchmark created for the Oct 1 team presentation. Contains the single-file executable [`simple_mwe.py`](Current/simple_mwe.py), visual animated UI [`prototype.html`](Current/prototype.html), and sample data demonstrating **+14.4% ETA accuracy** via stop dwell time extraction. |
| **[`Code/`](Code/)** | **Pipeline & Automation Code:**<br/>Scripts for data ingestion, GTFS-RT APIs (Delhi bus data), and full-scale data pipelines. |
| **[`Datasets/`](Datasets/)** | **Large Data Store (Git-Ignored):**<br/>Local storage for the Curitiba BRT dataset (~5.1 GB) and downloaded Delhi transit feeds. Raw data is excluded from version control. |
| **[`Minutes of Meeting/`](Minutes%20of%20Meeting/)** | **Meeting Records:**<br/>Official team logs from each weekly meeting detailing agreed tasks, decisions, and milestones. |
| **[`Presentations/`](Presentations/)** | Slide decks used in mentor reviews. |
| **[`Resources/`](Resources/)** | Notion research exports and preliminary literature review reports. |
| **[`credentials_template.py`](credentials_template.py)** | Template for API keys. Copy to `credentials.py` (which is git-ignored) for local use. |
| **[`requirements.txt`](requirements.txt)** | Python package dependencies. |

---

## ⚡ Quick Start

### 1. Environment Setup
```bash
# Activate existing virtual environment
source .venv/bin/activate

# Or install dependencies
pip install -r requirements.txt
```

### 2. Configure API Credentials (for Delhi Data)
```bash
# Copy the template to credentials.py
cp credentials_template.py credentials.py

# Open credentials.py and paste your Delhi OTD API key
# (credentials.py is in .gitignore and will never be committed)
```

### 3. Run the Verified Dwell-Time Benchmark
To run the Curitiba Line 021 Minimum Working Example:
```bash
python Current/simple_mwe.py
```
Or open [`Current/prototype.html`](Current/prototype.html) directly in any web browser to see the interactive animated simulation.

### 4. Fetch Live Delhi Transit Data
```bash
python "Code/Dataset – Delhi Bus Data_RealTime.py"
```

