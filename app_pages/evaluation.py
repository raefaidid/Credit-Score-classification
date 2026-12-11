"""Evaluation page: feature sets, processed vs reduced and Excel export."""

from __future__ import annotations

import streamlit as st

from credit_score import config, plots
from credit_score.evaluation import (
    delta_table,
    discussion_bullets,
    load_result_records,
    records_to_table,
    write_comparison_xlsx,
)


def _best_record(records: list[dict], dataset: str) -> dict | None:
    candidates = [record for record in records if record["dataset"] == dataset]
    if not candidates:
        return None
    return max(candidates, key=lambda record: record["metrics"]["accuracy"])


def render() -> None:
    st.title("Evaluation")
    st.caption("CRISP-DM Phase 5 of 6 · B.6")

    records = load_result_records(config.RESULTS_DIR)
    if not records:
        st.info("Run a J48 protocol and the feature-set comparison first.")
        return

    table = records_to_table(records)

    st.markdown("### Processed vs reduced")
    st.plotly_chart(plots.comparison_chart(table), use_container_width=True, key="comparison_chart")
    st.dataframe(table, use_container_width=True, hide_index=True)

    deltas = delta_table(records)
    if not deltas.empty:
        st.markdown("### Delta table (reduced − processed)")
        st.dataframe(deltas, use_container_width=True, hide_index=True)

    bullets = discussion_bullets(records)
    if bullets:
        st.markdown("### What the numbers say")
        for bullet in bullets:
            st.write(f"- {bullet}")

    st.markdown("### Confusion matrices")
    columns = st.columns(2)
    for column, dataset in zip(columns, ("processed", "reduced"), strict=False):
        record = _best_record(records, dataset)
        with column:
            st.markdown(f"**{dataset.title()}**")
            if record is None:
                st.info("No result yet.")
                continue
            st.plotly_chart(
                plots.confusion_matrix_chart(
                    record["report"]["confusion_matrix"],
                    tuple(record["report"]["classes"]),
                ),
                use_container_width=True,
                key=f"confusion_{dataset}",
            )

    st.warning(
        "Limitations: random splits may share customers across folds, and "
        "information-gain ranking was fitted once on the full labelled set. "
        "Grouped CV and fold-wise preprocessing are outside V1."
    )

    write_comparison_xlsx(config.COMPARISON_PATH, table)
    st.download_button(
        "Download comparison.xlsx",
        data=config.COMPARISON_PATH.read_bytes(),
        file_name="comparison.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
