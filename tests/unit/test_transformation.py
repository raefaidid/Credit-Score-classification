import numpy as np
import pandas as pd
import pytest

from credit_score.cleaning import clean_data
from credit_score.data import load_train
from credit_score.transformation import (
    construct_features,
    discretize_features,
    encode_ordinals,
    transform_data,
)


@pytest.fixture(scope="module")
def cleaned() -> pd.DataFrame:
    return clean_data(load_train().head(600))[0]


def test_construct_features_with_zero_safe_division(cleaned):
    frame = cleaned.copy()
    frame.loc[frame.index[0], "Annual_Income"] = 0
    processed = construct_features(frame)
    assert {"Debt_to_Income", "EMI_to_Income", "Total_Accounts"}.issubset(processed.columns)
    assert pd.isna(processed.loc[processed.index[0], "Debt_to_Income"])
    assert processed["Total_Accounts"].notna().all()


def test_ordinal_encoding_maps_and_replaces(cleaned):
    frame = cleaned.copy()
    frame.loc[frame.index[0], "Credit_Mix"] = pd.NA
    frame.loc[frame.index[1], "Payment_of_Min_Amount"] = pd.NA
    encoded = encode_ordinals(frame)
    assert "Credit_Mix" not in encoded.columns
    assert "Payment_of_Min_Amount" not in encoded.columns
    assert set(encoded["Credit_Mix_Ord"].dropna().unique()).issubset({0.0, 1.0, 2.0})
    assert set(encoded["Payment_of_Min_Amount_Ord"].dropna().unique()).issubset({0.0, 1.0})
    assert encoded["Credit_Mix_Ord"].notna().all()
    assert encoded["Payment_of_Min_Amount_Ord"].notna().all()


def test_discretisation_is_report_only(cleaned):
    discretized = discretize_features(cleaned)
    assert {"Age_Band", "Credit_History_Band"}.issubset(discretized.columns)
    assert "Age" in discretized.columns
    assert "Credit_History_Months" in discretized.columns
    assert discretized["Age_Band"].nunique() <= 4
    assert discretized["Credit_History_Band"].nunique() <= 3


def test_transform_data_returns_log_without_scaling(cleaned):
    processed, log = transform_data(cleaned)
    assert {"Debt_to_Income", "EMI_to_Income", "Total_Accounts"}.issubset(processed.columns)
    assert {"Age_Band", "Credit_History_Band"}.issubset(processed.columns)
    assert "Credit_Mix_Ord" in processed.columns
    assert not any(column.endswith("_scaled") for column in processed.columns)
    assert {"Attribute", "Operation", "Weka equivalent", "Options", "Summary"}.issubset(
        log.columns
    )
    assert (log["Operation"] == "Normalisation reviewed").any()
    assert np.isfinite(processed["Annual_Income"]).all()
