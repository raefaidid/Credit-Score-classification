from streamlit.testing.v1 import AppTest


def _page():
    from app_pages import data_preparation

    data_preparation.render()


def test_a4_reduction_tab_writes_reduced_artifact(monkeypatch, tmp_path):
    monkeypatch.setenv("CREDIT_SCORE_SAMPLE_ROWS", "300")

    from credit_score import config
    from credit_score.arff_io import read_arff

    monkeypatch.setattr(config, "CLEANED_PATH", tmp_path / "file_cleaned.arff")
    monkeypatch.setattr(config, "PROCESSED_PATH", tmp_path / "file_processed.arff")
    monkeypatch.setattr(config, "REDUCED_PATH", tmp_path / "file_reduced.arff")
    monkeypatch.setattr(config, "MANIFEST_PATH", tmp_path / "manifest.json")

    at = AppTest.from_function(_page, default_timeout=240)
    at.run()
    assert not at.exception

    for label in ("Run cleaning", "Run transformation"):
        next(button for button in at.button if label in button.label).click().run()
        assert not at.exception

    reduction = next(button for button in at.button if "Run reduction" in button.label)
    reduction.click().run()
    assert not at.exception
    assert (tmp_path / "file_reduced.arff").exists()

    reduced = read_arff(tmp_path / "file_reduced.arff")
    assert config.TARGET in reduced.columns
    assert 11 <= len(reduced.columns) <= 16
    assert not (set(reduced.columns) & set(config.ID_COLUMNS))
