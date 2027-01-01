import re

import pytest

from config import settings

pytest_plugins = ["fixtures.server", "fixtures.users", "fixtures.ui"]


def pytest_collection_modifyitems(items):
    """Gắn nhãn tầng theo thư mục; ghi mã requirement vào JUnit XML để lập RTM."""
    for item in items:
        item.add_marker(item.path.parent.name)
        for mark in item.iter_markers("req"):
            item.user_properties.append(("req", mark.args[0]))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Test giao diện bị đỏ thì chụp màn hình vào reports/screenshots."""
    report = (yield).get_result()
    if report.when != "call" or not report.failed:
        return
    folder = settings.ROOT / "reports" / "screenshots"
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / (re.sub(r"[^\w-]+", "_", item.name) + ".png")
    if "driver" in item.funcargs:
        item.funcargs["driver"].save_screenshot(str(file))
    elif "browser" in item.funcargs:
        pages = [p for c in item.funcargs["browser"].contexts for p in c.pages]
        if pages:
            pages[-1].screenshot(path=str(file), full_page=True)
