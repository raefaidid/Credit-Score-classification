from streamlit.testing.v1 import AppTest


def _page():
    from app_pages import data_preparation

    data_preparation.render()


def test_a2_cleaning_tab_runs_and_writes_artifact(monkeypatch, tmp_path):
    monkeypatch.setenv("CREDIT_SCORE_SAMPLE_ROWS", "300")

    from credit_score import config

    monkeypatch.setattr(config, "CLEANED_PATH", tmp_path / "file_cleaned.arff")
    monkeypatch.setattr(config, "MANIFEST_PATH", tmp_path / "manifest.json")

    at = AppTest.from_function(_page, default_timeout=120)
    at.run()
    assert not at.exception

    markdown = " ".join(item.value for item in at.markdown)
    assert "A2 Cleaning" in markdown

    run_button = next(button for button in at.button if "Run cleaning" in button.label)
    run_button.click().run()
    assert not at.exception
    assert (tmp_path / "file_cleaned.arff").exists()
