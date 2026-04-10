# EEG Project Technical Explanation

## 1) Project Overview

This project predicts EEG-derived player focus state in a sports context using supervised machine learning.
The core problem is not only raw classification (high vs low focus), but building a reliable base for future decision support such as:
- Ready to Play
- Play with Caution
- Needs Rest

The production-facing workflow is implemented in `compare_models.py` and compares exactly three models:
- `RandomForestClassifier`
- `SVC`
- `XGBClassifier`

The project solves two practical challenges:
- **Cross-subject generalization**: EEG patterns vary significantly between players.
- **Probability-aware decisions**: downstream readiness logic needs calibrated ranking/discrimination, not only hard labels.

---

## 2) Data Flow

### Data source

Session data lives under `eeg_data/sessions/<session_id>/` with:
- `band_power.csv`: EEG band-power time series features.
- `metrics.csv`: continuous cognitive labels over time (e.g., `Focus`, `Stress`, `Engagement`).
- `meta_info.json`: metadata including team, used to build robust player IDs.

### How `data_loader.py` works

The function `load_all_sessions()` performs the end-to-end ingestion pipeline:
1. Iterate all session folders.
2. Read `band_power.csv` and `metrics.csv`.
3. Build feature frame from band-power signals.
4. Optionally add temporal rolling features.
5. Optionally normalize per session.
6. Interpolate metric labels to align with feature timestamps.
7. Add metadata columns (`session_id`, `player_id`).
8. Return:
   - combined dataframe `df`
   - `feature_cols` (all model inputs excluding targets and metadata)

The helper `get_player_id()` avoids identity collision by building IDs like `amateurs_1` / `pros_1`.

### How `X` and `y` are formed

In `compare_models.py`, `load_data_for_target()`:
- calls `load_all_sessions(..., target_cols=[target])`
- drops rows with missing required values
- constructs:
  - `X`: `df[feature_cols]` as numeric matrix
  - `y_cont`: continuous target vector for chosen label (default `Focus`)
  - `groups`: `player_id` for group-aware CV

---

## 3) Feature Engineering

### EEG band-power features

Raw features are electrode-band combinations from `band_power.csv` (e.g., theta/alpha/beta/gamma across channels).
These represent short-term spectral dynamics correlated with cognitive workload and attention.

### Temporal features (rolling mean/std)

`load_all_sessions(temporal_features=True)` appends:
- rolling mean (`*_mean5s`)
- rolling std (`*_std5s`)

Why:
- EEG is noisy and state transitions are temporal, not point-in-time only.
- Rolling mean captures trend.
- Rolling std captures local volatility/stability.

### Session normalization

`session_normalize=True` applies per-session Z-score scaling.
Why:
- Reduces player/session baseline shifts.
- Improves cross-subject comparability.

Note: as documented in `data_loader.py`, full-session normalization is an offline simplification.

---

## 4) Model Training (`compare_models.py`)

### Model creation

`create_models()` defines exactly three models:
- `RandomForest`: tree ensemble baseline for nonlinear patterns.
- `SVM`: wrapped in `Pipeline([StandardScaler(), SVC(...)])` to enforce proper scaling.
- `XGBoost`: gradient-boosted trees with logistic objective and probabilistic output.

### Training and evaluation loop

`run_comparison_for_target()` orchestrates the flow:
1. Load dataset (`load_data_for_target`)
2. Build CV folds (`get_cv_splits`)
3. Evaluate each model (`evaluate_model_cv`)
4. Save confusion matrices (`plot_confusion_matrices`)
5. Select model labels:
   - `best_f1_model` via `select_best_f1_model`
   - `preferred_deployment_model` via `select_preferred_deployment_model`
6. Retrain selected deployment model and save artifact (`train_and_save_best_model`)

### GroupKFold explanation

`get_cv_splits()` prioritizes `GroupKFold` with `group=player_id`.
Why:
- Samples from the same player are kept in either train or validation fold.
- Prevents identity leakage and gives realistic cross-player performance.
- If grouping is impossible, fallback is `StratifiedKFold`.

---

## 5) Label Processing

The project starts from continuous target values (`y_cont`) and converts them to binary per fold:
- threshold = median of **training fold only**
- class rule: `1 if y > threshold else 0`

