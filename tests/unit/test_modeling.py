import numpy as np
import pytest

from credit_score import config
from credit_score.cleaning import clean_data
from credit_score.data import load_train
from credit_score.modeling import make_j48, run_protocol
from credit_score.reduction import reduce_data
from credit_score.transformation import transform_data


@pytest.fixture(scope="module")
def reduced() -> tuple[object, list[str]]:
    cleaned = clean_data(load_train().head(900))[0]
    processed = transform_data(cleaned)[0]
    frame, features, _ = reduce_data(processed, "infogain", k=12)
    return frame, features


def test_j48_parameters():
    model = make_j48()
    assert model.criterion == "entropy"
    assert model.min_samples_leaf == 2
    assert model.random_state == config.SEED


def test_cv10_returns_out_of_fold_predictions(reduced):
    frame, features = reduced
    result = run_protocol(frame, features, "cv10")
    assert result.protocol == "cv10"
    assert len(result.y_true) == len(frame)
    assert len(result.y_pred) == len(frame)
    assert len(result.fold_ids) == len(frame)
    assert set(result.y_pred).issubset(set(config.CLASS_ORDER))
    assert 0.0 <= (result.y_true == result.y_pred).mean() <= 1.0
    assert result.y_proba.shape == (len(frame), len(result.classes))


def test_holdout_split_sizes(reduced):
    frame, features = reduced
    result = run_protocol(frame, features, "split70")
    assert len(result.y_true) == round(len(frame) * 0.30)
    assert result.protocol == "split70"


@pytest.mark.parametrize("protocol", ["cv10", "cv20", "split70", "split80"])
def test_all_protocols_run(reduced, protocol):
    frame, features = reduced
    result = run_protocol(frame, features, protocol)
    assert np.isfinite(result.y_proba).all()
    assert len(result.y_true) == len(result.y_pred)


def test_runs_are_deterministic(reduced):
    frame, features = reduced
    first = run_protocol(frame, features, "split80")
    second = run_protocol(frame, features, "split80")
    assert first.y_pred.tolist() == second.y_pred.tolist()
