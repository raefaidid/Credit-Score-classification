from credit_score import screenshots


def test_screenshot_mode_is_query_driven():
    assert screenshots.is_screenshot({"screenshot": "1"})
    assert not screenshots.is_screenshot({})
    assert not screenshots.is_screenshot({"screenshot": "0"})


def test_watermark_css_contains_team_name():
    css = screenshots.watermark_css("GROUP_4")
    assert "GROUP_4" in css
    assert "position: fixed" in css


def test_screenshot_css_hides_chrome():
    css = screenshots.screenshot_chrome_css()
    assert "stSidebar" in css
    assert "stHeader" in css
    assert "footer" in css
