# SKILLPULSE – MODEL CARD: SKILL-TO-ROLE CLASSIFIER (`role_classifier` v1.0.0)

- **Artifact:** `models/saved_models/role_classifier.joblib` (`12,218,636` bytes)
- **Metadata:** `models/saved_models/role_classifier_metadata.json`
- **Evaluation Report:** `reports/ml/role_classifier_evaluation.json`, `reports/ml/role_classifier_comparison.csv`
- **Plot:** `reports/ml/role_confusion_matrix.png`
- **Algorithm:** `Pipeline(ColumnTransformer(num + cat + ESCO Skill TF-IDF) -> LGBMClassifier(class_weight="balanced"))`
- **Training Data:** `25,961` jobs (`32,438` total across `19` role categories; `6,477` held-out test).
- **Strict Non-Leakage:** `normalized_title` is **completely excluded** from inputs; predictions rely strictly on ESCO canonical skills, 13 domain shares, experience range, and work mode.

## Held-Out Test Performance (`n = 6,477`, 0 Group Overlap)
- **Macro-F1 (Primary):** `0.5663` (vs. `DummyClassifier` `0.0357`)
- **Weighted-F1:** `0.6723`
- **Top-1 Accuracy:** `65.96%`
- **Top-3 Accuracy:** `91.29%`

## Strongest & Weakest Classes (Transparent Per-Class Diagnostics)
- **Strongest Roles:** `AI Trainer / Data Labeler` (`F1=0.9091`, `n=18`), `Software Engineer` (`F1=0.7646`, `n=3,335`), `QA / Test Engineer` (`F1=0.7466`, `n=407`), `Security Engineer` (`F1=0.7237`, `n=125`), `Mobile Developer` (`F1=0.7108`, `n=70`).
- **Weakest / Rare Roles:** `Product Manager` (`F1=0.0000`, `n=9` — extremely rare in dataset and lacks distinct technical skill signature), `Other Tech` (`F1=0.2955`, `n=342` — heterogeneous catch-all bucket), `Data Scientist` (`F1=0.4161`, `n=67` — overlaps heavily with ML/AI Engineer & Data Analyst).

## Limitations
- Outputs are uncalibrated class scores (`probabilities_calibrated: false`), presented transparently as ranked recommendations rather than guaranteed hiring probabilities.
- Rare roles with `<50` total postings (`Product Manager`) have unreliable recall.
