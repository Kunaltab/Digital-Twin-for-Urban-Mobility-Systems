# 📁 `1_Dwell Time MWE & Prototype – 01 Oct 2026/` — Milestone 1: Dwell Time MWE & Prototype

> [!NOTE]
> ### 🧭 Historical Context & Origin (Why This Milestone Exists)
> * **Created On:** 28 September – 01 October 2026
> * **Why It Was Created:** In the **28 Sep 2026 meeting**, the mentor asked the team to *"Build a minimum working example by next week's meeting to prove feasibility."* 
> * **What It Accomplished:** In the **01 Oct 2026 meeting**, Vishal presented this deliverable to demonstrate:
>   1. We **can** extract stop dwell times from low-frequency Curitiba GPS pings using a 30m platform boundary.
>   2. Adding dwell times dropped arrival prediction error from **29.5s to 25.2s (+14.4% more accurate)**.
> * **Role in Project:** This milestone serves as the **standalone, verified benchmark/prototype** of the project.

---

## 🗂️ What is Inside This Folder?

| File | Purpose | How to Use |
| :--- | :--- | :--- |
| **[`simple_mwe.py`](simple_mwe.py)** | **Self-contained Python MWE:** Loads Line 021 route, filters Bus MB300 GPS pings, optimizes dwell time, and compares arrival predictions. | Run with: `.venv/bin/python3 Current/simple_mwe.py` (takes ~1 sec) |
| **[`prototype.html`](prototype.html)** | **Interactive Visual Prototype:** An animated dashboard showing the bus traveling between stops, pausing for dwell time, and displaying live charts. | Double-click or open directly in any web browser. |
| **[`FLOWCHART.md`](FLOWCHART.md)** | **4-Step Architecture Flowchart:** Plain-English visual diagram explaining data matching, dwell extraction, and ETA prediction. | View in VS Code or GitHub Markdown preview. |
| **[`data/`](data/)** | **Sample Parquet Files:** Curitiba Line 021 itinerary & tracking slices so the MWE runs instantly without loading the full 5.1 GB dataset. | Used automatically by `simple_mwe.py`. |

---

## 📌 Detailed Summary of the 3 Key Tasks Addressed Here

### Task 1: The Interactive Visual Prototype
* **Flowchart:** Open [`FLOWCHART.md`](FLOWCHART.md) for the 4-step diagram.
* **Interactive Prototype:** Open [`prototype.html`](prototype.html) in your browser.
  * Shows the animated bus driving along the route.
  * Shows the bus dwelling at stations for passenger boarding.
  * Displays the real results from Curitiba Line 021.

---

### Task 2: The Executable Minimum Working Example (MWE)
[`simple_mwe.py`](simple_mwe.py) is a standalone, dependency-light script.

To execute:
```bash
.venv/bin/python3 Current/simple_mwe.py
```

---

### Task 3: Can We Calculate Dwell Time?
**YES! Absolutely.**

#### 1. What is Dwell Time?
The time (in seconds) that a bus stays stopped at a station for passengers to board or alight.

#### 2. How Do We Calculate It?
1. We define a **30-meter stop zone** ($15\text{m}$ before and $15\text{m}$ after each bus stop).
2. Inside the 30-meter zone, the bus is **dwelling** at the station.
3. Between stations, the bus is **moving** on the road.
4. Using constrained optimization, we split total trip time into:
   * **Moving Time ($TT$):** Time driving between stops.
   * **Dwell Time ($ST$):** Time stopped at each stop.

#### 3. Verified Benchmark Results (Curitiba Line 021 - Anti-Horario):
* **Average Dwell Time:** **11.9 seconds** per stop.
* **Trip Time Breakdown:**
  * **81.0%** driving on roads.
  * **19.0%** stopped at stations.
* **Impact on ETA Accuracy:**
  * Arrival error without dwell time: **29.5 seconds**.
  * Arrival error WITH dwell time: **25.2 seconds**.
  * Result: **+14.4% more accurate arrival predictions!**
