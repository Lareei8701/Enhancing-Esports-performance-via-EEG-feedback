# PlayerEEG - EEG Model Comparison Workflow

This project provides a clean, reproducible EEG classification workflow for
cross-subject model comparison in sports/cognitive-state analysis.

## Scope

The final workflow compares exactly three classifiers:
- `RandomForestClassifier`
- `SVC`
- `XGBClassifier`

The shared data pipeline is preserved in `data_loader.py`.

## Quick Start

```bash
# 1) Install dependencies
pip install -r requirements.txt

# 2) Run model comparison (default target: Focus)
python3 compare_models.py

# 3) Launch the Streamlit player dashboard
streamlit run app.py

# 4) Generate final PDF report
python3 generate_xgboost_report.py
```

## Main Files

- `data_loader.py`: shared loading, interpolation, and feature engineering.
- `compare_models.py`: cross-subject evaluation and model artifact generation.
- `player_analysis.py`: reusable player-level inference and status logic.
- `app.py`: Streamlit dashboard for player focus analysis.
- `generate_xgboost_report.py`: PDF report based on computed results only.
- `eeg_data/`: processed EEG sessions and metadata.

## Outputs

`compare_models.py` writes to `model_output_comparison/`:
- `results_summary.csv`
- `model_comparison.json`
- `confusion_matrix_<target>_<model>.png`
- `selected_model_<target>.joblib`

`generate_xgboost_report.py` writes:
- `xgboost_final_selection_report.pdf`

## Dashboard

Run the local dashboard with:

```bash
streamlit run app.py
```

What it does:
- loads the saved `model_output_comparison/selected_model_focus.joblib`
- reuses `data_loader.py` with the artifact's preprocessing flags
- lets you select a real player ID from the dataset
- computes player-level accuracy, focused/not-focused counts, focus ratio, and final status
- generates coaching-style recommendations from the real prediction outcome

## Method Summary

- Features: EEG band power with optional temporal rolling features.
- Split strategy: `GroupKFold` by `player_id` when available.
- Labeling: binary class from train-fold median threshold (leak-safe).
- Metrics: Accuracy, Precision, Recall, F1-score, ROC-AUC.
- Transparency: report shows metric leader(s) and deployment-selection rationale.
