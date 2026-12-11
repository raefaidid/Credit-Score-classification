"""Streamlit entry point for the Credit Score CRISP-DM Explorer."""

from __future__ import annotations

import streamlit as st

from app_pages import (
    business_understanding,
    data_preparation,
    data_understanding,
    deployment,
    evaluation,
    modeling,
)
from credit_score import screenshots

st.set_page_config(
    page_title="Credit Score CRISP-DM Explorer",
    page_icon="💳",
    layout="wide",
)

screenshots.apply_page_chrome()
screenshots.render_sidebar()

page = st.navigation(
    [
        st.Page(
            business_understanding.render,
            title="Business Understanding",
            icon="💡",
            url_path="business-understanding",
        ),
        st.Page(
            data_understanding.render,
            title="Data Understanding",
            icon="🔍",
            url_path="data-understanding",
        ),
        st.Page(
            data_preparation.render,
            title="Data Preparation",
            icon="🧹",
            url_path="data-preparation",
        ),
        st.Page(
            modeling.render,
            title="Modeling",
            icon="🌳",
            url_path="modeling",
        ),
        st.Page(
            evaluation.render,
            title="Evaluation",
            icon="📊",
            url_path="evaluation",
        ),
        st.Page(
            deployment.render,
            title="Deployment",
            icon="🚀",
            url_path="deployment",
        ),
    ]
)
page.run()
