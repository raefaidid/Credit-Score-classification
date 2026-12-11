"""Data Preparation page: A2 cleaning today, A3/A4 in later slices."""

from __future__ import annotations

import streamlit as st

from credit_score import config
from credit_score.arff_io import read_arff, write_arff
from credit_score.artifacts import record_artifact
from credit_score.cleaning import clean_data, decision_log
from credit_score.data import load_train, sample_frame
from credit_score.preview import render_table_png


def _a2_cleaning() -> None:
    st.markdown("### A2 Cleaning")
    st.caption("A2.3 missing values · A2.4 noise · A2.5 outliers · A2.6 file_cleaned.arff")

    if st.button("Run cleaning", key="run_cleaning", type="primary"):
        frame = load_train()
        sample_n = config.sample_rows()
        if sample_n:
            frame = sample_frame(frame, sample_n)
        with st.spinner("Cleaning data..."):
            cleaned, report = clean_data(frame)
            path = write_arff(cleaned, config.CLEANED_PATH, "credit_score_cleaned")
            record_artifact(
                "cleaning",
                path,
                {"sentinel_handling": "mean/mode", "outliers": "winsor 1/99"},
                seed=config.SEED,
                rows=len(cleaned),
                columns=len(cleaned.columns),
            )
        st.session_state["cleaned_preview"] = cleaned.head(20)
        st.session_state["cleaning_log"] = decision_log(report)
        st.success(f"Wrote {path.name}: {len(cleaned):,} rows × {len(cleaned.columns)} columns")

    if "cleaning_log" in st.session_state:
        st.markdown("#### Decision log")
        st.dataframe(st.session_state["cleaning_log"], use_container_width=True, hide_index=True)

    preview = st.session_state.get("cleaned_preview")
    if preview is None and config.CLEANED_PATH.exists():
        preview = read_arff(config.CLEANED_PATH).head(20)

    if preview is not None:
        st.markdown("#### A2.6 — Cleaned dataset: first 20 rows, all columns")
        st.dataframe(preview, use_container_width=True, hide_index=True)
        png = render_table_png(preview, "Cleaned data — first 20 rows, all columns")
        st.image(png, caption="Screenshot-ready cleaned preview")
        st.download_button(
            "Download 20-row PNG",
            data=png,
            file_name="file_cleaned_first_20.png",
            mime="image/png",
        )
        if config.CLEANED_PATH.exists():
            st.download_button(
                "Download file_cleaned.arff",
                data=config.CLEANED_PATH.read_bytes(),
                file_name="file_cleaned.arff",
                mime="text/plain",
            )


def render() -> None:
    st.title("Data Preparation")
    st.caption("CRISP-DM Phase 3 of 6 · A2, A3 and A4")

    a2, a3, a4 = st.tabs(["A2 Cleaning", "A3 Transformation", "A4 Reduction"])
    with a2:
        _a2_cleaning()
    with a3:
        st.info("A3 Transformation is implemented in the next task.")
    with a4:
        st.info("A4 Reduction is implemented in a later task.")
