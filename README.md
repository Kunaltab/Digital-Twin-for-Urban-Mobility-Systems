# 🚌 Digital Twin for Urban Mobility Systems (DTUMOS)

> Real-Time Transit Trajectory Estimation, Stop Dwell Time Extraction, and Bus Arrival Prediction.

---

## 🗺️ Project Directory Map (Why Folders Exist)

| Directory / File | Description & Origin |
| :--- | :--- |
| **[`Progress/`](Progress/)** | **Project Milestones & Deliverables:**<br/>Chronological record of completed and active sprints.<br/>• [`1_Dwell Time MWE & Prototype – 01 Oct 2026/`](Progress/1_Dwell%20Time%20MWE%20%26%20Prototype%20%E2%80%93%2001%20Oct%202026/) (Dwell time extraction & +14.4% ETA improvement benchmark)<br/>• [`2_Segment Travel Times & Features – Oct 2026/`](Progress/2_Segment%20Travel%20Times%20%26%20Features%20%E2%80%93%20Oct%202026/) (5-minute road link feature engineering dataset) |
| **[`Code/`](Code/)** | **Pipeline & Core Architecture:**<br/>Scripts for data processing, dwell extraction classes, and model orchestrators. |
| **[`Datasets/`](Datasets/)** | **Large Data Store (Git-Ignored):**<br/>Local storage for the primary Curitiba BRT dataset (~5.1 GB). Raw data is excluded from version control. |
| **[`Minutes of Meeting/`](Minutes%20of%20Meeting/)** | **Meeting Records:**<br/>Official team logs from each weekly meeting detailing agreed tasks, decisions, and milestones. |
| **[`Presentations/`](Presentations/)** | Slide decks used in mentor reviews. |
| **[`Resources/`](Resources/)** | Notion research exports and preliminary literature review reports. |
| **[`credentials_template.py`](credentials_template.py)** | Template for API keys. Copy to `credentials.py` (which is git-ignored) for local use. |
| **[`requirements.txt`](requirements.txt)** | Python package dependencies. |

---

## 🌐 Dataset Strategy & External Automation

1. **Primary Dataset (Current Modeling):**
   * **Curitiba BRT Dataset (Brazil):** Used for developing and validating our core models (trajectory resampling, dwell time extraction, and 5-minute segment travel time prediction).
2. **Delhi Bus Transit Data (Future Generalization):**
   * As discussed in the meetings, Indian city data (Delhi) is planned for testing model transferability in later phases.
   * **Automated Data Collection:** Rather than storing large streaming datasets here, Delhi real-time data collection and compilation is fully decoupled into a dedicated automated repository:
     👉 **[Delhi-Bus-Data-Automation (GitHub)](https://github.com/vishall211/Delhi-Bus-Data-Automation)**
     *(Uses GitHub Actions & Cron jobs to automatically ingest and compile live Delhi transit feeds).*

---

## ⚡ Quick Start

### 1. Environment Setup
```bash
# Activate existing virtual environment
source .venv/bin/activate

# Or install dependencies
pip install -r requirements.txt
```

### 2. Run Milestone 1: Dwell Time MWE Benchmark
```bash
python "Progress/1_Dwell Time MWE & Prototype – 01 Oct 2026/simple_mwe.py"
```
Or open [`Progress/1_Dwell Time MWE & Prototype – 01 Oct 2026/prototype.html`](Progress/1_Dwell%20Time%20MWE%20%26%20Prototype%20%E2%80%93%2001%20Oct%202026/prototype.html) directly in any web browser to view the interactive simulation.

### 3. Run Milestone 2: 5-Minute Segment Feature Extractor
```bash
python "Progress/2_Segment Travel Times & Features – Oct 2026/extract_segment_features.py"
```
Generates [`segment_features_5min.parquet`](Progress/2_Segment%20Travel%20Times%20%26%20Features%20%E2%80%93%20Oct%202026/segment_features_5min.parquet) ready for model training.
