"""Deployment page: model card, artifact index and screenshot checklist."""

from __future__ import annotations

import streamlit as st

from credit_score import config
from credit_score.evaluation import load_result_records


def _artifact_line(label: str, path) -> None:
    if path.exists():
        size = path.stat().st_size
        st.write(f"- **{label}:** `{path.name}` ({size:,} bytes)")
    else:
        st.write(f"- **{label}:** not generated yet")


def render() -> None:
    st.title("Deployment")
    st.caption("CRISP-DM Phase 6 of 6 · model card and presentation evidence")

    st.markdown("## Model card")
    st.markdown(
        f"""
- **Intended use:** classroom demonstration of credit-score classification.
- **Model:** J48-equivalent `DecisionTreeClassifier(criterion="entropy", min_samples_leaf=2)`.
- **Training data:** `data/train.csv` — 100,000 monthly records, 28 attributes.
- **Features:** numeric financial and behavioural attributes plus the documented
  ordinal encodings and constructed ratios. The report-only bands are excluded
  from modelling.
- **Target:** `Credit_Score` — Good / Standard / Poor.
- **Primary metric:** accuracy; the confusion matrix and per-class
  precision/recall/F-measure explain the errors.
- **Privacy:** `ID`, `Customer_ID`, `Name` and `SSN` are excluded from modelling.
- **Version:** V1, seed {config.SEED}.
- **Reproduce:** `uv run python -m credit_score.cli pipeline --stage all --seed 42`.
"""
    )
    st.warning(
        "**J48-equivalent, not WEKA output.** WEKA J48 splits nominal attributes "
        "natively; scikit-learn requires encoding, so the tree structure can differ. "
        "See `docs/ml-caveats.md`."
    )
    st.caption(
        "No serialized model file is produced in V1; "
        "the app, code and tree image are the evidence."
    )

    records = load_result_records(config.RESULTS_DIR)
    st.markdown("## Best recorded result")
    if records:
        best = max(records, key=lambda item: item["metrics"]["accuracy"])
        st.metric("Best accuracy", f"{best['metrics']['accuracy']:.2%}")
        st.caption(
            f"{best['dataset']} / {best['feature_set']} / {best['protocol']}"
        )
    else:
        st.info("No result yet. Run a J48 protocol on the Modeling page.")

    st.markdown("## Artifact index")
    _artifact_line("Cleaned dataset", config.CLEANED_PATH)
    _artifact_line("Processed dataset", config.PROCESSED_PATH)
    _artifact_line("Reduced dataset", config.REDUCED_PATH)
    _artifact_line("Comparison workbook", config.COMPARISON_PATH)
    if config.RESULTS_DIR.exists():
        result_count = len(list(config.RESULTS_DIR.glob("*.json")))
        st.write(f"- **Run results:** {result_count} JSON files")

    st.markdown("## Screenshot checklist")
    st.markdown(
        """
Use `?screenshot=1` at 1920×1080. The sidebar, toolbar and footer are hidden and
the `GROUP_4` watermark stays visible.

| PDF task | Page / panel |
|---|---|
| A1 problem and source | Business Understanding |
| A2.1–A2.2 profiles | Data Understanding → profiles |
| A2.3–A2.5 missing, noise, outliers | Data Understanding → evidence panels |
| A2.6 cleaned dataset | Data Preparation → A2 Cleaning |
| A3.1–A3.4 transformations | Data Preparation → A3 Transformation |
| A3.5 processed dataset | Data Preparation → A3 Transformation |
| A4.1/A4.3 reduction | Data Preparation → A4 Reduction |
| A4.2 feature sets | Evaluation → Processed vs reduced |
| B.2/B.5 protocols | Modeling → Run information |
| B.3 tree | Modeling → Tree visualiser |
| B.6 Excel graph | Evaluation → Download comparison.xlsx |
"""
    )
    st.caption("Full checklist: `docs/screenshots.md`.")

    st.markdown("## Limitations")
    st.markdown(
        """
- Random splits may place rows from the same customer in train and test;
  grouped CV is outside V1.
- Information-gain ranking was fitted once on the full labelled set; strict
  fold-wise ranking is outside V1.
- The unlabelled `test.csv` is not scored in V1.
- This is a J48-equivalent Python result, not a WEKA run.
"""
    )
    st.caption(f"Watermark: {config.TEAM_WATERMARK}")
