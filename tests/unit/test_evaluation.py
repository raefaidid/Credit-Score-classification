import numpy as np
import pandas as pd

from credit_score.evaluation import (
    comparison_rows,
    compute_metrics,
    result_to_record,
    weka_report,
)
from credit_score.modeling import RunResult


def _result(y_true, y_pred, protocol="cv10", dataset="processed", feature_set="infogain"):
    return RunResult(
        protocol=protocol,
        dataset=dataset,
        feature_set=feature_set,
        features=("Age", "Interest_Rate"),
        classes=("Good", "Poor", "Standard"),
        y_true=np.array(y_true),
        y_pred=np.array(y_pred),
        y_proba=np.zeros((len(y_true), 3)),
        fold_ids=np.zeros(len(y_true), dtype=int),
    )


def test_compute_metrics_hand_computed():
    result = _result(
        ["Good", "Good", "Poor", "Standard"],
        ["Good", "Poor", "Poor", "Standard"],
    )
    metrics = compute_metrics(result)
    assert metrics["accuracy"] == 0.75
    assert metrics["error_rate"] == 0.25
    assert metrics["confusion_matrix"] == [[1, 1, 0], [0, 1, 0], [0, 0, 1]]
    per_class = {row["Class"]: row for row in metrics["per_class"]}
    assert per_class["Good"]["Precision"] == 1.0
    assert per_class["Good"]["Recall"] == 0.5
    assert per_class["Good"]["Support"] == 2
    assert per_class["Poor"]["Specificity"] == 0.6667


def test_weka_report_has_run_summary_and_confusion():
    report = weka_report(_result(["Good", "Poor"], ["Good", "Poor"]))
    assert report["run_information"]["scheme"].startswith("J48-equivalent")
    assert report["summary"]["correct"] == 2
    assert report["summary"]["incorrect"] == 0
    assert report["summary"]["accuracy"] == 1.0
    assert len(report["detailed_accuracy"]) == 3
    assert len(report["confusion_matrix"]) == 3


def test_result_record_is_json_friendly():
    record = result_to_record(_result(["Good", "Poor"], ["Good", "Poor"]))
    assert record["protocol"] == "cv10"
    assert record["metrics"]["accuracy"] == 1.0
    assert isinstance(record["features"], list)
    assert "y_true" not in record


def test_comparison_rows_cover_dataset_and_feature_sets():
    results = [
        _result(["Good", "Poor"], ["Good", "Poor"], dataset="processed", feature_set="infogain"),
        _result(["Good", "Poor"], ["Good", "Good"], dataset="reduced", feature_set="domain"),
    ]
    table = comparison_rows(results)
    assert set(table.columns) == {"Dataset", "Feature set", "Protocol", "Accuracy", "Error rate"}
    assert len(table) == 2
    assert isinstance(table, pd.DataFrame)
