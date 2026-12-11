"""Headless pipeline for reproducible artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from credit_score import config
from credit_score.arff_io import read_arff, write_arff
from credit_score.artifacts import record_artifact
from credit_score.cleaning import clean_data
from credit_score.data import load_frame, sample_frame
from credit_score.evaluation import (
    records_to_table,
    result_to_record,
    write_comparison_xlsx,
)
from credit_score.modeling import run_protocol
from credit_score.reduction import feature_columns, reduce_data, select_features
from credit_score.transformation import transform_data


def _paths(out: Path) -> dict[str, Path]:
    return {
        "cleaned": out / "cleaned" / "file_cleaned.arff",
        "processed": out / "processed" / "file_processed.arff",
        "reduced": out / "reduced" / "file_reduced.arff",
        "results": out / "results",
        "reports": out / "reports",
    }


def _prepare(out: Path) -> dict[str, Path]:
    paths = _paths(out)
    for key in ("cleaned", "processed", "reduced"):
        paths[key].parent.mkdir(parents=True, exist_ok=True)
    paths["results"].mkdir(parents=True, exist_ok=True)
    paths["reports"].mkdir(parents=True, exist_ok=True)
    return paths


def clean_stage(train: Path, out: Path, sample: int | None, seed: int) -> Path:
    paths = _prepare(out)
    frame = load_frame(train, labelled=True)
    if sample:
        frame = sample_frame(frame, sample, seed=seed)
    cleaned, report = clean_data(frame)
    path = write_arff(cleaned, paths["cleaned"], "credit_score_cleaned")
    record_artifact(
        "cleaning",
        path,
        {"sample": sample, "rows_out": report.rows_out},
        seed=seed,
        rows=len(cleaned),
        columns=len(cleaned.columns),
        manifest_path=out / "manifest.json",
    )
    return path


def transform_stage(out: Path, seed: int) -> Path:
    paths = _prepare(out)
    cleaned = read_arff(paths["cleaned"])
    processed, _ = transform_data(cleaned)
    path = write_arff(processed, paths["processed"], "credit_score_processed")
    record_artifact(
        "transformation",
        path,
        {"construction": 3, "ordinal": 2, "discretisation": 2, "normalisation": "not applied"},
        seed=seed,
        rows=len(processed),
        columns=len(processed.columns),
        manifest_path=out / "manifest.json",
    )
    return path


def reduce_stage(out: Path, seed: int) -> Path:
    paths = _prepare(out)
    processed = read_arff(paths["processed"])
    reduced, selected, _ = reduce_data(processed, "infogain", k=config.INFOGAIN_TOP_K)
    path = write_arff(reduced, paths["reduced"], "credit_score_reduced")
    record_artifact(
        "reduction",
        path,
        {"feature_set": "infogain", "features": selected},
        seed=seed,
        rows=len(reduced),
        columns=len(reduced.columns),
        manifest_path=out / "manifest.json",
    )
    return path


def evaluate_stage(out: Path, seed: int) -> Path:
    paths = _prepare(out)
    processed = read_arff(paths["processed"])
    reduced = read_arff(paths["reduced"])
    records: list[dict] = []

    combinations = [
        ("processed", processed, feature_columns(processed), "all"),
        (
            "reduced",
            reduced,
            [column for column in reduced.columns if column != config.TARGET],
            "infogain",
        ),
    ]
    for dataset, frame, features, feature_set in combinations:
        for protocol in config.PROTOCOLS:
            result = run_protocol(
                frame,
                features,
                protocol,
                dataset=dataset,
                feature_set=feature_set,
            )
            record = result_to_record(result)
            records.append(record)
            (paths["results"] / f"j48_{dataset}_{feature_set}_{protocol}.json").write_text(
                json.dumps(record, indent=2, default=str),
                encoding="utf-8",
            )

    for set_name in config.FEATURE_SET_NAMES:
        features = select_features(processed, set_name)
        result = run_protocol(
            processed,
            features,
            "cv10",
            dataset="processed",
            feature_set=set_name,
        )
        record = result_to_record(result)
        records.append(record)
        (paths["results"] / f"j48_processed_{set_name}_cv10.json").write_text(
            json.dumps(record, indent=2, default=str),
            encoding="utf-8",
        )

    comparison = write_comparison_xlsx(
        paths["reports"] / "comparison.xlsx",
        records_to_table(records),
    )
    record_artifact(
        "evaluation",
        comparison,
        {"protocols": list(config.PROTOCOLS), "feature_sets": list(config.FEATURE_SET_NAMES)},
        seed=seed,
        rows=len(records),
        columns=5,
        manifest_path=out / "manifest.json",
    )
    return comparison


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--train", type=Path, default=config.TRAIN_PATH)
    parser.add_argument("--out", type=Path, default=config.ARTIFACTS_DIR)
    parser.add_argument("--sample", type=int, default=None)
    parser.add_argument("--seed", type=int, default=config.SEED)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Credit Score CRISP-DM pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)

    pipeline = subparsers.add_parser("pipeline", help="Run all stages")
    _add_common(pipeline)
    pipeline.add_argument(
        "--stage",
        choices=("all", "clean", "transform", "reduce", "evaluate"),
        default="all",
    )

    for name in ("clean", "transform", "reduce", "evaluate"):
        child = subparsers.add_parser(name, help=f"Run only the {name} stage")
        _add_common(child)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    out = Path(args.out)
    stage = getattr(args, "stage", args.command)
    if stage in ("all", "clean"):
        clean_stage(args.train, out, args.sample, args.seed)
    if stage in ("all", "transform"):
        transform_stage(out, args.seed)
    if stage in ("all", "reduce"):
        reduce_stage(out, args.seed)
    if stage in ("all", "evaluate"):
        evaluate_stage(out, args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
