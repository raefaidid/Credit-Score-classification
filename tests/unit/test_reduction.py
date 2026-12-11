import pandas as pd
import pytest

from credit_score import config
from credit_score.cleaning import clean_data
from credit_score.data import load_train
from credit_score.reduction import (
    feature_columns,
    rank_features,
    reduce_data,
    select_features,
)
from credit_score.transformation import transform_data


@pytest.fixture(scope="module")
def processed() -> pd.DataFrame:
    cleaned = clean_data(load_train().head(700))[0]
    return transform_data(cleaned)[0]


def test_feature_columns_exclude_target_identifiers_and_bands(processed):
    features = feature_columns(processed)
    assert config.TARGET not in features
    assert not (set(features) & set(config.ID_COLUMNS))
    assert not (set(features) & set(config.REPORT_ONLY_COLUMNS))
    assert "Credit_Mix_Ord" in features
    assert "Age" in features


def test_rank_features_is_deterministic(processed):
    first = rank_features(processed)
    second = rank_features(processed)
    assert list(first.columns) == ["Feature", "Score"]
    assert first["Feature"].tolist() == second["Feature"].tolist()
    assert first["Score"].is_monotonic_decreasing


def test_domain_and_infogain_sets_are_10_to_15(processed):
    domain = select_features(processed, "domain")
    infogain = select_features(processed, "infogain", k=12)
    assert 10 <= len(domain) <= 15
    assert len(infogain) == 12
    assert set(domain).issubset(set(feature_columns(processed)))


def test_all_set_is_available_and_invalid_set_raises(processed):
    all_features = select_features(processed, "all")
    assert all_features == feature_columns(processed)
    with pytest.raises(ValueError):
        select_features(processed, "custom")


def test_reduce_data_keeps_target_and_drops_identifiers(processed):
    reduced, selected, ranking = reduce_data(processed, "infogain", k=12)
    assert config.TARGET in reduced.columns
    assert list(reduced.columns) == [*selected, config.TARGET]
    assert not (set(reduced.columns) & set(config.ID_COLUMNS))
    assert len(selected) == 12
    assert not ranking.empty
