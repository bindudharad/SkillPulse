# SKILLPULSE – MODEL CARD: SALARY PREDICTOR (`salary_predictor` v1.0.0)

- **Artifact:** `models/saved_models/salary_predictor.joblib` (`1,016,912` bytes)
- **Metadata:** `models/saved_models/salary_predictor_metadata.json`
- **Evaluation Report:** `reports/ml/salary_model_evaluation.json`, `reports/ml/salary_model_comparison.csv`
- **Plots:** `reports/ml/salary_actual_vs_predicted.png`, `reports/ml/salary_feature_importance.png`
- **Algorithm:** `TransformedTargetRegressor(Pipeline(ColumnTransformer -> LGBMRegressor_Tuned), log1p/expm1)`
- **Training Data:** `5,032` deduplicated Indian tech job postings (`1–60 LPA` clean band) from `jobs_cleaned.csv` + `job_skill_relationships.csv`.
- **Validation:** Outer 80/20 `GroupShuffleSplit` (`n_test = 1,253` clean / `1,257` unfiltered) + Inner 5-fold `GroupKFold` grouped by `(company_name, normalized_title, normalized_city)`. Zero group overlap.

## Held-Out Test Performance
| Metric | Clean Band (`1–60 LPA`, `n=1,253`) | Unfiltered (`n=1,257`) |
|---|---:|---:|
| **MAE (LPA)** | `3.6631` | `3.7217` |
| **RMSE (LPA)** | `6.0417` | `6.2172` |
| **R²** | `0.6273` | `0.6214` |
| **Median Absolute Error (LPA)** | `1.8110` | `1.8360` |
| **Within ±3 LPA** | `62.33%` | `62.13%` |
| **80% Conformal Interval Coverage** | `78.93%` (Calibrated) | — |

## Subgroup Performance by Experience Band (Held-Out Test)
| Experience Band | `n` | MAE (LPA) | MdAE (LPA) | Within ±3 LPA |
|---|---:|---:|---:|---:|
| `0-2 yrs` | `348` | `1.58` | `0.84` | `86.78%` |
| `3-5 yrs` | `509` | `3.43` | `2.01` | `62.28%` |
| `6-8 yrs` | `271` | `5.31` | `4.16` | `43.17%` |
| `9-12 yrs` | `107` | `5.64` | `4.20` | `41.12%` |
| `13+ yrs` | `18` | `14.06` | `11.75` | `5.56%` |

## Limitations & Responsible Use
- **Selection Bias:** Trained on the `19.66%` of Naukri.com postings with disclosed salaries (`>0 LPA`). Undisclosed executive/FAANG equity packages are underrepresented.
- **Senior Executive Variance:** Error increases sharply for `13+ yrs` (`n=18`, MAE `14.06 LPA`) due to wide executive pay dispersion and low sample size.
- **Non-Causal:** Estimates expected market compensation for a profile; does not guarantee causal pay uplift from adding a single skill.
