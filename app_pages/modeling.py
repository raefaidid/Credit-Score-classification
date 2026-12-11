"""Modeling page: J48, four protocols and downloadable trees."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from credit_score import config, plots
from credit_score.arff_io import read_arff
from credit_score.evaluation import comparison_rows, save_run_result, weka_report
from credit_score.modeling import fit_tree, run_protocol
from credit_score.reduction import feature_columns, select_features


def _load_processed() -> pd.DataFrame:
    return read_arff(config.PROCESSED_PATH)


def _load_reduced() -> pd.DataFrame:
    return read_arff(config.REDUCED_PATH)


def _render_report(report: dict, result, frame: pd.DataFrame, features: list[str]) -> None:
    st.markdown("### Run information")
    st.json(report["run_information"])

    summary = report["summary"]
    columns = st.columns(4)
    columns[0].metric("Accuracy", f"{summary['accuracy']:.2%}")
    columns[1].metric("Error rate", f"{summary['error_rate']:.2%}")
    columns[2].metric("Correct", summary["correct"])
    columns[3].metric("Incorrect", summary["incorrect"])

    st.markdown("### Detailed accuracy by class")
    st.dataframe(
        pd.DataFrame(report["detailed_accuracy"]),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("### Confusion matrix")
    st.plotly_chart(
        plots.confusion_matrix_chart(report["confusion_matrix"], tuple(report["classes"])),
        use_container_width=True,
    )

    st.markdown("### Tree visualiser")
    model = fit_tree(frame, features)
    png = plots.tree_png(model, features, list(config.CLASS_ORDER))
    st.image(png, caption="J48-equivalent tree (depth-limited for display)")
    st.download_button(
        "Download tree PNG",
        data=png,
        file_name=f"j48_tree_{result.dataset}_{result.protocol}.png",
        mime="image/png",
    )


def render() -> None:
    st.title("Modeling")
    st.caption("CRISP-DM Phase 4 of 6 · B.2, B.3, B.5")

    available = []
    if config.PROCESSED_PATH.exists():
        available.append("processed")
    if config.REDUCED_PATH.exists():
        available.append("reduced")
    if not available:
        st.info("Run A3 transformation and A4 reduction first.")
        return

    controls = st.columns(3)
    dataset = controls[0].selectbox("Dataset", available)
    protocol = controls[1].selectbox("Protocol", list(config.PROTOCOLS))
    controls[2].metric("Model", "J48")

    if st.button(f"Run J48 {protocol}", key="run_j48", type="primary"):
        frame = _load_processed() if dataset == "processed" else _load_reduced()
        if dataset == "processed":
            features = feature_columns(frame)
            feature_set = "all"
        else:
            features = [column for column in frame.columns if column != config.TARGET]
            feature_set = "infogain"
        with st.spinner(f"Running J48 {protocol}..."):
            result = run_protocol(
                frame,
                features,
                protocol,
                dataset=dataset,
                feature_set=feature_set,
            )
            report = weka_report(result)
            path = config.RESULTS_DIR / f"j48_{dataset}_{feature_set}_{protocol}.json"
            save_run_result(result, path)
        st.session_state["modeling_report"] = report
        st.session_state["modeling_result"] = result
        st.session_state["modeling_frame"] = frame
        st.session_state["modeling_features"] = features
        st.success(f"Saved {path.name}")

    if "modeling_report" in st.session_state:
        _render_report(
            st.session_state["modeling_report"],
            st.session_state["modeling_result"],
            st.session_state["modeling_frame"],
            st.session_state["modeling_features"],
        )

    st.markdown("### Feature-set comparison (A4.2)")
    if config.PROCESSED_PATH.exists() and st.button(
        "Run feature-set comparison", key="run_feature_sets"
    ):
        processed = _load_processed()
        tables = []
        with st.spinner("Comparing all, domain and infogain at 10-fold..."):
            for set_name in config.FEATURE_SET_NAMES:
                features = select_features(processed, set_name)
                result = run_protocol(
                    processed,
                    features,
                    "cv10",
                    dataset="processed",
                    feature_set=set_name,
                )
                save_run_result(
                    result,
                    config.RESULTS_DIR / f"j48_processed_{set_name}_cv10.json",
                )
                tables.append(comparison_rows([result]))
        st.session_state["feature_comparison"] = pd.concat(tables, ignore_index=True)

    if "feature_comparison" in st.session_state:
        st.dataframe(
            st.session_state["feature_comparison"],
            use_container_width=True,
            hide_index=True,
        )
