from streamlit.testing.v1 import AppTest


def _page():
    from app_pages import modeling

    modeling.render()


def _prepare_artifacts(tmp_path, monkeypatch):
    monkeypatch.setenv("CREDIT_SCORE_SAMPLE_ROWS", "250")
    from credit_score import config
    from credit_score.arff_io import write_arff
    from credit_score.cleaning import clean_data
    from credit_score.data import load_train, sample_frame
    from credit_score.reduction import reduce_data
    from credit_score.transformation import transform_data

    frame = sample_frame(load_train(), 250)
    cleaned, _ = clean_data(frame)
    processed, _ = transform_data(cleaned)
    reduced, _, _ = reduce_data(processed, "infogain", k=12)

    cleaned_path = tmp_path / "file_cleaned.arff"
    processed_path = tmp_path / "file_processed.arff"
    reduced_path = tmp_path / "file_reduced.arff"
    results_dir = tmp_path / "results"
    results_dir.mkdir()
    write_arff(cleaned, cleaned_path, "cleaned")
    write_arff(processed, processed_path, "processed")
    write_arff(reduced, reduced_path, "reduced")

    monkeypatch.setattr(config, "CLEANED_PATH", cleaned_path)
    monkeypatch.setattr(config, "PROCESSED_PATH", processed_path)
    monkeypatch.setattr(config, "REDUCED_PATH", reduced_path)
    monkeypatch.setattr(config, "RESULTS_DIR", results_dir)
    monkeypatch.setattr(config, "FIGURES_DIR", tmp_path / "figures")


def test_modeling_page_runs_j48_and_writes_result(monkeypatch, tmp_path):
    _prepare_artifacts(tmp_path, monkeypatch)
    at = AppTest.from_function(_page, default_timeout=240)
    at.run()
    assert not at.exception

    run_button = next(button for button in at.button if "Run J48" in button.label)
    run_button.click().run()
    assert not at.exception
    assert list((tmp_path / "results").glob("*.json"))
    markdown = " ".join(item.value for item in at.markdown)
    assert "Run information" in markdown or "Accuracy" in markdown
