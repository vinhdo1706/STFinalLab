"""New browser context per test and screenshots of actual UI."""
import pytest
from playwright.sync_api import expect

from config import settings
from config.ui_evidence import evidence_path
from pages.login_page import LoginPage


@pytest.fixture
def capture(request):
    def save(page, label):
        path = evidence_path(request.node.name, label)
        page.screenshot(path=str(path), full_page=True, timeout=5000)
        request.node.user_properties.append(("screenshot", path.name))
    return save


@pytest.fixture
def ui_page(fresh, page, capture):
    """fresh resets test data and Playwright supplies a new isolated context."""
    page.set_default_timeout(settings.TIMEOUT * 1000)
    try:
        yield page
    finally:
        if not page.is_closed():
            capture(page, "final")


@pytest.fixture
def student_ui(ui_page):
    LoginPage(ui_page).open().login("sv01", settings.PASSWORD)
    expect(ui_page.get_by_test_id("user")).to_have_text("Nguyễn An")
    return ui_page


@pytest.fixture
def staff_ui(browser, fresh, capture):
    context = browser.new_context()
    page = context.new_page()
    page.set_default_timeout(settings.TIMEOUT * 1000)
    try:
        LoginPage(page).open().login("staff", settings.PASSWORD)
        expect(page.get_by_test_id("user")).to_have_text("Phòng Quản trị")
        yield page
    finally:
        if not page.is_closed():
            capture(page, "staff_final")
        context.close()
