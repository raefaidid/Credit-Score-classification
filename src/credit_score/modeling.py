"""J48-equivalent modelling and the four syllabus protocols."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.tree import DecisionTreeClassifier

from credit_score import config


@dataclass(frozen=True)
class RunResult:
    protocol: str
    dataset: str
    feature_set: str
    features: tuple[str, ...]
    classes: tuple[str, ...]
    y_true: np.ndarray
    y_pred: np.ndarray
    y_proba: np.ndarray
    fold_ids: np.ndarray

    @property
    def accuracy(self) -> float:
        return float((self.y_true == self.y_pred).mean())


def make_j48() -> DecisionTreeClassifier:
    return DecisionTreeClassifier(
        criterion="entropy",
        min_samples_leaf=2,
        random_state=config.SEED,
    )


def _matrix(frame: pd.DataFrame, features: list[str]) -> np.ndarray:
    matrix = frame[features].astype("float64")
    return matrix.fillna(matrix.median(numeric_only=True)).to_numpy()


def _classes(y: pd.Series) -> tuple[str, ...]:
    present = set(y.dropna().astype(str))
    ordered = [label for label in config.CLASS_ORDER if label in present]
    return tuple(ordered)


def _aligned_proba(
    model: DecisionTreeClassifier,
    matrix: np.ndarray,
    classes: tuple[str, ...],
) -> np.ndarray:
    raw = model.predict_proba(matrix)
    aligned = np.zeros((len(matrix), len(classes)), dtype=float)
    positions = {label: index for index, label in enumerate(classes)}
    for source, label in enumerate(model.classes_):
        aligned[:, positions[str(label)]] = raw[:, source]
    return aligned


def run_protocol(
    frame: pd.DataFrame,
    features: list[str],
    protocol: str,
    *,
    dataset: str = "processed",
    feature_set: str = "infogain",
    seed: int = config.SEED,
) -> RunResult:
    """Run one protocol and return out-of-fold or holdout predictions."""
    if protocol not in config.PROTOCOLS:
        raise ValueError(f"Unknown protocol {protocol!r}; use {config.PROTOCOLS}")

    matrix = _matrix(frame, features)
    target = frame[config.TARGET].astype(str).to_numpy()
    classes = _classes(frame[config.TARGET])

    if protocol in config.CV_FOLDS:
        folds = config.CV_FOLDS[protocol]
        splitter = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed)
        predictions = np.empty(len(frame), dtype=object)
        probabilities = np.zeros((len(frame), len(classes)), dtype=float)
        fold_ids = np.empty(len(frame), dtype=int)
        for fold, (train_index, test_index) in enumerate(splitter.split(matrix, target)):
            model = make_j48()
            model.fit(matrix[train_index], target[train_index])
            predictions[test_index] = model.predict(matrix[test_index])
            probabilities[test_index] = _aligned_proba(model, matrix[test_index], classes)
            fold_ids[test_index] = fold
        return RunResult(
            protocol=protocol,
            dataset=dataset,
            feature_set=feature_set,
            features=tuple(features),
            classes=classes,
            y_true=target,
            y_pred=predictions.astype(str),
            y_proba=probabilities,
            fold_ids=fold_ids,
        )

    test_size = config.SPLIT_SIZES[protocol]
    train_x, test_x, train_y, test_y = train_test_split(
        matrix,
        target,
        test_size=test_size,
        random_state=seed,
        stratify=target,
    )
    model = make_j48()
    model.fit(train_x, train_y)
    predictions = model.predict(test_x)
    probabilities = _aligned_proba(model, test_x, classes)
    return RunResult(
        protocol=protocol,
        dataset=dataset,
        feature_set=feature_set,
        features=tuple(features),
        classes=classes,
        y_true=test_y,
        y_pred=predictions.astype(str),
        y_proba=probabilities,
        fold_ids=np.zeros(len(test_y), dtype=int),
    )


def run_all_protocols(
    frame: pd.DataFrame,
    features: list[str],
    *,
    dataset: str = "processed",
    feature_set: str = "infogain",
) -> list[RunResult]:
    return [
        run_protocol(
            frame,
            features,
            protocol,
            dataset=dataset,
            feature_set=feature_set,
        )
        for protocol in config.PROTOCOLS
    ]


def fit_tree(frame: pd.DataFrame, features: list[str]) -> DecisionTreeClassifier:
    model = make_j48()
    model.fit(_matrix(frame, features), frame[config.TARGET].astype(str))
    return model
