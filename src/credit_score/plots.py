"""Reusable Plotly figures for the CRISP-DM pages."""

from __future__ import annotations

import io

import matplotlib
import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure
from sklearn.tree import DecisionTreeClassifier, plot_tree

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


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


def tree_png(
    model: DecisionTreeClassifier,
    feature_names: list[str],
    class_names: list[str],
    *,
    max_depth: int = 3,
) -> bytes:
    """Render a bounded-depth J48-equivalent tree for screenshots."""
    figure, axis = plt.subplots(figsize=(18, 9))
    plot_tree(
        model,
        feature_names=feature_names,
        class_names=list(class_names),
        filled=True,
        rounded=True,
        fontsize=7,
        max_depth=max_depth,
        ax=axis,
    )
    figure.text(0.99, 0.01, "GROUP_4", ha="right", va="bottom", fontsize=7, alpha=0.45)
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=170, bbox_inches="tight")
    plt.close(figure)
    return buffer.getvalue()


def comparison_chart(table: pd.DataFrame) -> Figure:
    figure = px.bar(
        table,
        x="Feature set",
        y="Accuracy",
        color="Dataset",
        barmode="group",
        text="Accuracy",
        title="Processed vs reduced accuracy",
        color_discrete_sequence=["#0f766e", "#b45309"],
    )
    figure.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    return figure
