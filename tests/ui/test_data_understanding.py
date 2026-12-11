from streamlit.testing.v1 import AppTest


def _page():
    from app_pages import data_understanding

    data_understanding.render()


def test_data_understanding_page_renders(monkeypatch):
    monkeypatch.setenv("CREDIT_SCORE_SAMPLE_ROWS", "500")
    at = AppTest.from_function(_page, default_timeout=60)
    at.run()
    assert not at.exception

    titles = " ".join(item.value for item in at.title)
    markdown = " ".join(item.value for item in at.markdown)
    markdown = " ".join(markdown.split())
    assert "Data Understanding" in titles
    assert "Current relation" in markdown
    assert "Numeric profile" in markdown
    assert "Nominal profile" in markdown
