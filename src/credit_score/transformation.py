"""A3 transformation: construction, ordinal encoding and discretisation."""

from __future__ import annotations

import numpy as np
import pandas as pd

from credit_score import config


def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    denominator = pd.to_numeric(denominator, errors="coerce")
    numerator = pd.to_numeric(numerator, errors="coerce")
    safe = denominator.replace(0, np.nan)
    return numerator / safe


def construct_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Add the three documented ratio/count attributes."""
    processed = frame.copy()
    processed["Debt_to_Income"] = _safe_divide(
        processed["Outstanding_Debt"], processed["Annual_Income"]
    )
    processed["EMI_to_Income"] = _safe_divide(
        processed["Total_EMI_per_month"], processed["Monthly_Inhand_Salary"]
    )
    processed["Total_Accounts"] = (
        pd.to_numeric(processed["Num_Bank_Accounts"], errors="coerce")
        + pd.to_numeric(processed["Num_Credit_Card"], errors="coerce")
    )
    return processed


def encode_ordinals(frame: pd.DataFrame) -> pd.DataFrame:
    """Map Credit_Mix and Payment_of_Min_Amount to documented ordered integers."""
    encoded = frame.copy()
    for column, mapping in config.ORDINAL_MAPS.items():
        if column not in encoded.columns:
            continue
        values = encoded[column].astype("string")
        modes = values.mode(dropna=True)
        fill = modes.iloc[0] if not modes.empty else next(iter(mapping))
        values = values.fillna(fill)
        encoded[f"{column}{config.ORDINAL_SUFFIX}"] = values.map(mapping).astype("float64")
        encoded = encoded.drop(columns=[column])
    return encoded


def discretize_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Add report-only bands; raw continuous columns remain available."""
    discretized = frame.copy()
    if "Age" in discretized.columns:
        discretized["Age_Band"] = pd.qcut(
            discretized["Age"], q=4, labels=["Q1", "Q2", "Q3", "Q4"], duplicates="drop"
        ).astype("string")
    if config.CREDIT_HISTORY_MONTHS in discretized.columns:
        discretized["Credit_History_Band"] = pd.qcut(
            discretized[config.CREDIT_HISTORY_MONTHS],
            q=3,
            labels=["Short", "Medium", "Long"],
            duplicates="drop",
        ).astype("string")
    return discretized


def transformation_log() -> pd.DataFrame:
    rows = [
        {
            "Attribute": "Debt_to_Income",
            "Operation": "Attribute construction",
            "Weka equivalent": config.WEKA_LABELS["add_expression"],
            "Options": "Outstanding_Debt / Annual_Income",
            "Summary": "Zero-safe ratio added.",
        },
        {
            "Attribute": "EMI_to_Income",
            "Operation": "Attribute construction",
            "Weka equivalent": config.WEKA_LABELS["add_expression"],
            "Options": "Total_EMI_per_month / Monthly_Inhand_Salary",
            "Summary": "Zero-safe ratio added.",
        },
        {
            "Attribute": "Total_Accounts",
            "Operation": "Attribute construction",
            "Weka equivalent": config.WEKA_LABELS["add_expression"],
            "Options": "Num_Bank_Accounts + Num_Credit_Card",
            "Summary": "Account count added.",
        },
        {
            "Attribute": "Credit_Mix_Ord",
            "Operation": "Ordinal encoding",
            "Weka equivalent": config.WEKA_LABELS["ordinal"],
            "Options": "Bad=0, Standard=1, Good=2",
            "Summary": "Original nominal column replaced.",
        },
        {
            "Attribute": "Payment_of_Min_Amount_Ord",
            "Operation": "Ordinal encoding",
            "Weka equivalent": config.WEKA_LABELS["ordinal"],
            "Options": "No=0, Yes=1; NM treated as missing",
            "Summary": "Original nominal column replaced.",
        },
        {
            "Attribute": "Age_Band",
            "Operation": "Discretisation",
            "Weka equivalent": config.WEKA_LABELS["discretize"],
            "Options": "4 equal-frequency bins",
            "Summary": "Report-only band; raw Age retained.",
        },
        {
            "Attribute": "Credit_History_Band",
            "Operation": "Discretisation",
            "Weka equivalent": config.WEKA_LABELS["discretize"],
            "Options": "3 equal-frequency bins",
            "Summary": "Report-only band; raw months retained.",
        },
        {
            "Attribute": "Normalisation",
            "Operation": "Normalisation reviewed",
            "Weka equivalent": config.WEKA_LABELS["normalize"],
            "Options": "Min-max",
            "Summary": "Not applied; J48 is invariant to monotone scaling.",
        },
    ]
    return pd.DataFrame(rows)


def transform_data(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run construction, encoding and discretisation in order."""
    processed = construct_features(frame)
    processed = encode_ordinals(processed)
    processed = discretize_features(processed)
    return processed, transformation_log()
