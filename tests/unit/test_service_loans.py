"""Kiểm tra nghiệp vụ service với MemoryRepo thật, stub thời gian và mock mail."""
from pathlib import Path

import pytest

from app.service import AppError
from utils.factory import loan_data, photo_data

ASSETS = Path(__file__).resolve().parents[2] / "data" / "unit_assets"


@pytest.mark.req("REQ-06")
@pytest.mark.parametrize("status,available", [
    pytest.param("REQUESTED", 2, id="TC-084"),
    pytest.param("APPROVED", 2, id="TC-085"),
    pytest.param("BORROWED", 2, id="TC-086"),
    pytest.param("REJECTED", 4, id="TC-087"),
    pytest.param("CANCELLED", 4, id="TC-088"),
    pytest.param("RETURNED", 4, id="TC-089"),
])
def test_available_by_status(actual_service, seeded_loan, status, available):
    seeded_loan(actual_service, status=status)
    assert actual_service.item(5)["available"] == available


@pytest.mark.req("REQ-03")
def test_TC_022_unit_missing_item(actual_service):
    with pytest.raises(AppError) as exc:
        actual_service.item(999)
    assert exc.value.status == 404


@pytest.mark.req("REQ-03")
@pytest.mark.parametrize("quantity,available", [
    pytest.param(0, 4, id="TC-021-unit"),
    pytest.param(2, 2, id="TC-023-unit"),
])
def test_detail_available(actual_service, student, fixed_now, quantity, available):
    if quantity:
        actual_service.create(student, loan_data(quantity=quantity, today=fixed_now().date()))
    assert actual_service.item(5)["available"] == available


@pytest.mark.req("REQ-04")
@pytest.mark.parametrize("changes,status,fields", [
    pytest.param({"quantity": "1"}, 422, {"quantity"}, id="TC-059-unit"),
    pytest.param({"quantity": 0, "date_offset": -1, "days": 15, "purpose": "abc"},
                 422, {"quantity", "date", "days", "purpose"}, id="TC-060-unit-service"),
    pytest.param({"item_id": 7}, 409, None, id="TC-062-unit"),
])
def test_create_invalid(actual_service, student, fixed_now, changes, status, fields):
    with pytest.raises(AppError) as exc:
        actual_service.create(student, loan_data(today=fixed_now().date(), **changes))
    assert exc.value.status == status
    if fields is not None:
        assert set(exc.value.fields) == fields
    assert not actual_service.repo.loans


@pytest.mark.req("REQ-04")
def test_TC_061_unit_valid_loan(actual_service, student, fixed_now):
    data = loan_data(today=fixed_now().date(), date_offset=7, days=14, purpose="a" * 10)
    loan = actual_service.create(student, data)
    assert loan["due"] == "2027-01-22"
    assert loan["status"] == "REQUESTED"
    assert actual_service.loan(loan["id"]) == loan


@pytest.mark.req("REQ-05")
@pytest.mark.parametrize("item_id,club,expected", [
    pytest.param(1, False, 1000000, id="TC-080-unit"),
    pytest.param(1, True, 500000, id="TC-081-unit"),
    pytest.param(5, False, 200000, id="TC-082-unit"),
    pytest.param(5, True, 100000, id="TC-083-unit"),
])
def test_create_deposit(actual_service, fixed_now, item_id, club, expected):
    user = {"username": "sv02" if club else "sv01", "club": club}
    photo = photo_data(ASSETS / "valid.png") if item_id == 1 else None
    loan = actual_service.create(user, loan_data(item_id=item_id, quantity=2,
                                 today=fixed_now().date(), photo=photo))
    assert loan["deposit"] == expected
    assert actual_service.loan(loan["id"])["deposit"] == expected


@pytest.mark.req("REQ-06")
def test_TC_090_unit_stock_limit(actual_service, student, fixed_now):
    with pytest.raises(AppError) as exc:
        actual_service.create(student, loan_data(item_id=6, quantity=2, today=fixed_now().date()))
    assert exc.value.status == 409
    assert not actual_service.repo.loans
    assert actual_service.item(6)["available"] == 1


@pytest.mark.req("REQ-06")
@pytest.mark.parametrize("action,expected", [
    pytest.param(None, "REQUESTED", id="TC-091-unit"),
    pytest.param("reject", "REJECTED", id="TC-092-unit"),
    pytest.param("cancel", "CANCELLED", id="TC-093-unit"),
])
def test_last_item_and_release(actual_service, student, fixed_now, action, expected):
    loan = actual_service.create(student, loan_data(item_id=6, today=fixed_now().date()))
    assert actual_service.item(6)["available"] == 0
    if action == "reject":
        actual_service.review(loan["id"], action, "recipient@edu.test")
    elif action == "cancel":
        actual_service.cancel(student, loan["id"])
    assert loan["status"] == expected
    assert actual_service.item(6)["available"] == (1 if action else 0)


@pytest.mark.req("REQ-07")
def test_TC_094_unit_total_three(actual_service, student, fixed_now):
    actual_service.create(student, loan_data(item_id=5, quantity=2, today=fixed_now().date()))
    actual_service.create(student, loan_data(item_id=6, today=fixed_now().date()))
    assert sum(x["quantity"] for x in actual_service.repo.holding()) == 3


@pytest.mark.req("REQ-07")
def test_TC_095_unit_total_four(actual_service, student, fixed_now):
    actual_service.create(student, loan_data(item_id=5, quantity=2, today=fixed_now().date()))
    with pytest.raises(AppError) as exc:
        actual_service.create(student, loan_data(item_id=1, quantity=2, today=fixed_now().date(),
                              photo=photo_data(ASSETS / "valid.png")))
    assert exc.value.status == 409
    assert sum(x["quantity"] for x in actual_service.repo.holding()) == 2


@pytest.mark.req("REQ-07")
def test_TC_096_unit_quota_after_cancel(actual_service, student, fixed_now, seeded_loan):
    old = seeded_loan(actual_service, status="REQUESTED", quantity=1, item_id=6)
    actual_service.cancel(student, old["id"])
    assert old["status"] == "CANCELLED"
    actual_service.create(student, loan_data(item_id=5, quantity=3, today=fixed_now().date()))
    assert sum(x["quantity"] for x in actual_service.repo.holding()) == 3


@pytest.mark.req("REQ-09")
def test_TC_137_unit_other_owner(actual_service, student, seeded_loan):
    loan = seeded_loan(actual_service, user="sv02")
    initial = loan.copy()
    with pytest.raises(AppError) as exc:
        actual_service.cancel(student, loan["id"])
    assert exc.value.status == 403
    assert loan == initial


@pytest.mark.req("REQ-09")
def test_TC_140_unit_missing_loan(actual_service, student):
    with pytest.raises(AppError) as exc:
        actual_service.cancel(student, 999)
    assert exc.value.status == 404


@pytest.mark.req("REQ-05")
@pytest.mark.parametrize("item,qty,club,due,fee", [
    pytest.param(5, 2, False, "2026-12-30", 40000, id="TC-069-unit-service"),
    pytest.param(5, 1, True, "2026-12-31", 0, id="TC-078-unit-service"),
    pytest.param(1, 3, False, "2026-12-26", 500000, id="TC-073-unit-service"),
])
def test_return_fee(actual_service, seeded_loan, item, qty, club, due, fee):
    loan = seeded_loan(actual_service, status="BORROWED", quantity=qty,
                       item_id=item, club=club, due=due)
    actual_service.review(loan["id"], "return", "recipient@edu.test")
    assert loan["status"] == "RETURNED"
    assert loan["late_fee"] == fee
