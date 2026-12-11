"""Data Preparation page: A2 cleaning today, A3/A4 in later slices."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from credit_score import config
from credit_score.arff_io import read_arff, write_arff
from credit_score.artifacts import record_artifact
from credit_score.cleaning import clean_data, decision_log
from credit_score.data import load_train, sample_frame
from credit_score.preview import render_table_png
from credit_score.reduction import reduce_data
from credit_score.transformation import transform_data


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


def _a3_transformation() -> None:
    st.markdown("### A3 Transformation")
    st.caption(
        "A3.1 normalisation review · A3.2 discretisation · "
        "A3.3 construction · A3.4 ordinal encoding"
    )

    if not config.CLEANED_PATH.exists():
        st.info("Run A2 cleaning first. A3 reads `file_cleaned.arff`.")
        return

    if st.button("Run transformation", key="run_transformation", type="primary"):
        cleaned = read_arff(config.CLEANED_PATH)
        with st.spinner("Transforming data..."):
            processed, log = transform_data(cleaned)
            path = write_arff(processed, config.PROCESSED_PATH, "credit_score_processed")
            record_artifact(
                "transformation",
                path,
                {
                    "construction": 3,
                    "ordinal": 2,
                    "discretisation": 2,
                    "normalisation": "not applied",
                },
                seed=config.SEED,
                rows=len(processed),
                columns=len(processed.columns),
            )
        st.session_state["processed_preview"] = processed.head(20)
        st.session_state["transformation_log"] = log
        st.success(f"Wrote {path.name}: {len(processed):,} rows × {len(processed.columns)} columns")

    if "transformation_log" in st.session_state:
        st.markdown("#### Ordinal mapping")
        st.dataframe(
            pd.DataFrame(
                [
                    {"Attribute": "Credit_Mix", "Mapping": "Bad=0, Standard=1, Good=2"},
                    {
                        "Attribute": "Payment_of_Min_Amount",
                        "Mapping": "No=0, Yes=1 (NM treated as missing)",
                    },
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )
        st.markdown("#### Transformation log")
        st.dataframe(
            st.session_state["transformation_log"],
            use_container_width=True,
            hide_index=True,
        )

    preview = st.session_state.get("processed_preview")
    if preview is None and config.PROCESSED_PATH.exists():
        preview = read_arff(config.PROCESSED_PATH).head(20)

    if preview is not None:
        st.markdown("#### A3.5 — Processed dataset: first 20 rows, all columns")
        st.dataframe(preview, use_container_width=True, hide_index=True)
        png = render_table_png(preview, "Processed data — first 20 rows, all columns")
        st.image(png, caption="Screenshot-ready processed preview")
        st.download_button(
            "Download 20-row PNG",
            data=png,
            file_name="file_processed_first_20.png",
            mime="image/png",
        )
        if config.PROCESSED_PATH.exists():
            st.download_button(
                "Download file_processed.arff",
                data=config.PROCESSED_PATH.read_bytes(),
                file_name="file_processed.arff",
                mime="text/plain",
            )


def _a4_reduction() -> None:
    st.markdown("### A4 Reduction")
    st.caption("A4.1 ranking · A4.2 feature-set comparison on Evaluation · A4.3 file_reduced.arff")

    if not config.PROCESSED_PATH.exists():
        st.info("Run A3 transformation first. A4 reads `file_processed.arff`.")
        return

    if st.button("Run reduction", key="run_reduction", type="primary"):
        processed = read_arff(config.PROCESSED_PATH)
        with st.spinner("Ranking and selecting features..."):
            reduced, selected, ranking = reduce_data(processed, "infogain", k=config.INFOGAIN_TOP_K)
            path = write_arff(reduced, config.REDUCED_PATH, "credit_score_reduced")
            record_artifact(
                "reduction",
                path,
                {"feature_set": "infogain", "k": config.INFOGAIN_TOP_K},
                seed=config.SEED,
                rows=len(reduced),
                columns=len(reduced.columns),
            )
        st.session_state["reduced_preview"] = reduced.head(20)
        st.session_state["selected_features"] = selected
        st.session_state["feature_ranking"] = ranking
        st.success(f"Wrote {path.name}: {len(selected)} features + target")

    if "selected_features" in st.session_state:
        st.markdown("#### Selected info-gain features")
        st.write(", ".join(st.session_state["selected_features"]))
        st.markdown("#### Ranking")
        st.dataframe(
            st.session_state["feature_ranking"].head(20),
            use_container_width=True,
            hide_index=True,
        )

    preview = st.session_state.get("reduced_preview")
    if preview is None and config.REDUCED_PATH.exists():
        preview = read_arff(config.REDUCED_PATH).head(20)

    if preview is not None:
        st.markdown("#### A4.3 — Reduced dataset: first 20 rows, all columns")
        st.dataframe(preview, use_container_width=True, hide_index=True)
        png = render_table_png(preview, "Reduced data — first 20 rows, all columns")
        st.image(png, caption="Screenshot-ready reduced preview")
        st.download_button(
            "Download 20-row PNG",
            data=png,
            file_name="file_reduced_first_20.png",
            mime="image/png",
        )
        if config.REDUCED_PATH.exists():
            st.download_button(
                "Download file_reduced.arff",
                data=config.REDUCED_PATH.read_bytes(),
                file_name="file_reduced.arff",
                mime="text/plain",
            )


def render() -> None:
    st.title("Data Preparation")
    st.caption("CRISP-DM Phase 3 of 6 · A2, A3 and A4")

    a2, a3, a4 = st.tabs(["A2 Cleaning", "A3 Transformation", "A4 Reduction"])
    with a2:
        _a2_cleaning()
    with a3:
        _a3_transformation()
    with a4:
        _a4_reduction()
