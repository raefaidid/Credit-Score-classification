"""Accuracy-first evaluation reports and comparison tables."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.metrics import confusion_matrix

from credit_score import config
from credit_score.artifacts import save_result
from credit_score.modeling import RunResult


def _safe_ratio(numerator: float, denominator: float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def compute_metrics(result: RunResult) -> dict:
    labels = list(result.classes)
    matrix = confusion_matrix(result.y_true, result.y_pred, labels=labels)
    total = int(matrix.sum())
    correct = int(matrix.trace())
    per_class: list[dict[str, object]] = []
    for index, label in enumerate(labels):
        true_positive = int(matrix[index, index])
        false_negative = int(matrix[index, :].sum()) - true_positive
        false_positive = int(matrix[:, index].sum()) - true_positive
        true_negative = total - true_positive - false_negative - false_positive
        precision = _safe_ratio(true_positive, true_positive + false_positive)
        recall = _safe_ratio(true_positive, true_positive + false_negative)
        f_measure = _safe_ratio(2 * precision * recall, precision + recall)
        per_class.append(
            {
                "Class": label,
                "Precision": round(precision, 4),
                "Recall": round(recall, 4),
                "F-Measure": round(f_measure, 4),
                "Sensitivity": round(recall, 4),
                "Specificity": round(_safe_ratio(true_negative, true_negative + false_positive), 4),
                "Support": true_positive + false_negative,
            }
        )
    return {
        "accuracy": round(_safe_ratio(correct, total), 4),
        "error_rate": round(1 - _safe_ratio(correct, total), 4),
        "confusion_matrix": matrix.tolist(),
        "classes": labels,
        "per_class": per_class,
        "n": total,
    }


def weka_report(result: RunResult) -> dict:
    metrics = compute_metrics(result)
    correct = sum(
        metrics["confusion_matrix"][index][index] for index in range(len(metrics["classes"]))
    )
    return {
        "run_information": {
            "scheme": "J48-equivalent (entropy, min_samples_leaf=2)",
            "relation": f"{result.dataset} / {result.feature_set}",
            "instances": metrics["n"],
            "attributes": len(result.features) + 1,
            "test_mode": result.protocol,
            "seed": config.SEED,
        },
        "summary": {
            "correct": correct,
            "incorrect": metrics["n"] - correct,
            "accuracy": metrics["accuracy"],
            "error_rate": metrics["error_rate"],
        },
        "detailed_accuracy": metrics["per_class"],
        "confusion_matrix": metrics["confusion_matrix"],
        "classes": metrics["classes"],
    }


def result_to_record(result: RunResult) -> dict:
    return {
        "protocol": result.protocol,
        "dataset": result.dataset,
        "feature_set": result.feature_set,
        "features": list(result.features),
        "classes": list(result.classes),
        "metrics": compute_metrics(result),
        "report": weka_report(result),
    }


def save_run_result(result: RunResult, path: Path | str) -> Path:
    return save_result(result.protocol, result_to_record(result), path)


def comparison_rows(results: list[RunResult]) -> pd.DataFrame:
    rows = [
        {
            "Dataset": result.dataset,
            "Feature set": result.feature_set,
            "Protocol": result.protocol,
            "Accuracy": compute_metrics(result)["accuracy"],
            "Error rate": compute_metrics(result)["error_rate"],
        }
        for result in results
    ]
    return pd.DataFrame(rows)


def records_to_table(records: list[dict]) -> pd.DataFrame:
    rows = [
        {
            "Dataset": record["dataset"],
            "Feature set": record["feature_set"],
            "Protocol": record["protocol"],
            "Accuracy": record["metrics"]["accuracy"],
            "Error rate": record["metrics"]["error_rate"],
        }
        for record in records
    ]
    return pd.DataFrame(rows)


def delta_table(records: list[dict]) -> pd.DataFrame:
    table = records_to_table(records)
    processed = table[table["Dataset"] == "processed"]
    reduced = table[table["Dataset"] == "reduced"]
    merged = reduced.merge(
        processed,
        on=["Feature set", "Protocol"],
        suffixes=("_reduced", "_processed"),
    )
    rows = []
    for _, row in merged.iterrows():
        rows.append(
            {
                "Metric": "Accuracy",
                "Processed": row["Accuracy_processed"],
                "Reduced": row["Accuracy_reduced"],
                "Delta": round(row["Accuracy_reduced"] - row["Accuracy_processed"], 4),
            }
        )
        rows.append(
            {
                "Metric": "Error rate",
                "Processed": row["Error rate_processed"],
                "Reduced": row["Error rate_reduced"],
                "Delta": round(row["Error rate_reduced"] - row["Error rate_processed"], 4),
            }
        )
    return pd.DataFrame(rows)


def discussion_bullets(records: list[dict]) -> list[str]:
    table = records_to_table(records)
    if table.empty:
        return []
    best = table.sort_values("Accuracy", ascending=False).iloc[0]
    bullets = [
        f"Best accuracy: {best['Accuracy']:.2%} for {best['Feature set']} "
        f"({best['Protocol']})."
    ]
    deltas = delta_table(records)
    accuracy = deltas[deltas["Metric"] == "Accuracy"]
    if not accuracy.empty:
        row = accuracy.iloc[0]
        bullets.append(
            f"Reduced vs processed accuracy: {row['Processed']:.2%} → "
            f"{row['Reduced']:.2%} (delta {row['Delta']:+.4f})."
        )
    return bullets


def write_comparison_xlsx(path: Path | str, table: pd.DataFrame) -> Path:
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, Reference

    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Comparison"
    worksheet.append(list(table.columns))
    for row in table.itertuples(index=False, name=None):
        worksheet.append(list(row))

    chart = BarChart()
    chart.title = "Accuracy by dataset and feature set"
    chart.y_axis.title = "Accuracy"
    chart.x_axis.title = "Feature set"
    data = Reference(worksheet, min_col=4, min_row=1, max_row=worksheet.max_row)
    categories = Reference(worksheet, min_col=2, min_row=2, max_row=worksheet.max_row)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(categories)
    worksheet.add_chart(chart, "H2")
    workbook.save(destination)
    return destination


def load_result_records(results_dir: Path | str) -> list[dict]:
    from credit_score.artifacts import load_result

    return [load_result(path) for path in sorted(Path(results_dir).glob("*.json"))]
