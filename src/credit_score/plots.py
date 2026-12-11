"""Reusable Plotly figures for the CRISP-DM pages."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure


def class_distribution_chart(distribution: pd.DataFrame) -> Figure:
    figure = px.bar(
        distribution,
        x="Class",
        y="Count",
        color="Class",
        text="Count",
        title="Credit score distribution",
        color_discrete_sequence=["#0f766e", "#b45309", "#2563eb"],
    )
    figure.update_layout(showlegend=False, margin=dict(l=10, r=10, t=50, b=10))
    return figure


def histogram(frame: pd.DataFrame, column: str) -> Figure:
    figure = px.histogram(
        frame,
        x=column,
        nbins=40,
        title=f"Distribution of {column}",
        color_discrete_sequence=["#0f766e"],
    )
    figure.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    return figure


def boxplot(frame: pd.DataFrame, column: str) -> Figure:
    figure = px.box(
        frame,
        y=column,
        title=f"Outlier view: {column}",
        color_discrete_sequence=["#b45309"],
    )
    figure.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    return figure


def confusion_matrix_chart(matrix: list[list[int]], labels: tuple[str, ...]) -> Figure:
    figure = px.imshow(
        matrix,
        x=list(labels),
        y=list(labels),
        text_auto=True,
        color_continuous_scale="Blues",
        title="Confusion matrix",
        labels={"x": "Predicted", "y": "Actual"},
    )
    figure.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    return figure
