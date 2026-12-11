from streamlit.testing.v1 import AppTest


def _screenshot_page():
    import streamlit as st

    from credit_score import screenshots

    st.query_params["screenshot"] = "1"
    screenshots.apply_page_chrome()
    st.markdown("Screenshot-mode content")


def test_screenshot_mode_renders_watermark_and_exit_link():
    at = AppTest.from_function(_screenshot_page, default_timeout=30)
    at.run()
    assert not at.exception
    markdown = " ".join(item.value for item in at.markdown)
    assert "GROUP_4" in markdown
    assert "Exit screenshot mode" in markdown
    assert "stSidebar" in markdown
