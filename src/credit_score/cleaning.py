"""A2 cleaning: identifiers, sentinels, domain rules, imputation and outliers."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from pandas.api.types import is_numeric_dtype

from credit_score import config
from credit_score.data import coerce_numeric, parse_credit_history_age, parse_sentinels


@dataclass(frozen=True)
class CleaningReport:
    rows_in: int
    rows_out: int
    dropped_columns: tuple[str, ...]
    missing_replaced: int
    duplicate_rows_removed: int
    rule_violations: dict[str, int]
    winsorized: dict[str, int]


def clean_data(frame: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Clean a raw training frame without mutating the caller's frame."""
    cleaned = frame.copy()
    rows_in = len(cleaned)

    dropped = tuple(column for column in config.ID_COLUMNS if column in cleaned.columns)
    cleaned = cleaned.drop(columns=list(dropped))

    cleaned = parse_sentinels(cleaned)
    if config.CREDIT_HISTORY_COLUMN in cleaned.columns:
        cleaned[config.CREDIT_HISTORY_MONTHS] = cleaned[config.CREDIT_HISTORY_COLUMN].map(
            parse_credit_history_age
        )
    cleaned = coerce_numeric(cleaned, config.NUMERIC_COLUMNS + [config.CREDIT_HISTORY_MONTHS])

    before_duplicates = len(cleaned)
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    duplicates = before_duplicates - len(cleaned)

    violations: dict[str, int] = {}
    for column, (lower, upper) in config.DOMAIN_RULES.items():
        if column not in cleaned.columns:
            continue
        series = pd.to_numeric(cleaned[column], errors="coerce")
        invalid = (series < lower) | (series > upper)
        count = int(invalid.sum())
        if count:
            cleaned.loc[invalid, column] = pd.NA
            violations[column] = count

    missing_before = int(cleaned.isna().sum().sum())
    for column in cleaned.columns:
        if column == config.TARGET or not cleaned[column].isna().any():
            continue
        if is_numeric_dtype(cleaned[column]):
            fill = cleaned[column].mean()
        else:
            modes = cleaned[column].mode(dropna=True)
            fill = modes.iloc[0] if not modes.empty else "Unknown"
        cleaned[column] = cleaned[column].fillna(fill)
    missing_replaced = missing_before - int(cleaned.isna().sum().sum())

    winsorized: dict[str, int] = {}
    for column in config.WINSOR_COLUMNS:
        if column not in cleaned.columns:
            continue
        series = pd.to_numeric(cleaned[column], errors="coerce")
        lower, upper = series.quantile([0.01, 0.99])
        clipped = int(((series < lower) | (series > upper)).sum())
        if clipped:
            cleaned[column] = series.clip(lower, upper)
            winsorized[column] = clipped

    cleaned = cleaned[cleaned[config.TARGET].notna()].reset_index(drop=True)

    report = CleaningReport(
        rows_in=rows_in,
        rows_out=len(cleaned),
        dropped_columns=dropped,
        missing_replaced=missing_replaced,
        duplicate_rows_removed=duplicates,
        rule_violations=violations,
        winsorized=winsorized,
    )
    return cleaned, report


def decision_log(report: CleaningReport) -> pd.DataFrame:
    """Human-readable record of every cleaning decision."""
    rows: list[dict[str, object]] = []
    if report.dropped_columns:
        rows.append(
            {
                "Issue": "Identifier columns",
                "Treatment": "Removed: " + ", ".join(report.dropped_columns),
                "Weka equivalent": config.WEKA_LABELS["remove"],
                "Count": len(report.dropped_columns),
                "Reason": "Identifiers must not become model features.",
            }
        )
    if report.missing_replaced:
        rows.append(
            {
                "Issue": "Missing values",
                "Treatment": "Mean for numeric, mode for nominal",
                "Weka equivalent": config.WEKA_LABELS["replace_missing"],
                "Count": report.missing_replaced,
                "Reason": "Matches WEKA ReplaceMissingValues semantics.",
            }
        )
    if report.duplicate_rows_removed:
        rows.append(
            {
                "Issue": "Duplicate rows",
                "Treatment": "Removed exact duplicates",
                "Weka equivalent": "RemoveDuplicates",
                "Count": report.duplicate_rows_removed,
                "Reason": "Duplicates duplicate evidence and bias evaluation.",
            }
        )
    for column, count in report.rule_violations.items():
        rows.append(
            {
                "Issue": f"Impossible value: {column}",
                "Treatment": "Set outside-range values to missing, then impute",
                "Weka equivalent": "NumericCleaner (custom)",
                "Count": count,
                "Reason": "Values outside the documented domain are noise.",
            }
        )
    for column, count in report.winsorized.items():
        rows.append(
            {
                "Issue": f"Outlier: {column}",
                "Treatment": "Winsorised at the 1st/99th percentile",
                "Weka equivalent": "Custom IQR/percentile step",
                "Count": count,
                "Reason": "Limits extreme values without deleting rows.",
            }
        )
    return pd.DataFrame(rows)
