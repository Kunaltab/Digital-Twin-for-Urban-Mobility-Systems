# Milestone 5: Bus Travel Time Baseline Models

## 📌 What is This Milestone About?

In this milestone, we want to answer a simple question:  
**"How accurately can we predict how many seconds a bus will take to reach the next stop?"**

To find the best method, we tested **9 different models**, starting from simple rules up to smart machine learning models.

---

## 📂 Files in this Folder

| File | What It Does |
| :--- | :--- |
| **[`05_Baseline_Travel_Time_Models.ipynb`](05_Baseline_Travel_Time_Models.ipynb)** | **The Complete Interactive Notebook:** Contains all code, simple explanations, charts, and results in one place. |
| **`results/metrics_comparison.csv`** | Clean table of numbers showing how each model performed. |
| **`results/baseline_model_diagnostics.png`** | 3 visual charts showing the winner, the error spread, and rush-hour performance. |

---

## 🏆 Final Scoreboard: Who Won?

All 9 models were tested on the **exact same unseen future trips** (held-out test set):

| Rank | Category | Model Name | Average Error (MAE) ↓ | How Accurate? ($R^2$) ↑ | Gain vs Simple Guess |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 🥇 **1** | **Advanced Machine Learning** | **Random Forest (Decision Trees)** | **22.8 seconds** | **73.1%** ($0.7309$) | **+55.8% better** |
| 🥈 **2** | **Advanced Machine Learning** | **Gradient Boosting (GBDT)** | **26.2 seconds** | **67.6%** ($0.6760$) | **+49.1% better** |
| 🥉 **3** | **Past History** | **Bus Stop Historical Average** | **31.4 seconds** | **66.6%** ($0.6659$) | **+39.2% better** |
| **4** | **Past History** | **Bus Stop + Time of Day Average** | **31.4 seconds** | **66.6%** ($0.6659$) | **+39.2% better** |
| **5** | **Advanced Machine Learning** | **Neural Network (ANN)** | **37.9 seconds** | **48.4%** ($0.4837$) | **+26.6% better** |
| **6** | **Basic Machine Learning** | **Moving Speed Tracker (Kalman)** | **39.1 seconds** | **24.6%** ($0.2456$) | **+24.1% better** |
| **7** | **Basic Guesses** | **Distance ÷ Speed Formula** | **40.1 seconds** | **15.4%** ($0.1537$) | **+22.3% better** |
| **8** | **Basic Machine Learning** | **Linear Regression** | **49.2 seconds** | **29.2%** ($0.2921$) | **+4.6% better** |
| **9** | **Basic Guesses** | **Simple Median Guess** | **51.6 seconds** | **0.0%** ($-0.1469$) | **Baseline Guess** |

---

## 🔬 What Did We Learn? (In Simple Words)

1. **The Winner is Random Forest:**
   * It is off by only **22.8 seconds on average** (more than **55% better** than a basic guess).
   * It successfully combines road distance, stop passenger waiting times, and the hour of the day.

2. **Gradient Boosting is the Fastest Smart Model:**
   * It takes 2nd place (**26.2 seconds error**), but it trains in **less than half a second**! This makes it ideal for a real-time live transit app.

3. **Past Bus Stop History is Very Helpful:**
   * Just looking up how long buses took on that specific road in the past cuts the error from **51.6 seconds down to 31.4 seconds** without needing complex algorithms.

4. **Evening Rush Hour is the Hardest (5:00 PM – 7:30 PM):**
   * During evening rush hour, traffic jams and crowded stations make bus travel times fluctuate wildly.
   * Simple models struggle here because they cannot see traffic jams further down the road.
   * **Next Step:** This sets the stage for our next milestone: **Deep Sequence / Transformer models** (Nishant & Priya) to look ahead at network-wide traffic jams!

---

## 🚀 How to Run the Notebook

1. Open VS Code or Jupyter.
2. Open [`05_Baseline_Travel_Time_Models.ipynb`](05_Baseline_Travel_Time_Models.ipynb).
3. Click **"Run All"** — it executes in ~8 seconds and shows all charts and tables.
