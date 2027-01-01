"""REQ-04/08/09/11: form validation, dialogs, lifecycle and photo upload."""
import re
from pathlib import Path

import pytest
from playwright.sync_api import expect

from config import settings
from pages.item_page import ItemPage
from pages.loans_page import LoansPage
from pages.staff_page import StaffPage
from utils.factory import loan_data


def submit_loan(page, item_id=5, photo_path=None):
    item = ItemPage(page).open_item(item_id)
    item.fill_request(loan_data(item_id=item_id), photo_path)
    item.submit()
    expect(item.status).to_contain_text("Đã gửi phiếu #")
    match = re.search(r"Đã gửi phiếu #(\d+)", item.status.inner_text())
    assert match
    return int(match.group(1))


def assert_no_loans(page):
    loans = LoansPage(page)
    # Synchronize with draw()'s real HTTP response, not a fixed delay.
    with page.expect_response(lambda r: r.url.endswith("/api/loans") and r.request.method == "GET") as received:
        loans.open()
    assert received.value.status == 200
    assert received.value.json()["total"] == 0
    expect(page.get_by_test_id("loan-row")).to_have_count(0)


@pytest.mark.req("REQ-04")
def test_TC_063_multiple_validation_errors(student_ui, capture):
    page = student_ui
    item = ItemPage(page).open_item(5)
    item.fill_request(loan_data(quantity=4, days=15))
    item.submit()
    expect(item.alert).to_contain_text("Số lượng")
    expect(item.alert).to_contain_text("Số ngày mượn")
    capture(page, "validation_errors")
    assert_no_loans(page)


@pytest.mark.req("REQ-08")
@pytest.mark.parametrize("confirm,state", [
    pytest.param(False, "Chờ duyệt", id="TC-129"),
    pytest.param(True, "Đã hủy", id="TC-130"),
])
def test_cancel_dialog(student_ui, capture, confirm, state):
    page = student_ui
    loan_id = submit_loan(page)
    loans = LoansPage(page).open()
    expect(loans.state(loan_id)).to_have_text("Chờ duyệt")
    observed = []
    page.once("dialog", lambda dialog: observed.append((dialog.type, dialog.message)))
    loans.cancel(loan_id, confirm=confirm)
    assert len(observed) == 1
    assert observed[0][0] == "confirm" and f"#{loan_id}" in observed[0][1]
    if confirm:
        expect(loans.status).to_contain_text(f"Đã hủy phiếu #{loan_id}")
    expect(loans.state(loan_id)).to_have_text(state)
    capture(page, "dialog_result")
    if confirm:
        item = ItemPage(page).open_item(5)
        expect(item.available).to_have_text("Còn 4")
        capture(page, "released_stock")


@pytest.mark.req("REQ-08")
def test_TC_131_two_account_lifecycle(student_ui, staff_ui, capture):
    assert student_ui.context is not staff_ui.context
    loan_id = submit_loan(student_ui)
    capture(student_ui, "request_created")
    student = LoansPage(student_ui).open()
    manager = StaffPage(staff_ui).open()
    expect(student.state(loan_id)).to_have_text("Chờ duyệt")
    expect(manager.state(loan_id)).to_have_text("Chờ duyệt")
    for action, state in (("approve", "Đã duyệt"), ("handover", "Đang mượn"), ("return", "Đã trả")):
        manager.act(loan_id, action)
        expect(manager.state(loan_id)).to_have_text(state)
        capture(staff_ui, "staff_" + action)
        student.open()
        expect(student.state(loan_id)).to_have_text(state)
        capture(student_ui, "student_" + action)
    item = ItemPage(student_ui).open_item(5)
    expect(item.available).to_have_text("Còn 4")
    capture(student_ui, "stock_restored")


@pytest.mark.req("REQ-09")
def test_TC_143_student_staff_redirect(student_ui, capture):
    page = student_ui
    StaffPage(page).open()
    expect(page).to_have_url(settings.BASE_URL + "/")
    expect(page.get_by_role("heading", name="Thiết bị cho mượn")).to_be_visible()
    expect(page.get_by_role("heading", name="Quản lý phiếu mượn")).to_have_count(0)
    capture(page, "student_redirect")


@pytest.mark.req("REQ-11")
def test_TC_160_required_photo_then_upload(student_ui, capture):
    page = student_ui
    item = ItemPage(page).open_item(1)
    data = loan_data(item_id=1)
    item.fill_request(data)
    item.submit()
    expect(item.alert).to_contain_text("ảnh thẻ sinh viên")
    capture(page, "missing_photo")
    assert_no_loans(page)
    item.open_item(1)
    photo = Path(settings.ROOT) / "data" / "unit_assets" / "valid.png"
    item.fill_request(data, photo)
    item.submit()
    expect(item.status).to_contain_text("Đã gửi phiếu #")
    capture(page, "uploaded")
    match = re.search(r"Đã gửi phiếu #(\d+)", item.status.inner_text())
    assert match
    loans = LoansPage(page).open()
    expect(loans.state(int(match.group(1)))).to_have_text("Chờ duyệt")
