# SKILLPULSE – MODEL TRAINING & COMPARISON REPORT

**Date:** 2026-12-14  
**Random Seed:** `42` across all splits and estimators.

---

## 1. Model 1: Job-Level Salary Prediction (`salary_lpa`)
- **Dataset:** `jobs_cleaned.csv` ⋈ `job_skill_relationships.csv` (`6,376` disclosed → `6,304` after exact dedup → `5,032` train clean 1–60 LPA / `1,253` test clean / `1,257` test unfiltered).
- **Split:** Outer 80/20 `GroupShuffleSplit` + Inner 5-fold `GroupKFold` grouped by `(company_name, normalized_title, normalized_city)`. **Group overlap = `0`**.
- **Target Transform:** `TransformedTargetRegressor(func=np.log1p, inverse_func=np.expm1)`.

### 5-Fold GroupKFold CV Comparison
| Algorithm | Stage | CV RMSE (LPA) | CV MAE (LPA) | CV R² | Within ±3 LPA |
|---|---|---:|---:|---:|---:|
| **`LGBMRegressor_Tuned`** | **Tuned (Winner)** | **`5.667`** | **`3.439`** | **`0.6322`** | — |
| `XGBRegressor_Tuned` | Tuned | `5.743` | `3.489` | `0.6223` | — |
| `LGBMRegressor` | Default | `5.761` | `3.498` | `0.6200` | `64.2%` |
| `HistGradientBoostingRegressor` | Default | `5.768` | `3.523` | `0.6190` | `63.3%` |
| `XGBRegressor` | Default | `5.777` | `3.533` | `0.6179` | `63.8%` |
| `RandomForestRegressor` | Default | `5.848` | `3.548` | `0.6084` | `63.3%` |
| `Ridge` | Default | `6.167` | `3.784` | `0.5646` | `61.8%` |
| `ElasticNet` | Default | `6.502` | `4.010` | `0.5160` | `59.3%` |
| `DummyRegressor` | Median Baseline | `9.769` | `7.285` | `-0.0928` | `20.9%` |

### Held-Out 20% Test Evaluation (`LGBMRegressor_Tuned`)
- **Clean Band (1–60 LPA, `n=1,253`):** RMSE `6.0417 LPA`, MAE `3.6631 LPA`, MdAE `1.8110 LPA`, R² `0.6273`, MAPE `36.67%`, Within ±20% `43.02%`, Within ±3 LPA `62.33%`, **80% Conformal PI Empirical Coverage `78.93%`**.
- **Unfiltered Disclosed (`n=1,257`):** RMSE `6.2172 LPA`, MAE `3.7217 LPA`, MdAE `1.8360 LPA`, R² `0.6214`.

---

## 2. Model 2: Skill-to-Role Classification (`role_category`, 19 classes)
- **Dataset:** `32,438` jobs (`25,961` train / `6,477` test). **Group overlap = `0`**.
- **Leakage Control:** `normalized_title` strictly excluded from features.

### 4-Fold StratifiedGroupKFold CV Comparison
| Algorithm | CV Macro-F1 | CV Weighted-F1 | Top-1 Acc | Top-3 Acc |
|---|---:|---:|---:|---:|
| **`LGBMClassifier_Balanced` (Winner)** | **`0.5396`** | `0.6066` | `59.22%` | `89.50%` |
| `Calibrated_LinearSVC` | `0.5270` | `0.6416` | `67.10%` | `90.81%` |
| `XGBClassifier_Balanced` | `0.5121` | `0.5504` | `53.56%` | `85.75%` |
| `LogisticRegression_Balanced` | `0.5053` | `0.5520` | `53.48%` | `83.63%` |
| `DummyClassifier` | `0.0357` | `0.3489` | `51.39%` | `62.02%` |

### Held-Out 20% Test Evaluation (`LGBMClassifier_Balanced`)
- **Macro-F1:** `0.5663` | **Weighted-F1:** `0.6723` | **Top-1 Accuracy:** `65.96%` | **Top-3 Accuracy:** `91.29%` | **Macro Precision:** `0.5255` | **Macro Recall:** `0.6285`.

---

## 3. Optional Model 3: Work Mode Classification (`work_mode`, EXPERIMENTAL)
- **Leakage Discovery:** Including `city_tier_group`/`normalized_city` caused `Remote-F1 = 0.9973` because Remote jobs have location `"Remote"`. All location features were removed.
- **Leakage-Free Held-Out Test (`n=6,488`):** `LGBMClassifier_Balanced` achieved **Macro-F1 `0.5189`**, **Hybrid-F1 `0.4756`**, **Remote-F1 `0.2188`** (vs. `DummyClassifier` `0.3085`). Below deployment threshold (`0.55 / 0.30`); recorded as **EXPERIMENTAL** and not deployed.
