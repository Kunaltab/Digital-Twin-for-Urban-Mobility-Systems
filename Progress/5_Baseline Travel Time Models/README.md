# Milestone 5: Baseline Travel Time Models & Benchmark Leaderboard

## 📌 Overview

This milestone establishes the foundational baseline models for bus arrival time prediction across stop-to-stop road links in Curitiba.

Following our team meetings and mentor directives:
1. **Strict Anti-Leakage Protocol:** Excluded target-derived features (`net_moving_sec`, `speed_kmh`, `congestion_index`, and `arrival_time`).
2. **Chronological Train/Validation/Test Split:** Standard random splitting introduces catastrophic temporal leakage in transit time-series. We partitioned data chronologically into **70% Training**, **15% Validation**, and **15% Held-Out Test**.
3. **Single Self-Contained Notebook:** All data loading, feature engineering, model training, metric evaluations, and diagnostic visualizations are consolidated into one executable notebook: [`05_Baseline_Travel_Time_Models.ipynb`](05_Baseline_Travel_Time_Models.ipynb).

---

## 📂 Files in this Milestone

| File | Type | Description |
| :--- | :--- | :--- |
| **[`05_Baseline_Travel_Time_Models.ipynb`](05_Baseline_Travel_Time_Models.ipynb)** | Jupyter Notebook (24 cells) | **The Master Baseline Modeling Notebook.** Self-contained, fully executed with embedded diagnostic figures and benchmark metrics across 9 models. |
| **`results/metrics_comparison.csv`** | CSV Dataset | Exported benchmark table containing MAE, RMSE, MAPE, $R^2$, and training times for all models. |
| **`results/baseline_model_diagnostics.png`** | PNG Visualization | High-resolution figure containing: (1) Model MAE comparison, (2) Residual error density, and (3) Diurnal 24-hour error profile across rush hours. |

---

## 🏆 Official Benchmark Leaderboard (Held-Out Test Set)

All models were evaluated on the exact same unseen, chronologically held-out test partition:

| Rank | Tier | Model | MAE (sec) ↓ | RMSE (sec) ↓ | MAPE (%) ↓ | $R^2$ Score ↑ | Accuracy Gain vs Naive |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 🥇 **1** | **Level 3: Ensembles** | **Random Forest Regressor** | **22.80s** | **48.92s** | **31.62%** | **0.7309** | **+55.8%** |
| 🥈 **2** | **Level 3: Ensembles** | **Hist Gradient Boosting (GBDT)** | **26.24s** | **53.68s** | **39.54%** | **0.6760** | **+49.1%** |
| 🥉 **3** | **Level 1: Historical** | **Segment Historical Mean** | **31.36s** | **54.50s** | **42.48%** | **0.6659** | **+39.2%** |
| **4** | **Level 1: Historical** | **Time & Weekend-Stratified Mean** | **31.36s** | **54.50s** | **42.48%** | **0.6659** | **+39.2%** |
| **5** | **Level 4: Neural** | **Multi-Layer Perceptron (ANN)** | **35.18s** | **74.38s** | **43.95%** | **0.3779** | **+31.8%** |
| **6** | **Level 2: Linear** | **1D Velocity State-Space Filter** | **39.14s** | **81.90s** | **67.06%** | **0.2456** | **+24.1%** |
| **7** | **Level 0: Naive** | **Kinematic Physics Model** | **40.07s** | **86.75s** | **68.22%** | **0.1537** | **+22.3%** |
| **8** | **Level 2: Linear** | **Ridge Regression ($L_2$)** | **49.24s** | **79.34s** | **57.75%** | **0.2921** | **+4.6%** |
| **9** | **Level 0: Naive** | **Global Training Median** | **51.60s** | **100.99s** | **55.21%** | **-0.1469** | **+0.0%** (Baseline) |

---

## 🔬 Key Scientific & Engineering Insights

### 1. The Value of Domain-Specific Stop Aggregations
* Using a naive global median results in an unacceptable MAE of **51.6 seconds** ($R^2 < 0$).
* Moving to a **Segment Historical Mean** immediately reduces prediction error to **31.36 seconds** (a **+39.2% error reduction**), demonstrating that individual road segment characteristics (length, intersection frequency, dedicated lanes) dictate the baseline transit dynamics.

### 2. Superiority of Non-Linear Ensembles
* The **Random Forest Regressor** (proposed by Priya in our Oct 12 meeting) achieved the top overall score:
  * **MAE: 22.80s**
  * **$R^2: 0.7309$** (explaining over 73% of arrival variance)
  * Represents a **+55.8% accuracy boost** over naive predictions.
* **Histogram-Based Gradient Boosting (GBDT)** closely followed with **26.24s MAE** while executing training in under **0.5 seconds**, making it the best candidate for live edge deployment in transit digital twins.

### 3. Diurnal Peak-Hour Sensitivity
* Diagnostic plots in Section 9 reveal that prediction errors spike predictably during the **Evening Rush Hour (17:00–19:30)** due to volatile stop dwell times and mixed traffic interference.
* This proves that simple linear models cannot capture queue spillover dynamics, motivating our next phase: **Deep Temporal Graph & Transformer architectures**.

---

## 🚀 How to Run the Notebook

To view or re-run the complete benchmark:

```bash
# Activate your environment
source .venv/bin/activate

# Open the notebook in VS Code or JupyterLab
jupyter lab "Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb"
```

All 24 cells execute sequentially in ~10 seconds.
