import pandas as pd

from credit_score import config
from credit_score.data import (
    attribute_overview,
    class_distribution,
    load_frame,
    load_train,
    parse_credit_history_age,
    parse_sentinels,
    profile_nominal,
    profile_numeric,
)


def test_parse_credit_history_age():
    assert parse_credit_history_age("22 Years and 1 Months") == 265
    assert parse_credit_history_age("0 Years and 0 Months") == 0
    assert parse_credit_history_age("NA") is None
    assert parse_credit_history_age("garbage") is None


def test_parse_sentinels_replaces_all_placeholders():
    frame = pd.DataFrame({"a": ["1", "NA", "_", "_______", ""], "b": ["x", "y", "z", "w", "v"]})
    cleaned = parse_sentinels(frame, ["a"])
    assert cleaned["a"].isna().sum() == 4


def test_load_frame_parses_full_training_data():
    frame = load_train()
    assert frame.shape == (100_000, 29)
    assert config.TARGET in frame.columns
    assert frame[config.TARGET].value_counts().to_dict() == {
        "Standard": 53174,
        "Poor": 28998,
        "Good": 17828,
    }
    assert "Credit_History_Months" in frame.columns
    assert frame["Credit_History_Months"].notna().sum() > 0


def test_load_test_has_no_target():
    frame = load_frame(config.TEST_PATH, labelled=False)
    assert frame.shape[0] == 50_000
    assert config.TARGET not in frame.columns


def test_attribute_overview_has_28_rows():
    frame = load_train()
    overview = attribute_overview(frame)
    assert len(overview) == 28
    assert set(overview.columns) == {
        "No",
        "Name",
        "Type",
        "Missing",
        "MissingPct",
        "Distinct",
        "Unique",
    }


def test_numeric_and_nominal_profiles():
    frame = load_train()
    numeric = profile_numeric(frame)
    assert len(numeric) == len(config.NUMERIC_COLUMNS) + 1
    assert {"Attribute", "Count", "Mean", "Min", "Max", "Std", "Missing"}.issubset(numeric.columns)

    nominal = profile_nominal(frame)
    assert {"Attribute", "Value", "Count"}.issubset(nominal.columns)
    assert (nominal["Attribute"] == "Credit_Mix").any()


def test_class_distribution_sums_to_one():
    distribution = class_distribution(load_train())
    assert abs(distribution["Proportion"].sum() - 1.0) < 1e-9
    assert set(distribution["Class"]) == {"Good", "Poor", "Standard"}
