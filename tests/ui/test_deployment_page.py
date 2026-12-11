from pathlib import Path

from streamlit.testing.v1 import AppTest


def _page():
    from app_pages import deployment

    deployment.render()


def test_deployment_page_has_model_card_and_checklist(monkeypatch, tmp_path):
    from credit_score import config

    monkeypatch.setattr(config, "ARTIFACTS_DIR", tmp_path)
    at = AppTest.from_function(_page, default_timeout=60)
    at.run()
    assert not at.exception

    titles = " ".join(item.value for item in at.title)
    markdown = " ".join(item.value for item in at.markdown)
    markdown = " ".join(markdown.split())
    assert "Deployment" in titles
    assert "Model card" in markdown
    assert "J48-equivalent" in markdown
    assert "Screenshot checklist" in markdown


def test_screenshot_checklist_doc_exists():
    path = Path(__file__).resolve().parents[2] / "docs" / "screenshots.md"
    assert path.exists()
    text = path.read_text()
    assert "file_cleaned.arff" in text
    assert "file_processed.arff" in text
    assert "file_reduced.arff" in text
