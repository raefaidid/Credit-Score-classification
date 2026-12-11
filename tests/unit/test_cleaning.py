import pandas as pd
import pytest

from credit_score import config
from credit_score.arff_io import frame_to_arff, read_arff, write_arff
from credit_score.cleaning import clean_data, decision_log
from credit_score.data import load_train


@pytest.fixture(scope="module")
def base_frame() -> pd.DataFrame:
    return load_train().head(400).copy()


def test_arff_round_trip(tmp_path):
    frame = pd.DataFrame(
        {
            "Age": [22.0, 35.0, None],
            "Credit_Score": ["Good", "Poor", "Good"],
            "Occupation": ["Engineer", "Lawyer", None],
        }
    )
    path = tmp_path / "sample.arff"
    write_arff(frame, path, "sample")
    text = path.read_text()
    assert "@RELATION sample" in text
    assert "?" in text
    loaded = read_arff(path)
    assert list(loaded.columns) == ["Age", "Credit_Score", "Occupation"]
    assert loaded.shape == (3, 3)
    assert loaded["Age"].isna().sum() == 1
    assert frame_to_arff(frame, "sample").startswith("@RELATION sample")


def test_cleaning_drops_identifiers_and_target_stays(base_frame):
    cleaned, report = clean_data(base_frame)
    for column in config.ID_COLUMNS:
        assert column not in cleaned.columns
    assert config.TARGET in cleaned.columns
    assert cleaned[config.TARGET].notna().all()
    assert report.rows_in == len(base_frame)
    assert report.rows_out <= report.rows_in
    assert set(report.dropped_columns) == set(config.ID_COLUMNS)


def test_cleaning_parses_history_and_imputes_missing(base_frame):
    frame = base_frame.copy()
    frame.loc[frame.index[0], "Credit_History_Age"] = "10 Years and 6 Months"
    frame.loc[frame.index[1], "Annual_Income"] = pd.NA
    cleaned, report = clean_data(frame)
    assert cleaned.loc[cleaned.index[0], "Credit_History_Months"] == 126
    assert cleaned["Annual_Income"].notna().all()
    assert report.missing_replaced > 0


def test_cleaning_applies_domain_rules(base_frame):
    frame = base_frame.copy()
    frame.loc[frame.index[0], "Age"] = 200
    cleaned, report = clean_data(frame)
    assert cleaned.loc[cleaned.index[0], "Age"] < 100
    assert report.rule_violations.get("Age", 0) >= 1


def test_cleaning_removes_duplicates(base_frame):
    frame = pd.concat([base_frame, base_frame.iloc[[0]]], ignore_index=True)
    _, report = clean_data(frame)
    assert report.duplicate_rows_removed >= 1


def test_cleaning_winsorises_extreme_values(base_frame):
    frame = base_frame.copy()
    frame.loc[frame.index[0], "Monthly_Balance"] = 9_000_000
    cleaned, report = clean_data(frame)
    assert cleaned["Monthly_Balance"].max() < 9_000_000
    assert report.winsorized.get("Monthly_Balance", 0) >= 1


def test_decision_log_mentions_weka_labels(base_frame):
    _, report = clean_data(base_frame)
    log = decision_log(report)
    assert not log.empty
    assert {"Issue", "Treatment", "Weka equivalent"}.issubset(log.columns)
