"""Route animation: runs by default while the map is on screen; static under reduced motion until asked for."""
from conftest import open_ready

RUNNING = "() => [...document.querySelectorAll('#map-uae .map-flow')].flatMap(e => e.getAnimations()).filter(a => a.playState === 'running').length"


def test_route_flow_runs_unless_reduced_motion(page, site_url):
    page.emulate_media(reduced_motion="no-preference")
    open_ready(page, site_url, details=False)
    page.locator("#map-uae .map-stage").scroll_into_view_if_needed()
    page.wait_for_function(f"({RUNNING})() >= 4")
    assert not page.locator("#map-uae .map-play").is_visible()
    page.click("#map-uae button[data-view='divert']")
    page.locator("#map-uae .map-stage").scroll_into_view_if_needed()  # clicking may scroll the map off screen, which pauses it
    page.wait_for_function(f"({RUNNING})() >= 3")
    assert page.locator("#map-uae .map-flow-blocked").count() == 1
    assert page.locator("#map-uae .map-pulse").is_visible()
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_function(f"({RUNNING})() === 0")

    page.emulate_media(reduced_motion="reduce")
    page.locator("#map-uae .map-stage").scroll_into_view_if_needed()
    page.wait_for_selector("#map-uae .map-play", state="visible")
    assert page.evaluate(RUNNING) == 0
    page.click("#map-uae .map-play")
    page.locator("#map-uae .map-stage").scroll_into_view_if_needed()
    page.wait_for_function(f"({RUNNING})() >= 3")
