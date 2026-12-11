from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_shell_renders_business_understanding(monkeypatch):
    monkeypatch.setenv("CREDIT_SCORE_SAMPLE_ROWS", "500")
    app = Path(__file__).resolve().parents[2] / "app.py"
    at = AppTest.from_file(str(app), default_timeout=30)
    at.run()
    assert not at.exception

    titles = " ".join(item.value for item in at.title)
    markdown = " ".join(item.value for item in at.markdown)
    markdown = " ".join(markdown.split())
    assert "Business Understanding" in titles
    assert "Yan, C." in markdown
    assert "GROUP_4" in markdown
    assert "does not match" in markdown
