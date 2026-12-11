import json

from streamlit.testing.v1 import AppTest


def _page():
    from app_pages import evaluation

    evaluation.render()


def test_evaluation_page_renders_and_exports(monkeypatch, tmp_path):
    from credit_score import config

    results_dir = tmp_path / "results"
    results_dir.mkdir()
    records = [
        {
            "protocol": "cv10",
            "dataset": "processed",
            "feature_set": "infogain",
            "features": ["Age"],
            "classes": ["Good", "Poor", "Standard"],
            "metrics": {
                "accuracy": 0.8,
                "error_rate": 0.2,
                "confusion_matrix": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                "per_class": [],
                "n": 3,
            },
            "report": {
                "run_information": {},
                "summary": {"correct": 3, "incorrect": 0, "accuracy": 0.8, "error_rate": 0.2},
                "detailed_accuracy": [],
                "confusion_matrix": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                "classes": ["Good", "Poor", "Standard"],
            },
        },
        {
            "protocol": "cv10",
            "dataset": "reduced",
            "feature_set": "infogain",
            "features": ["Age"],
            "classes": ["Good", "Poor", "Standard"],
            "metrics": {
                "accuracy": 0.7,
                "error_rate": 0.3,
                "confusion_matrix": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                "per_class": [],
                "n": 3,
            },
            "report": {
                "run_information": {},
                "summary": {"correct": 2, "incorrect": 1, "accuracy": 0.7, "error_rate": 0.3},
                "detailed_accuracy": [],
                "confusion_matrix": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                "classes": ["Good", "Poor", "Standard"],
            },
        },
    ]
    for index, record in enumerate(records):
        (results_dir / f"result_{index}.json").write_text(json.dumps(record))

    monkeypatch.setattr(config, "RESULTS_DIR", results_dir)
    monkeypatch.setattr(config, "COMPARISON_PATH", tmp_path / "comparison.xlsx")

    at = AppTest.from_function(_page, default_timeout=120)
    at.run()
    assert not at.exception
    assert (tmp_path / "comparison.xlsx").exists()

    titles = " ".join(item.value for item in at.title)
    markdown = " ".join(item.value for item in at.markdown)
    assert "Evaluation" in titles
    assert "Processed vs reduced" in markdown
