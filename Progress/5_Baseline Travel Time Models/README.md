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
   * *Overall Median Guess:* Always guessing 49 seconds (the median travel time).
   * *Physics Rule ($d / v$):* Distance divided by free-flow urban speed (18 km/h).
   * *Bus Stop Historical Average:* Looking up what this road segment historically took in the past.
   * *Trip Last-Stop Persistence:* Guessing that the next stop will take the same time as the stop right before it.

2. **Machine Learning Models (Sequence-Informed):**
   * *Linear Regression (Ridge)*
   * *Kalman Filter Speed Tracker:* Dynamically updates estimated speed stop-by-stop along the trip.
   * *Neural Network (ANN / MLP):* 2-layer feedforward network.
   * *Random Forest:* 30 decision trees with depth 12.
   * *Gradient Boosted Decision Trees (GBDT):* Fast histogram-based boosted trees.

3. **Deep Sequence Model (PyTorch):**
   * *Trip LSTM:* A 2-layer recurrent neural network that processes the entire trip as a 3D sequence tensor `[batch_size, seq_len, features]` and passes hidden memory forward across stops.

---

## The Results (Tested on 600 Future Trips / 18,271 Stop Segments)

All models were evaluated strictly on future, unobserved bus trips in chronological order:

| Model / Baseline | Category | Average Error (MAE) | RMSE | R² Score | Improvement over Guess |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Gradient Boosting (GBDT)** | Trained ML Model | **21.13s** | 47.64s | **0.3525** | **+38.6%** |
| **Neural Network (ANN)** | Trained ML Model | **23.67s** | 50.51s | **0.2722** | **+31.2%** |
| **Random Forest** | Trained ML Model | **25.47s** | 57.02s | 0.0724 | **+26.0%** |
| **Linear Regression** | Trained ML Model | **25.87s** | 52.18s | 0.2233 | **+24.8%** |
| **Kalman Filter Speed Tracker** | Trained ML Model | **30.89s** | 57.95s | 0.0418 | **+10.3%** |
| **Physics Rule ($d / v$)** | Reference Baseline | **31.11s** | 55.88s | 0.1093 | +9.6% |
| **Trip LSTM (Deep Sequence)** | Deep Learning Model | **33.51s** | 61.60s | -0.1138 | +2.6% |
| **Overall Median Guess** | Reference Baseline | **34.42s** | 61.47s | -0.0780 | 0.0% |
| **Bus Stop Historical Average** | Reference Baseline | **35.69s** | 57.44s | 0.0586 | -3.7% |
| **Trip Last-Stop Persistence** | Reference Baseline | **41.21s** | 70.69s | -0.4255 | -19.7% |

---

## What I learned from these experiments

1. **Gradient Boosting (GBDT) is the clear winner for tabular baselines:**
   * It achieved an average error of only **21.13 seconds**, easily beating the historical lookup (~35.7s) and physics rule (~31.1s).
   * It trains in under 0.6 seconds.
2. **Upstream delay information makes a massive difference:**
   * Giving models the previous stop's actual travel time (`prev_travel_time_sec`) cut errors significantly. When a bus gets stuck at Stop 2, the downstream delay is carried forward.
3. **Why did basic LSTM perform moderately (~33.5s)?**
   * Without extensive hyperparameter tuning or pretrained route embeddings, a basic vanilla LSTM struggles compared to tree-based models on tabular features.
   * This directly motivates **Milestone 6**, where we use entity embeddings and causal Transformer architectures (similar to Nishant's `demo.ipynb`) to properly capture route geometry.

---

## How to run the notebook

Open the notebook in your IDE (VS Code or JupyterLab):
```bash
source .venv/bin/activate
jupyter lab "Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb"
```
Click **"Run All"** — it runs through the data preparation, trains all 10 models, and plots the diagnostic charts in under 15 seconds.
