# Milestone 5: Travel Time Baseline Models

**Author:** Vishal Singh  
**Notebook:** [`05_Baseline_Travel_Time_Models.ipynb`](05_Baseline_Travel_Time_Models.ipynb)  
**Metrics Table:** [`results/metrics_comparison.csv`](results/metrics_comparison.csv)  
**Diagnostic Charts:** [`results/baseline_model_diagnostics.png`](results/baseline_model_diagnostics.png)

---

## Why I built this milestone

Before we build complex deep learning models (like Transformers or LSTMs), we have to answer an honest question:  
**Does machine learning actually beat a simple historical average or a basic speed formula?**

If a simple average lookup gives an error of 30 seconds, and a complex neural network gives an error of 35 seconds, then the neural network is useless. That is why I built this benchmark suite.

In this updated version, I structured every bus trip as a **connected sequence of stops**:

$$\text{Trip}: \quad [\text{Stop 1}] \xrightarrow{\text{time}_1} [\text{Stop 2}] \xrightarrow{\text{time}_2} [\text{Stop 3}] \dots \xrightarrow{\text{time}_{N-1}} [\text{Stop } N]$$

This allows the models to see how long the bus took on the **previous stop** (`prev_travel_time_sec`), exactly how a real GPS tracker monitors a delayed bus.

---

## What approaches did I test?

I tested three distinct tiers of approaches on the exact same unseen future bus trips:

1. **Non-ML Reference Baselines (Simple Heuristics):**
   * *Overall Median Guess:* Always guessing 58 seconds (the training median travel time).
   * *Physics Rule ($d / v$):* Distance divided by free-flow urban speed (18 km/h).
   * *Bus Stop Historical Average:* Looking up what this road segment historically took in the past.
   * *Trip Last-Stop Persistence:* Guessing that the next stop will take the same time as the stop right before it.

2. **Linear & Non-Linear Classical ML Models (Sequence-Informed):**
   * *Linear Classical ML:* Linear Regression (Ridge).
   * *Non-Linear Classical ML:* Kalman Filter Speed Tracker, SVM (RBF SVR), Neural Network (ANN / MLP), Random Forest (30 trees, depth 12), and Gradient Boosted Decision Trees (GBDT).

3. **Deep Sequence Model (PyTorch):**
   * *Trip LSTM:* A 2-layer recurrent neural network with `StandardScaler` normalization and validation checkpointing that processes the entire trip as a 3D sequence tensor `[batch_size, seq_len, features]`.

---

## The Results (Tested on 600 Future Trips / 19,153 Stop Segments)

All models were evaluated strictly on future, unobserved bus trips in chronological order:

| Model / Baseline | Category | MAE (sec) | RMSE (sec) | R² Score | Adjusted R² | Improvement over Guess |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Trip LSTM (Deep Sequence)** | Deep Sequence Model | **21.92s** | 50.36s | 0.7049 | 0.7048 | **+57.9%** |
| **Random Forest** | Non-Linear Classical ML | **24.78s** | **45.32s** | **0.7137** | **0.7135** | **+52.4%** |
| **Gradient Boosting (GBDT)** | Non-Linear Classical ML | **27.99s** | 48.91s | 0.6664 | 0.6663 | **+46.2%** |
| **Bus Stop Historical Average** | Reference Baseline (Non-ML) | **33.72s** | 54.26s | 0.5896 | 0.5895 | +35.2% |
| **Neural Network (ANN)** | Non-Linear Classical ML | **33.90s** | 54.29s | 0.5891 | 0.5889 | +34.8% |
| **SVM (RBF SVR)** | Non-Linear Classical ML | **36.26s** | 67.16s | 0.3712 | 0.3709 | +30.3% |
| **Kalman Filter Speed Tracker** | Non-Linear Classical ML | **39.11s** | 67.48s | 0.3651 | 0.3651 | +24.8% |
| **Linear Regression** | Linear Classical ML | **43.20s** | 73.21s | 0.2527 | 0.2523 | +17.0% |
| **Physics Rule ($d / v$)** | Reference Baseline (Non-ML) | **47.19s** | 100.56s | -0.4098 | -0.4099 | +9.3% |
| **Trip Last-Stop Persistence** | Reference Baseline (Non-ML) | **50.42s** | 82.58s | 0.0494 | 0.0493 | +3.1% |
| **Overall Median Guess** | Reference Baseline (Non-ML) | **52.03s** | 91.78s | -0.1743 | -0.1744 | 0.0% |

---

## Cross-Validation, Tree Depth & Dwell-Time Ablation

1. **Tree Depth & Overfitting Check (3-Fold `GroupKFold` CV):**
   * **Random Forest:** `max_depth=4` underfits (Train MAE 30.14s, Test MAE 33.01s). `max_depth=12` gives the best Test MAE (**24.78s**), while `max_depth=16` overfits (Train MAE drops to 10.12s while Test MAE worsens to 25.24s).
   * **GBDT:** `max_depth=8` improves Test MAE to **27.02s** compared to `max_depth=None` (27.99s).
2. **Dwell-Time Ablation (With vs. Without `dwell_time_sec`):**
   * **Linear Regression:** 43.20s $\to$ 44.62s (+1.42s without dwell time)
   * **Random Forest:** 24.78s $\to$ 30.15s (+5.36s without dwell time)
   * **GBDT:** 27.99s $\to$ 35.00s (+7.00s without dwell time)

---

## What I learned from these experiments

1. **Proper feature scaling unlocks Trip LSTM:**
   * Scaling sequence features with `StandardScaler` and checkpointing on the validation set brought Trip LSTM from 33.51s down to **21.92s MAE** (+57.9% over median guessing), while **Random Forest** achieved the highest $R^2$ (**0.7137**, Adjusted $R^2$ **0.7135**).
2. **Upstream delay information makes a massive difference:**
   * Giving models the previous stop's actual travel time (`prev_travel_time_sec`) cut errors significantly. When a bus gets stuck at Stop 2, the downstream delay is carried forward.
3. **Foundation for Milestone 6:**
   * This directly motivates **Milestone 6**, where we use entity embeddings, causal Transformers, and Graph Neural Networks (GNN / DCRNN) on the full multi-day dataset.

---

## How to run the notebook

Open the notebook in your IDE (VS Code or JupyterLab):
```bash
source .venv/bin/activate
jupyter lab "Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb"
```
Click **"Run All"** — it runs through the data preparation, trains all 10 models, and plots the diagnostic charts in under 15 seconds.
