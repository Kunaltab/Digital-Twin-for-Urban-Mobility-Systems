# Milestone 5: Bus Travel Time Prediction — ML Models vs. Non-ML Baselines

## 📌 What is This Milestone About?

In this milestone, we predict **how many seconds a bus will take to reach the next stop**.

### ⚠️ What is a Model and What is NOT?
We clearly separate our experiments into two distinct groups:
1. **Non-ML Reference Baselines (NOT Models):** Simple rules, guesses, or spreadsheet-style lookups (like calculating the past average). There is no machine learning here. They act as reference benchmarks to answer: *"Is machine learning even better than a simple past average?"*
2. **Trained Machine Learning Models (The 5 Real Models):** Algorithms that learn patterns from training data (Linear Regression, Kalman Filter, Random Forest, Gradient Boosting, and Neural Network).

---

## 📂 Files in this Folder

| File | What It Does |
| :--- | :--- |
| **[`05_Baseline_Travel_Time_Models.ipynb`](05_Baseline_Travel_Time_Models.ipynb)** | **The Complete Interactive Notebook:** Pre-executed notebook containing clean code, markdown explanations, and 3 diagnostic charts. |
| **`results/metrics_comparison.csv`** | Official numbers table showing which methods are ML models vs non-ML baselines. |
| **`results/baseline_model_diagnostics.png`** | 3 visual plots showing ML models in green vs Non-ML baselines in blue. |

---

## 🏆 Final Scoreboard: 5 Real Models vs. 4 Non-ML Baselines

All approaches were evaluated on the **exact same unseen future trips** (held-out chronological test set):

| Rank | Is It an ML Model? | Method Name | Average Error (MAE) ↓ | How Accurate? ($R^2$) ↑ | Beats Past Average? |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 🥇 **1** | 🤖 **Trained ML Model** | **Random Forest (Decision Trees)** | **22.8 seconds** | **73.1%** ($0.7309$) | **✅ YES (+27.4% better)** |
| 🥈 **2** | 🤖 **Trained ML Model** | **Gradient Boosting (GBDT)** | **26.2 seconds** | **67.6%** ($0.6760$) | **✅ YES (+16.6% better)** |
| 🥉 **3** | 📊 **Reference Baseline (Non-ML)** | **Bus Stop Historical Average** | **31.4 seconds** | **66.6%** ($0.6659$) | **— (The Benchmark)** |
| **4** | 📊 **Reference Baseline (Non-ML)** | **Bus Stop + Time of Day Average** | **31.4 seconds** | **66.6%** ($0.6659$) | **—** |
| **5** | 🤖 **Trained ML Model** | **Neural Network (ANN)** | **37.9 seconds** | **48.4%** ($0.4837$) | **❌ NO (worse than past avg)** |
| **6** | 🤖 **Trained ML Model** | **Kalman Filter Speed Tracker** | **39.1 seconds** | **24.6%** ($0.2456$) | **❌ NO (worse than past avg)** |
| **7** | 📊 **Reference Baseline (Non-ML)** | **Distance ÷ Speed Formula** | **40.1 seconds** | **15.4%** ($0.1537$) | **—** |
| **8** | 🤖 **Trained ML Model** | **Linear Regression** | **49.2 seconds** | **29.2%** ($0.2921$) | **❌ NO (worse than past avg)** |
| **9** | 📊 **Reference Baseline (Non-ML)** | **Overall Median Guess** | **51.6 seconds** | **0.0%** ($-0.1469$) | **— (Basic Guess)** |

---

## 🔬 Key Takeaways (In Plain English)

1. **Only 2 Machine Learning Models Actually Beat Past History:**
   * **Random Forest (Winner):** Off by only **22.8 seconds** (beats past stop average by **+27.4%**).
   * **Gradient Boosting (Runner-Up):** Off by **26.2 seconds** (beats past stop average by **+16.6%** and trains in **under 0.5s**).
2. **Simple Models (Linear Regression, Kalman Filter, Simple ANN) Performed WORSE than the Past Average:**
   * Bus travel time is full of non-linear traffic delays and stop passenger boarding.
   * Simple linear and shallow neural models failed to beat the simple past stop average ($31.4\text{s}$).
3. **Evening Rush Hour Bottleneck (5:00 PM – 7:30 PM):**
   * Even Random Forest has higher errors during the evening rush hour because of unexpected traffic jams and queue spillovers along the corridor.
   * This provides the motivation for **Milestone 6: Deep Sequence / Transformer Models** (Nishant & Priya) to model corridor-wide traffic propagation!

---

## 🚀 How to Run the Notebook

```bash
# Open the notebook in VS Code or JupyterLab
jupyter lab "Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb"
```
Click **"Run All"** — it executes in ~8 seconds.
