import json
from pathlib import Path

import pandas as pd

from credit_score import config
from credit_score.arff_io import read_arff
from credit_score.cli import main


def _write_sample_train(tmp_path: Path) -> Path:
    raw = pd.read_csv(config.TRAIN_PATH, low_memory=False).head(400)
    path = tmp_path / "train.csv"
    raw.to_csv(path, index=False)
    return path


def test_cli_pipeline_writes_three_arffs_results_and_manifest(tmp_path):
    train = _write_sample_train(tmp_path)
    out = tmp_path / "artifacts"
    exit_code = main(
        [
            "pipeline",
            "--train",
            str(train),
            "--out",
            str(out),
            "--sample",
            "300",
            "--seed",
            "42",
        ]
    )
    assert exit_code == 0

    cleaned = read_arff(out / "cleaned" / "file_cleaned.arff")
    processed = read_arff(out / "processed" / "file_processed.arff")
    reduced = read_arff(out / "reduced" / "file_reduced.arff")
    assert config.TARGET in cleaned.columns
    assert "Credit_Mix_Ord" in processed.columns
    assert 10 <= len([c for c in reduced.columns if c != config.TARGET]) <= 15
    assert (out / "manifest.json").exists()
    assert list((out / "results").glob("*.json"))
    assert (out / "reports" / "comparison.xlsx").exists()


def test_artifacts_have_no_identifiers_or_weka_claims(tmp_path):
    train = _write_sample_train(tmp_path)
    out = tmp_path / "artifacts"
    main(["pipeline", "--train", str(train), "--out", str(out), "--sample", "300"])
    for path in (
        out / "cleaned" / "file_cleaned.arff",
        out / "processed" / "file_processed.arff",
        out / "reduced" / "file_reduced.arff",
    ):
        frame = read_arff(path)
        assert not (set(frame.columns) & set(config.ID_COLUMNS))
        assert config.TARGET in frame.columns


def test_pipeline_is_deterministic(tmp_path):
    train = _write_sample_train(tmp_path)
    out_a = tmp_path / "a"
    out_b = tmp_path / "b"
    main(["pipeline", "--train", str(train), "--out", str(out_a), "--sample", "300"])
    main(["pipeline", "--train", str(train), "--out", str(out_b), "--sample", "300"])

    for relative in (
        "cleaned/file_cleaned.arff",
        "processed/file_processed.arff",
        "reduced/file_reduced.arff",
    ):
        assert (out_a / relative).read_bytes() == (out_b / relative).read_bytes()

    def accuracies(root: Path) -> list[float]:
        values = []
        for path in sorted((root / "results").glob("*.json")):
            values.append(json.loads(path.read_text())["metrics"]["accuracy"])
        return values

    assert accuracies(out_a) == accuracies(out_b)
