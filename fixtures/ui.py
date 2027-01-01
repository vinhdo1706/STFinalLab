import pytest
from selenium import webdriver

from config import settings


@pytest.fixture
def open_as(browser):
    """open_as(api) mở một cửa sổ riêng, đã đăng nhập sẵn bằng cookie phiên của api đó."""
    contexts = []

    def _open(api):
        context = browser.new_context(base_url=settings.BASE_URL)
        context.add_cookies([{"name": "session", "value": api.http.cookies["session"],
                              "url": settings.BASE_URL}])
        contexts.append(context)
        return context.new_page()

    yield _open
    for context in contexts:
        context.close()


@pytest.fixture
def driver():
    """Trình duyệt Chrome do Selenium điều khiển (chạy ẩn)."""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    chrome = webdriver.Chrome(options=options)
    yield chrome
    chrome.quit()
