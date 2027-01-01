"""REQ-02: filtering, unavailable items and popup."""
from playwright.sync_api import expect
import pytest

from config import settings

from pages.catalog_page import CatalogPage


def open_catalog(page):
    catalog = CatalogPage(page).open()
    expect(catalog.status).to_have_text("7 thiết bị")
    return catalog


@pytest.mark.req("REQ-02")
def test_TC_018_filter_available_video(ui_page, capture):
    catalog = open_catalog(ui_page)
    catalog.search(category="VIDEO", available=True)
    expect(ui_page.get_by_label("Nhóm")).to_have_value("VIDEO")
    expect(ui_page.get_by_role("checkbox", name="Chỉ hiện thiết bị còn")).to_be_checked()
    expect(catalog.status).to_have_text("1 thiết bị")
    capture(ui_page, "filtered")
    expect(catalog.card("Máy chiếu")).to_have_count(1)
    expect(catalog.card("Máy ảnh")).to_have_count(0)
    expect(ui_page.get_by_test_id("item-card")).to_have_count(1)


@pytest.mark.req("REQ-02")
def test_TC_019_unavailable_no_borrow_link(ui_page, capture, request):
    catalog = open_catalog(ui_page)
    catalog.search()
    expect(catalog.status).to_have_text("7 thiết bị")
    expect(ui_page.get_by_test_id("item-card")).to_have_count(7)
    inactive = catalog.card("Micro cài áo")
    empty = catalog.card("Máy ảnh")
    expect(inactive).to_contain_text("Ngừng cho mượn")
    expect(empty).to_contain_text("Hết thiết bị")
    capture(ui_page, "unavailable_cards")
    # Record both actual counts before asserting so one failure cannot hide the other.
    inactive_links = inactive.get_by_role("link", name="Mượn Micro cài áo").count()
    empty_links = empty.get_by_role("link", name="Mượn Máy ảnh").count()
    request.node.user_properties.append(("inactive_borrow_links", str(inactive_links)))
    request.node.user_properties.append(("empty_borrow_links", str(empty_links)))
    assert (inactive_links, empty_links) == (0, 0), (
        f"Micro cài áo: {inactive_links}; Máy ảnh: {empty_links}; expected 0 links each"
    )


@pytest.mark.req("REQ-02")
def test_TC_020_rules_new_tab(ui_page, capture, request):
    catalog = open_catalog(ui_page)
    rules = catalog.open_rules()
    try:
        assert rules is not ui_page
        assert len(ui_page.context.pages) >= 2
        expect(rules).to_have_url(settings.BASE_URL.rstrip("/") + "/rules")
        request.node.user_properties.append(("rules_actual_url", rules.url))
        expect(rules.get_by_role("heading", name="Quy định mượn thiết bị")).to_be_visible()
        capture(rules, "rules_popup")
        expect(ui_page.get_by_role("heading", name="Thiết bị cho mượn")).to_be_visible()
    finally:
        rules.close()
