# 📈 Project Milestones & Progress Tracking

This directory tracks the chronological progress of the **Digital Twin for Urban Mobility Systems (DTUMOS)** project sprint-by-sprint. Each subfolder represents a completed or active milestone deliverable corresponding to our team discussions and Minutes of Meeting (MOM).

---

## 🗺️ Progress Roadmap

```
Progress/
├── README.md                                          ← (You are here) Master index of all milestones
│
├── 1_Dwell Time MWE & Prototype – 01 Oct 2026/        ← [Completed] Oct 1 Milestone: Dwell time MWE & prototype
│   ├── README.md                                      ← Detailed explanation of Milestone 1
│   ├── simple_mwe.py                                  ← Executable Python script (Line 021 dwell time extraction)
│   ├── prototype.html                                 ← Interactive browser simulation / UI
│   ├── FLOWCHART.md                                   ← 4-step architecture diagram
│   └── data/                                          ← Sample parquet data (runs instantly)
│
├── 2_Segment Travel Times & Features – Oct 2026/      ← [Completed] Oct 7 Milestone: 5-minute interval road features
│   ├── README.md                                      ← Feature schema, data dictionary & usage guide
│   ├── extract_segment_features.py                    ← Python feature extraction engine
│   ├── segment_features_5min.parquet                  ← Complete 5-min feature training dataset (46 KB)
│   └── segment_features_sample.csv                    ← 100-row preview table
│
└── 3_Baseline Travel Time Models – Oct 2026/          ← [Next] Planned: ANN, Kalman Filter & Historical Baselines
```

---

## 📌 Milestones Detail

### [1. Dwell Time MWE & Prototype – 01 Oct 2026](1_Dwell%20Time%20MWE%20%26%20Prototype%20%E2%80%93%2001%20Oct%202026/)
* **Date Completed:** 01 October 2026
* **Meeting Reference:** [Minutes of Meeting — 01 Oct 2026](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Minutes%20of%20Meeting/01%20Oct%202026.md)
* **Objective:** Prove feasibility of extracting stop dwell times from low-frequency AVL GPS data using a 30-meter stop zone ($X(s) \pm 15\text{m}$) and constrained optimization.
* **Key Finding:** Including dwell time reduced arrival prediction error from **29.5s to 25.2s (+14.4% accuracy improvement)**.
* **Deliverables:**
  * [`simple_mwe.py`](1_Dwell%20Time%20MWE%20%26%20Prototype%20%E2%80%93%2001%20Oct%202026/simple_mwe.py) — 1-second standalone Python script.
  * [`prototype.html`](1_Dwell%20Time%20MWE%20%26%20Prototype%20%E2%80%93%2001%20Oct%202026/prototype.html) — Animated visual dashboard.
  * [`FLOWCHART.md`](1_Dwell%20Time%20MWE%20%26%20Prototype%20%E2%80%93%2001%20Oct%202026/FLOWCHART.md) — Methodology flowchart.

---

### [2. Segment Travel Times & Features – Oct 2026](2_Segment%20Travel%20Times%20%26%20Features%20%E2%80%93%20Oct%202026/)
* **Date Completed:** 07 October 2026
* **Meeting Reference:** [MOM — 01 Oct 2026 (Section 3: Road Segments)](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Minutes%20of%20Meeting/01%20Oct%202026.md#L31-L36) & [MOM — 05 Oct 2026 (Feature Roadmap)](file:///Users/vishalsingh/Desktop/Projects%202026/Digital%20Twin%20for%20Urban%20Mobility%20Systems/Minutes%20of%20Meeting/05%20October%202026.md#L14-L18).
* **Objective:** Divide routes into consecutive stop-to-stop links and bin travel metrics into 5-minute time intervals across 24 hours.
* **Deliverables:**
  * [`extract_segment_features.py`](2_Segment%20Travel%20Times%20%26%20Features%20%E2%80%93%20Oct%202026/extract_segment_features.py) — Feature extraction pipeline.
  * [`segment_features_5min.parquet`](2_Segment%20Travel%20Times%20%26%20Features%20%E2%80%93%20Oct%202026/segment_features_5min.parquet) — 549 segment traversals across 112 segments and 138 5-min intervals.
  * [`segment_features_sample.csv`](2_Segment%20Travel%20Times%20%26%20Features%20%E2%80%93%20Oct%202026/segment_features_sample.csv) — Visual inspection preview.
  * [`README.md`](2_Segment%20Travel%20Times%20%26%20Features%20%E2%80%93%20Oct%202026/README.md) — Complete data dictionary & ML loading guide.

---

### 3. Baseline Travel Time Models – Oct 2026 *(Upcoming)*
* **Objective:** Implement and compare 3 baseline models (Historical Average, Kalman Filter, ANN Predictor) on segment travel times.
