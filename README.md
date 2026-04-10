# Enhancing Esports Performance via EEG Feedback

EEG-based player focus analysis and decision support for esports performance monitoring.

This project combines:
- a reproducible EEG classification pipeline
- a saved deployment model for player focus analysis
- a Streamlit dashboard for player-level insights
- project documentation and report-generation scripts

The current workflow uses real EEG data from processed match sessions and compares exactly three machine-learning models:
- `RandomForestClassifier`
- `SVC`
- `XGBClassifier`

## Project Goal

The goal of this project is to estimate a player's focus state from EEG band-power features and turn those predictions into practical, coaching-style decision support.

The system is designed to support use cases such as:
- identifying whether a player appears focused before or during play
- monitoring mental readiness using EEG-derived signals
- supporting future readiness layers like:
  - Ready to Play
  - Play with Caution
  - Needs Reset / Needs Rest

This is a performance-monitoring project, not a medical diagnostic system.

## Current Project Status

The repository currently supports:
- model comparison on the EEG dataset
- saved deployment artifact for `Focus`
- per-player dashboard analysis
- technical explanation and report generation

The preferred deployment model is currently **XGBoost** for focus analysis, because it offered the strongest discrimination performance (`ROC-AUC`) in the current comparison, even though **SVM achieved the highest F1-score**.

## Repository Structure

```text
PlayerEEG/
├── app.py                           # Streamlit dashboard
├── player_analysis.py               # Player-level inference and dashboard logic
├── compare_models.py                # 3-model comparison pipeline (RF / SVM / XGBoost)
├── data_loader.py                   # Shared EEG loading and preprocessing
├── run_xgboost_only.py              # Simple local script for single-player focus testing
├── EEG_Project_Explanation.md       # Technical explanation document
├── archive/                         # Legacy/experimental scripts kept for reference
├── eeg_data/                        # Processed EEG sessions and metadata
├── model_output_comparison/         # Comparison outputs and saved model
├── requirements.txt                 # Python dependencies
└── README.md                        # Project overview and usage
```

## Data Overview

Processed session data is stored under `eeg_data/sessions/`.

Each session contains:
- `band_power.csv`
  - EEG band-power features over time
- `metrics.csv`
  - continuous cognitive targets such as `Focus`, `Stress`, `Engagement`
- `meta_info.json`
  - metadata used to build stable player IDs

The shared loader in `data_loader.py`:
- reads all session folders
- aligns targets to EEG timestamps
- optionally adds temporal rolling features
- optionally applies per-session normalization
- returns:
  - a combined dataframe
  - ordered `feature_columns`

## Model Comparison Workflow

The comparison script is:

```bash
python3 compare_models.py
```

### What it does

- loads EEG data through `load_all_sessions()`
- builds a classification task for one target at a time
- compares:
  - Random Forest
  - SVM
  - XGBoost
- evaluates with cross-subject validation using `GroupKFold` on `player_id`
- computes:
  - Accuracy
  - Precision
  - Recall
  - F1-score
  - ROC-AUC
- saves:
  - `results_summary.csv`
  - `model_comparison.json`
  - confusion matrices
  - `selected_model_focus.joblib`

### Label handling

The original `Focus` target is continuous.

For classification:
- the training fold median is used as the threshold
- labels are binarized as:
  - `1` if `Focus > threshold`
  - `0` otherwise

This is done fold-by-fold to avoid leakage during evaluation.

## Current Results Snapshot

From `model_output_comparison/results_summary.csv` for `Focus`:

| Model | Accuracy | Precision | Recall | F1-score | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| RandomForest | 0.5827 | 0.6023 | 0.5212 | 0.5310 | 0.6301 |
| SVM | 0.6010 | 0.5773 | 0.6482 | 0.6083 | 0.6378 |
| XGBoost | 0.5887 | 0.5981 | 0.5688 | 0.5592 | 0.6453 |

### Interpretation

- **Best F1 model:** `SVM`
- **Preferred deployment model:** `XGBoost`

Why XGBoost is selected for deployment:
- this project is intended to support probability-aware decision making
- ROC-AUC is especially relevant for ranking and threshold-based readiness logic
- XGBoost achieved the strongest discrimination performance in the current experiment

## Streamlit Dashboard

Launch the dashboard with:

```bash
streamlit run app.py
```

### Dashboard features

- select a real player from the dataset
- run focus analysis using the saved model
- view:
  - player ID
  - sample count
  - session count
  - accuracy
  - focus ratio
  - focused vs not-focused counts
  - final player status
- receive coaching-style recommendations based on the result

### Final status logic

The dashboard uses the saved model to predict focused/not-focused samples for the selected player.

Status is determined by predicted focus ratio:
- `Focused` if ratio `>= 0.60`
- `Moderate` if ratio `>= 0.45` and `< 0.60`
- `Not Focused` if ratio `< 0.45`

### Dashboard architecture

The dashboard reuses existing project components:
- `app.py`
  - UI and layout
- `player_analysis.py`
  - player-level inference and recommendation logic
- `data_loader.py`
  - EEG preprocessing and session loading
- `model_output_comparison/selected_model_focus.joblib`
  - saved deployment artifact

## Reports and Documentation

Generate the model-selection PDF report:

```bash
python3 generate_xgboost_report.py
```

This produces:
- `model_output_comparison/xgboost_final_selection_report.pdf`

Generate the technical explanation documents:

```bash
python3 generate_project_explanation.py
```

This produces:
- `EEG_Project_Explanation.md`
- `EEG_Project_Explanation.pdf`

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Current dependencies:
- `pandas`
- `numpy`
- `matplotlib`
- `scikit-learn`
- `joblib`
- `xgboost`
- `streamlit`

## Recommended Usage Order

```bash
# 1) Install dependencies
pip install -r requirements.txt

# 2) Regenerate comparison outputs if needed
python3 compare_models.py

# 3) Run the dashboard
streamlit run app.py
# 4) Generate project report(s)
python3 generate_xgboost_report.py
python3 generate_project_explanation.py
```

## Archived Scripts

Legacy or experimental scripts are kept in `archive/` for reference and future work.

These are not part of the current main workflow, but are preserved for documentation and experimentation:
- `archive/train_models.py`
- `archive/train_advanced.py`
- `archive/diagnose_generalization.py`
- `archive/simulate_realtime.py`

## Notes

- The current saved deployment model is `model_output_comparison/selected_model_focus.joblib`.
- The dashboard and player analysis depend on this artifact being available.
- Session normalization is an offline simplification and may differ from a strict real-time setup.
- The repository includes processed EEG session data used by the current workflow.

## License / Ownership

Add your preferred license and authorship details here if you want to publish the repository publicly.
