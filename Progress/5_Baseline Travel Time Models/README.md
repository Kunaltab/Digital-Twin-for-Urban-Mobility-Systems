# Milestone 5: Bus Travel Time Prediction — Sequence-Aware ML & Deep Models vs. Non-ML Baselines

## 📌 What is This Milestone About?

In this milestone, we predict **how many seconds a bus will take to reach the next stop**.

In this updated version, every bus trip is structured as a **connected sequence of consecutive stops**:

$$\text{Trip } \mathcal{T}: \quad [\text{Stop}_1] \xrightarrow{\Delta t_1} [\text{Stop}_2] \xrightarrow{\Delta t_2} [\text{Stop}_3] \dots \xrightarrow{\Delta t_{N-1}} [\text{Stop}_N]$$

We evaluate three distinct tiers of approaches on the exact same unseen future bus trips:
1. **Non-ML Reference Baselines (NOT Models):** Fixed guesses, physics speed formulas, historical stop lookups, and last-stop persistence heuristics.
2. **Sequence-Informed Machine Learning Models:** Tabular algorithms (Linear Regression, Kalman Filter, ANN, Random Forest, GBDT) that receive both link features and the **upstream stop's observed travel time** (`prev_travel_time_sec`).
3. **Deep Sequence Models:** Recurrent deep learning models (PyTorch Causal Trip LSTM) that pass hidden memory states continuously across the whole trip.

---

## 📂 Files in this Folder

| File | What It Does |
| :--- | :--- |
| **[`05_Baseline_Travel_Time_Models.ipynb`](05_Baseline_Travel_Time_Models.ipynb)** | **The Complete Interactive Notebook:** Pre-executed notebook containing clean code, markdown explanations, sequence tensor builders, and 3 diagnostic charts. |
| **`results/metrics_comparison.csv`** | Official numbers table showing all evaluated methods across categories. |
| **`results/baseline_model_diagnostics.png`** | 3 visual diagnostic plots comparing accuracy leaderboard, prediction distributions, and error spreads. |

---

## 🏆 Final Scoreboard: Sequence-Aware Trip Evaluation

All approaches were evaluated on **600 held-out future trips (18,271 stop segments)** in strict chronological order:

| Rank | Category | Model Name | Approach | Average Error (MAE) ↓ | RMSE ↓ | $R^2$ Score ↑ | Error Reduction vs Guess |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| 🥇 **1** | 🤖 **Trained ML Model** | **Gradient Boosting (GBDT)** | Boosted Trees | **21.13 seconds** | 47.64s | **0.3525** | **+38.6%** |
| 🥈 **2** | 🤖 **Trained ML Model** | **Neural Network (ANN)** | Feedforward Net | **23.67 seconds** | 50.51s | **0.2722** | **+31.2%** |
| 🥉 **3** | 🤖 **Trained ML Model** | **Random Forest** | Bagged Trees | **25.47 seconds** | 57.02s | 0.0724 | **+26.0%** |
| **4** | 🤖 **Trained ML Model** | **Linear Regression** | Ridge Linear | **25.87 seconds** | 52.18s | 0.2233 | **+24.8%** |
| **5** | 🤖 **Trained ML Model** | **Kalman Filter Speed Tracker** | Dynamic State-Space | **30.89 seconds** | 57.95s | 0.0418 | **+10.3%** |
| **6** | 📊 **Reference Baseline (Non-ML)** | **Physics Rule (Distance / Speed)** | Kinematic Formula | **31.11 seconds** | 55.88s | 0.1093 | +9.6% |
| **7** | 🧠 **Deep Sequence Model** | **Trip LSTM (Deep Sequence)** | Causal RNN (PyTorch) | **33.51 seconds** | 61.60s | -0.1138 | +2.6% |
| **8** | 📊 **Reference Baseline (Non-ML)** | **Overall Median Guess** | Fixed Constant | **34.42 seconds** | 61.47s | -0.0780 | 0.0% |
| **9** | 📊 **Reference Baseline (Non-ML)** | **Bus Stop Historical Average** | Lookup Table | **35.69 seconds** | 57.44s | 0.0586 | -3.7% |
| **10** | 📊 **Reference Baseline (Non-ML)** | **Trip Last-Stop Persistence** | Sequential Heuristic | **41.21 seconds** | 70.69s | -0.4255 | -19.7% |

---

## 🔬 Key Takeaways:

1. **Upstream Delay Information Dramatically Boosts Prediction:**
   * Adding the previous segment's observed travel time (`prev_travel_time_sec`) allows tree and neural models to understand whether a bus is currently encountering congestion.
   * **GBDT achieves 21.13s MAE** (+38.6% error reduction over the median guess).
2. **True Trip-Level Splitting Eliminates Leakage:**
   * In this update, records are partitioned strictly by complete bus trips in chronological order (2,800 train trips $\to$ 600 validation trips $\to$ 600 future test trips).
3. **Gateway to Milestone 6 (Transformers & TCNs):**
   * The PyTorch sequence tensor pipeline (`[batch_size, seq_len, features]`) demonstrated in Part C connects directly with teammate deep learning architectures (Transformers with causal attention and Temporal Convolutional Networks).

---

## 🚀 How to Run the Notebook

```bash
# Open the notebook in VS Code or JupyterLab
jupyter lab "Progress/5_Baseline Travel Time Models/05_Baseline_Travel_Time_Models.ipynb"
```
Click **"Run All"** — it executes in under 15 seconds.
