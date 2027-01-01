"""REQ-01: Selenium Page Object and explicit waits."""
import pytest
from selenium.webdriver.support import expected_conditions as EC

from config import settings
from config.ui_evidence import evidence_path
from pages.selenium_login_page import SeleniumLoginPage


@pytest.fixture
def login_page(fresh, driver, request):
    try:
        yield SeleniumLoginPage(driver).open()
    finally:
        path = evidence_path(request.node.name, "final")
        assert driver.save_screenshot(str(path))
        request.node.user_properties.append(("screenshot", path.name))


@pytest.mark.req("REQ-01")
def test_TC_009_valid_login(login_page):
    login_page.login("sv01", settings.PASSWORD)
    login_page.wait.until(EC.url_to_be(settings.BASE_URL + "/"))
    assert login_page.account_name() == "Nguyễn An"


@pytest.mark.req("REQ-01")
def test_TC_010_wrong_password(login_page):
    login_page.login("sv01", "invalid-test-password")
    assert login_page.error_message().strip()
    assert login_page.driver.current_url == settings.BASE_URL + "/login"
