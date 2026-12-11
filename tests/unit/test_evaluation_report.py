from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from credit_score.evaluation import (
    delta_table,
    discussion_bullets,
    records_to_table,
    write_comparison_xlsx,
)


def _records():
    return [
        {
            "dataset": "processed",
            "feature_set": "all",
            "protocol": "cv10",
            "metrics": {"accuracy": 0.80, "error_rate": 0.20},
        },
        {
            "dataset": "processed",
            "feature_set": "domain",
            "protocol": "cv10",
            "metrics": {"accuracy": 0.78, "error_rate": 0.22},
        },
        {
            "dataset": "processed",
            "feature_set": "infogain",
            "protocol": "cv10",
            "metrics": {"accuracy": 0.82, "error_rate": 0.18},
        },
        {
            "dataset": "reduced",
            "feature_set": "infogain",
            "protocol": "cv10",
            "metrics": {"accuracy": 0.81, "error_rate": 0.19},
        },
    ]


def test_records_to_table():
    table = records_to_table(_records())
    assert set(table.columns) == {"Dataset", "Feature set", "Protocol", "Accuracy", "Error rate"}
    assert len(table) == 4


def test_delta_table_reports_accuracy_change():
    delta = delta_table(_records())
    assert {"Metric", "Processed", "Reduced", "Delta"}.issubset(delta.columns)
    accuracy_row = delta[delta["Metric"] == "Accuracy"].iloc[0]
    assert accuracy_row["Processed"] == 0.82
    assert accuracy_row["Reduced"] == 0.81
    assert accuracy_row["Delta"] == -0.01


def test_discussion_bullets_cite_numbers():
    bullets = discussion_bullets(_records())
    assert bullets
    assert any("infogain" in bullet for bullet in bullets)
    assert any("81.00%" in bullet or "82.00%" in bullet for bullet in bullets)


def test_comparison_workbook_has_chart(tmp_path: Path):
    table = records_to_table(_records())
    path = tmp_path / "comparison.xlsx"
    write_comparison_xlsx(path, table)
    assert path.exists()
    workbook = load_workbook(path)
    assert workbook["Comparison"].max_row >= 2
    assert len(workbook["Comparison"]._charts) >= 1
    assert isinstance(table, pd.DataFrame)
