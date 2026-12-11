"""Data Understanding page: WEKA Preprocess-style profiles and evidence."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from credit_score import config, plots
from credit_score.data import (
    attribute_overview,
    class_distribution,
    customer_row_counts,
    load_train,
    missing_profile,
    noise_summary,
    profile_nominal,
    profile_numeric,
    sample_frame,
)
from credit_score.preview import render_table_png


@st.cache_data(show_spinner=False)
def _load(sample_n: int | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    frame = load_train()
    raw = pd.read_csv(config.TRAIN_PATH, low_memory=False)
    if sample_n:
        frame = sample_frame(frame, sample_n)
        raw = raw.sample(n=min(sample_n, len(raw)), random_state=config.SEED)
    return frame, raw


def _panel(title: str):
    st.markdown(f"### {title}")
    return st.container(border=True)


def render() -> None:
    st.title("Data Understanding")
    st.caption("CRISP-DM Phase 2 of 6 · A1, A2.1 and A2.2")

    default_sample = config.sample_rows()
    quick = bool(st.session_state.get("quick_preview", False))
    sample_n = default_sample or (20_000 if quick else None)
    frame, raw = _load(sample_n)

    with _panel("Current relation"):
        columns = st.columns(4)
        columns[0].metric("Instances", f"{len(frame):,}")
        columns[1].metric("Attributes", f"{len(frame.columns) - 1}")
        columns[2].metric("Class", config.TARGET)
        columns[3].metric("Missing cells", f"{int(frame.isna().sum().sum()):,}")
        if sample_n:
            st.caption(f"Quick preview: {sample_n:,} stratified rows")

    with _panel("Attribute profile"):
        st.dataframe(attribute_overview(frame), use_container_width=True, hide_index=True)

    with _panel("Numeric profile (A2.1)"):
        numeric = profile_numeric(frame)
        st.dataframe(numeric, use_container_width=True, hide_index=True)

    with _panel("Nominal profile (A2.2)"):
        nominal = profile_nominal(frame)
        st.dataframe(nominal, use_container_width=True, hide_index=True)

    with _panel("Missing values: true nulls vs sentinels"):
        st.dataframe(missing_profile(raw), use_container_width=True, hide_index=True)

    with _panel("Noise and outliers (A2.4, A2.5)"):
        noise = noise_summary(frame)
        st.dataframe(noise, use_container_width=True, hide_index=True)
        duplicates = int(raw.duplicated().sum())
        st.write(f"Exact duplicate rows: **{duplicates:,}**")
        chart_columns = st.columns(2)
        with chart_columns[0]:
            st.plotly_chart(plots.histogram(frame, "Age"), use_container_width=True)
        with chart_columns[1]:
            st.plotly_chart(plots.boxplot(frame, "Interest_Rate"), use_container_width=True)

    with _panel("Class distribution"):
        distribution = class_distribution(frame)
        st.plotly_chart(plots.class_distribution_chart(distribution), use_container_width=True)
        st.dataframe(distribution, use_container_width=True, hide_index=True)

    with _panel("Customers and monthly records"):
        counts = customer_row_counts(frame)
        st.write(f"Customers: **{len(counts):,}**")
        st.write(f"Rows per customer: **{counts.min()}–{counts.max()}**")
        rows_per_customer = (
            counts.value_counts().sort_index().rename_axis("rows").reset_index(name="customers")
        )
        st.bar_chart(rows_per_customer, x="rows", y="customers")

    with _panel("Raw data preview — first 20 rows, all columns"):
        preview = frame.head(20)
        st.dataframe(preview, use_container_width=True, hide_index=True)
        png = render_table_png(preview, "Raw data — first 20 rows, all columns")
        st.image(png, caption="Screenshot-ready preview (all columns)")
        st.download_button(
            "Download 20-row PNG",
            data=png,
            file_name="data_understanding_first_20.png",
            mime="image/png",
        )
