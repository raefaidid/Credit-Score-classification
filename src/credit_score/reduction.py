"""A4 reduction: deterministic information-gain ranking and feature sets."""

from __future__ import annotations

import pandas as pd
from pandas.api.types import is_numeric_dtype
from sklearn.feature_selection import mutual_info_classif

from credit_score import config


def feature_columns(frame: pd.DataFrame) -> list[str]:
    """Numeric modelling columns only; identifiers, target and bands are excluded."""
    excluded = {config.TARGET, *config.ID_COLUMNS, *config.REPORT_ONLY_COLUMNS}
    return [
        column
        for column in frame.columns
        if column not in excluded and is_numeric_dtype(frame[column])
    ]


def rank_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Rank numeric features by mutual information against the class label."""
    features = feature_columns(frame)
    if not features:
        return pd.DataFrame(columns=["Feature", "Score"])
    matrix = frame[features].astype("float64")
    matrix = matrix.fillna(matrix.median(numeric_only=True))
    scores = mutual_info_classif(
        matrix,
        frame[config.TARGET],
        random_state=config.SEED,
        discrete_features=False,
    )
    ranking = pd.DataFrame({"Feature": features, "Score": scores})
    return ranking.sort_values(["Score", "Feature"], ascending=[False, True]).reset_index(
        drop=True
    )


def select_features(
    frame: pd.DataFrame,
    set_name: str,
    k: int = config.INFOGAIN_TOP_K,
) -> list[str]:
    features = feature_columns(frame)
    if set_name == "all":
        return features
    if set_name == "domain":
        selected = [feature for feature in config.DOMAIN_FEATURES if feature in features]
        if not 10 <= len(selected) <= 15:
            raise ValueError(f"Domain set has {len(selected)} features; expected 10-15")
        return selected
    if set_name == "infogain":
        selected = rank_features(frame)["Feature"].head(k).tolist()
        if not 10 <= len(selected) <= 15:
            raise ValueError(f"Info-gain set has {len(selected)} features; expected 10-15")
        return selected
    raise ValueError(f"Unknown feature set {set_name!r}; use all, domain or infogain")


def reduce_data(
    frame: pd.DataFrame,
    set_name: str = "infogain",
    k: int = config.INFOGAIN_TOP_K,
) -> tuple[pd.DataFrame, list[str], pd.DataFrame]:
    selected = select_features(frame, set_name, k=k)
    reduced = frame[[*selected, config.TARGET]].copy()
    ranking = rank_features(frame)
    return reduced, selected, ranking