Implemented in `evaluate_model_cv()`.

Why this prevents leakage:
- Validation labels are binarized with a threshold derived only from training data.
- Validation distribution does not influence class boundary.
- This keeps each fold leakage-safe and fair.

---

## 6) Evaluation

Per model and per fold, `evaluate_model_cv()` computes:
- **Accuracy**: overall correctness.
- **Precision**: reliability of predicted high-focus class.
- **Recall**: ability to capture true high-focus cases.
- **F1-score**: harmonic balance between precision and recall.
- **ROC-AUC**: ranking/discrimination quality across thresholds.

Why all five matter:
- F1 is useful for fixed-threshold classification quality.
- ROC-AUC is critical for downstream threshold tuning and risk-tier decision policies.

---

## 7) Confusion Matrix

`plot_confusion_matrices()` saves confusion matrices for each model.

Definitions:
- **TN**: correctly identified low-focus.
- **FP**: predicted high-focus when actually low-focus.
- **FN**: predicted low-focus when actually high-focus.
- **TP**: correctly identified high-focus.

Player-context interpretation:
- FP may overestimate readiness (risk of allowing play when caution is needed).
- FN may over-trigger caution/rest (conservative but potentially over-restrictive).
- Operational policy determines which error type is more costly.

---

## 8) Model Selection

The project intentionally separates two decisions:

1. **`best_f1_model`** (`select_best_f1_model`)
   - Prioritizes F1, then ROC-AUC, then accuracy.
   - Captures best fixed-threshold classifier quality.

2. **`preferred_deployment_model`** (`select_preferred_deployment_model`)
   - Prioritizes ROC-AUC mean, then ROC-AUC stability (lower std), then F1.
   - Captures discrimination quality for probability-based decision layers.

From current computed results (`target=Focus`):
- `best_f1_model`: **SVM**
- `preferred_deployment_model`: **XGBoost**

Observed metric highlights:
- SVM F1 = 0.6083
- XGBoost F1 = 0.5592
- RandomForest F1 = 0.5310
- XGBoost ROC-AUC = 0.6453 (highest)

Why XGBoost is selected:
- This project roadmap depends on probabilistic ranking for readiness levels.
- ROC-AUC and threshold flexibility are central for that decision layer.
- XGBoost provides strongest discrimination while staying competitive in other metrics.

---

## 9) Saved Model

`train_and_save_best_model()` stores:
- `model`: trained estimator instance
- `target`: target label name (e.g., `Focus`)
- `threshold`: median threshold used for binary mapping
- `feature_columns`: expected input order
- `label_definition`: class mapping rule
- `temporal_features`: whether temporal engineering was enabled
- `session_normalize`: whether session normalization was enabled

File path pattern:
- `model_output_comparison/selected_model_<target>.joblib`

This metadata makes inference reproducible and guards against feature-order mismatch.

---

## 10) Full Execution Flow (`python3 compare_models.py`)

1. Parse CLI arguments (`parse_args`).
2. Create output folder `model_output_comparison/`.
3. Determine target(s) (`--target` or `--all-targets`).
4. For each target:
   - load/prepare data (`load_data_for_target`)
   - generate CV splits (`get_cv_splits`)
   - evaluate each model (`evaluate_model_cv`)
   - render confusion matrices (`plot_confusion_matrices`)
   - compute `best_f1_model` and `preferred_deployment_model`
   - retrain and save deployment model (`train_and_save_best_model`)
5. Export summary artifacts:
   - `results_summary.csv`
   - `model_comparison.json`
   - `confusion_matrix_<target>_<model>.png`
   - `selected_model_<target>.joblib`

---

## Numerical Results Snapshot (`Focus`)

| Model | Accuracy | Precision | Recall | F1-score | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| RandomForest | 0.5827 | 0.6023 | 0.5212 | 0.5310 | 0.6301 |
| SVM | 0.6010 | 0.5773 | 0.6482 | 0.6083 | 0.6378 |
| XGBoost | 0.5887 | 0.5981 | 0.5688 | 0.5592 | 0.6453 |

---

## Regeneration Commands

```bash
# Recompute model outputs
python3 compare_models.py

# Regenerate this explanation document
python3 generate_project_explanation.py
```
