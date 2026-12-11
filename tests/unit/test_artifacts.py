from pathlib import Path

import pandas as pd

from credit_score.artifacts import (
    data_hash,
    load_manifest,
    load_result,
    record_artifact,
    save_result,
)


def test_manifest_records_artifact(tmp_path: Path):
    artifact = tmp_path / "file.arff"
    artifact.write_text("content")
    manifest_path = tmp_path / "manifest.json"
    record_artifact(
        "cleaning",
        artifact,
        {"seed": 42},
        seed=42,
        rows=10,
        columns=5,
        manifest_path=manifest_path,
    )
    manifest = load_manifest(manifest_path)
    assert manifest["artifacts"][0]["stage"] == "cleaning"
    assert manifest["artifacts"][0]["rows"] == 10
    assert manifest["artifacts"][0]["path"].endswith("file.arff")


def test_data_hash_is_stable_and_row_sensitive():
    first = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    second = first.copy()
    third = pd.DataFrame({"a": [1, 3], "b": ["x", "y"]})
    assert data_hash(first) == data_hash(second)
    assert data_hash(first) != data_hash(third)


def test_result_round_trip(tmp_path: Path):
    path = tmp_path / "result.json"
    payload = {"accuracy": 0.9, "confusion_matrix": [[1, 2], [3, 4]]}
    save_result("run-1", payload, path)
    assert load_result(path) == payload
