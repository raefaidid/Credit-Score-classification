"""Read-only data loading, sentinel parsing and WEKA-style profiling."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
from pandas.api.types import is_numeric_dtype

from credit_score import config

_AGE_PATTERN = re.compile(r"(\d+)\s*Years?\s*and\s*(\d+)\s*Months?", re.IGNORECASE)


def parse_credit_history_age(value: object) -> int | None:
    """Convert '22 Years and 1 Months' to 265 months."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    text = str(value).strip()
    if not text or text.upper() in {"NA", "_", "_______"}:
        return None
    match = _AGE_PATTERN.search(text)
    if not match:
        return None
    years, months = (int(part) for part in match.groups())
    return years * 12 + months


def parse_sentinels(frame: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    """Replace blanks, NA, _, and _______ with real nulls."""
    cleaned = frame.copy()
    targets = columns if columns is not None else list(cleaned.columns)
    for column in targets:
        if column not in cleaned.columns:
            continue
        values = cleaned[column].astype("string").str.strip()
        cleaned[column] = values.mask(values.isin(config.SENTINELS), pd.NA)
    return cleaned


def coerce_numeric(frame: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    coerced = frame.copy()
    targets = columns if columns is not None else config.NUMERIC_COLUMNS
    for column in targets:
        if column in coerced.columns:
            coerced[column] = pd.to_numeric(coerced[column], errors="coerce").astype("float64")
    return coerced


def load_frame(path: Path | str, labelled: bool = True) -> pd.DataFrame:
    """Load a CSV without mutating it and add parsed credit-history months."""
    frame = pd.read_csv(path, low_memory=False)
    frame = parse_sentinels(frame)
    if config.CREDIT_HISTORY_COLUMN in frame.columns:
        frame[config.CREDIT_HISTORY_MONTHS] = frame[config.CREDIT_HISTORY_COLUMN].map(
            parse_credit_history_age
        )
    frame = coerce_numeric(frame)
    if labelled and config.TARGET not in frame.columns:
        raise ValueError(f"Expected target column {config.TARGET!r} in {path}")
    return frame


def load_train() -> pd.DataFrame:
    return load_frame(config.TRAIN_PATH, labelled=True)


def load_test() -> pd.DataFrame:
    return load_frame(config.TEST_PATH, labelled=False)


def attribute_overview(frame: pd.DataFrame) -> pd.DataFrame:
    """WEKA Preprocess-style attribute list (28 source attributes)."""
    rows: list[dict[str, object]] = []
    displayed = [column for column in frame.columns if column != config.CREDIT_HISTORY_MONTHS]
    for index, column in enumerate(displayed, start=1):
        series = frame[column]
        counts = series.dropna().value_counts()
        rows.append(
            {
                "No": index,
                "Name": column,
                "Type": "numeric" if is_numeric_dtype(series) else "nominal",
                "Missing": int(series.isna().sum()),
                "MissingPct": round(float(series.isna().mean() * 100), 2),
                "Distinct": int(series.nunique(dropna=True)),
                "Unique": int((counts == 1).sum()),
            }
        )
    return pd.DataFrame(rows)


def profile_numeric(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    columns = [*config.NUMERIC_COLUMNS, config.CREDIT_HISTORY_MONTHS]
    for column in columns:
        if column not in frame.columns:
            continue
        series = pd.to_numeric(frame[column], errors="coerce")
        rows.append(
            {
                "Attribute": column,
                "Count": int(series.notna().sum()),
                "Mean": series.mean(),
                "Min": series.min(),
                "Max": series.max(),
                "Std": series.std(),
                "Missing": int(series.isna().sum()),
            }
        )
    return pd.DataFrame(rows)


def profile_nominal(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for column in config.NOMINAL_COLUMNS:
        if column not in frame.columns:
            continue
        counts = frame[column].value_counts(dropna=False)
        for value, count in counts.items():
            rows.append(
                {
                    "Attribute": column,
                    "Value": "(missing)" if pd.isna(value) else str(value),
                    "Count": int(count),
                }
            )
    return pd.DataFrame(rows)


def missing_profile(raw: pd.DataFrame) -> pd.DataFrame:
    """Separate true nulls from WEKA-style sentinel strings in raw data."""
    rows: list[dict[str, object]] = []
    for column in raw.columns:
        series = raw[column]
        if is_numeric_dtype(series):
            true_null = int(series.isna().sum())
            sentinel = 0
        else:
            text = series.astype("string").str.strip()
            sentinel = int(text.isin(config.SENTINELS).sum())
            true_null = int(series.isna().sum())
        rows.append(
            {
                "Attribute": column,
                "TrueMissing": true_null,
                "Sentinel": sentinel,
                "Total": true_null + sentinel,
                "Percent": round((true_null + sentinel) / max(len(raw), 1) * 100, 2),
            }
        )
    return pd.DataFrame(rows)


def noise_summary(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for column, (lower, upper) in config.DOMAIN_RULES.items():
        if column not in frame.columns:
            continue
        series = pd.to_numeric(frame[column], errors="coerce")
        violations = int(((series < lower) | (series > upper)).sum())
        if violations:
            rows.append(
                {
                    "Attribute": column,
                    "Valid range": f"{lower:g} to {upper:g}",
                    "Violations": violations,
                }
            )
    return pd.DataFrame(rows)


def class_distribution(frame: pd.DataFrame) -> pd.DataFrame:
    counts = frame[config.TARGET].value_counts().reindex(config.CLASS_ORDER).fillna(0)
    total = counts.sum()
    return pd.DataFrame(
        {
            "Class": counts.index,
            "Count": counts.astype(int).to_numpy(),
            "Proportion": (counts / total).to_numpy(),
        }
    )


def customer_row_counts(frame: pd.DataFrame) -> pd.Series:
    if "Customer_ID" not in frame.columns:
        return pd.Series(dtype="int64")
    return frame["Customer_ID"].value_counts()


def sample_frame(frame: pd.DataFrame, size: int, seed: int = config.SEED) -> pd.DataFrame:
    """Stratified sample used for the quick-preview toggle and AppTest."""
    if size >= len(frame) or config.TARGET not in frame.columns:
        return frame.sample(n=min(size, len(frame)), random_state=seed)
    fractions = frame[config.TARGET].value_counts(normalize=True)
    parts = []
    for label, fraction in fractions.items():
        group = frame[frame[config.TARGET] == label]
        n = max(1, round(size * fraction))
        parts.append(group.sample(n=min(n, len(group)), random_state=seed))
    return pd.concat(parts).sample(frac=1.0, random_state=seed).reset_index(drop=True)
