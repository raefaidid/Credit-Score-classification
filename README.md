# Credit Score CRISP-DM Explorer

A Streamlit walkthrough of the ISP565/ITS665 group project for the Kaggle
credit-score classification dataset. The app covers the CRISP-DM phases and the
PDF tasks A1–A4 and B.

## Run

```bash
uv sync
uv run streamlit run app.py
```

Open `http://localhost:8501`. Add `?screenshot=1` to any page URL for a clean
1920×1080 capture with the `GROUP_4` watermark and no sidebar/toolbar.

## Reproduce the artifacts

```bash
uv run python -m credit_score.cli pipeline --stage all --seed 42
```

This writes `artifacts/cleaned/file_cleaned.arff`,
`artifacts/processed/file_processed.arff`,
`artifacts/reduced/file_reduced.arff`, J48 result JSON files and
`artifacts/reports/comparison.xlsx`. Generated artifacts are gitignored and are
computed cold on first use.

## Tests

```bash
uv run pytest -q
uv run ruff check .
```

## Method

J48-equivalent decision tree (`DecisionTreeClassifier` with entropy), evaluated
with stratified 10-fold CV, stratified 20-fold CV, 70:30 and 80:20 holdouts.
Accuracy is the primary metric; the confusion matrix and per-class
precision/recall/F-measure explain the errors. It is **not** WEKA output; see
[docs/ml-caveats.md](docs/ml-caveats.md) for the parity caveat and viva notes.

## Data

Kaggle — [Credit score classification](https://www.kaggle.com/datasets/parisrohan/credit-score-classification)
by Rohan Paris (2022, CC0 Public Domain). `data/train.csv` is labelled;
`data/test.csv` is unlabelled and not scored in V1.
