from streamlit.testing.v1 import AppTest


def _page():
    from app_pages import data_preparation

    data_preparation.render()


def test_a3_transformation_tab_writes_processed_artifact(monkeypatch, tmp_path):
    monkeypatch.setenv("CREDIT_SCORE_SAMPLE_ROWS", "300")

    from credit_score import config
    from credit_score.arff_io import read_arff

    monkeypatch.setattr(config, "CLEANED_PATH", tmp_path / "file_cleaned.arff")
    monkeypatch.setattr(config, "PROCESSED_PATH", tmp_path / "file_processed.arff")
    monkeypatch.setattr(config, "MANIFEST_PATH", tmp_path / "manifest.json")

    at = AppTest.from_function(_page, default_timeout=180)
    at.run()
    assert not at.exception

    cleaning = next(button for button in at.button if "Run cleaning" in button.label)
    cleaning.click().run()
    assert not at.exception

    transformation = next(button for button in at.button if "Run transformation" in button.label)
    transformation.click().run()
    assert not at.exception
    assert (tmp_path / "file_processed.arff").exists()

    processed = read_arff(tmp_path / "file_processed.arff")
    assert {"Debt_to_Income", "EMI_to_Income", "Total_Accounts"}.issubset(processed.columns)
    assert {"Age_Band", "Credit_History_Band"}.issubset(processed.columns)
    assert "Credit_Mix_Ord" in processed.columns
