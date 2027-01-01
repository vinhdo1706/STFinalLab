"""REQ-04 to REQ-08: HTTP validation and business operations."""
from datetime import date, timedelta

import pytest

from api import schemas
from utils.factory import loan_data
from utils.data_loader import load_cases


@pytest.mark.req("REQ-04")
@pytest.mark.parametrize("changes,fields", [
    pytest.param({"quantity": "1"}, {"quantity"}, id="TC-059"),
    pytest.param(next(p.values[0]["overrides"] for p in load_cases("loan_validation.json")
                      if p.values[0]["tc"] == "TC-060"),
                 {"quantity", "date", "days", "purpose"}, id="TC-060"),
])
def test_invalid_loan_fields(account, check, changes, fields):
    client = account("sv01")
    body = check(client.lend(loan_data(**changes)), 422, schemas.ERROR)
    assert set(body["fields"]) == fields
    check(client.loans(), 200, schemas.LOANS, {"items": [], "total": 0})


@pytest.mark.req("REQ-04")
def test_TC_061_valid_boundary(account, create):
    client = account("sv01")
    today = date.today()
    loan = create(client, item_id=5, today=today, date_offset=7, days=14, purpose="a" * 10)
    assert loan["due"] == (today + timedelta(days=21)).isoformat()


@pytest.mark.req("REQ-04")
def test_TC_062_inactive_item(account, check):
    client = account("sv01")
    check(client.lend(loan_data(item_id=7)), 409, schemas.ERROR)
    check(client.loans(), 200, schemas.LOANS, {"items": [], "total": 0})


@pytest.mark.req("REQ-05")
@pytest.mark.parametrize("user,item_id,deposit", [
    pytest.param("sv01", 1, 1000000, id="TC-080"),
    pytest.param("sv02", 1, 500000, id="TC-081"),
    pytest.param("sv01", 5, 200000, id="TC-082"),
    pytest.param("sv02", 5, 100000, id="TC-083"),
])
def test_deposits(account, create, photo, user, item_id, deposit):
    client = account(user)
    loan = create(client, item_id=item_id, quantity=2, photo=photo() if item_id == 1 else None)
    assert loan["deposit"] == deposit


@pytest.mark.req("REQ-06")
def test_TC_090_exceeds_stock(account, check):
    client = account("sv01")
    check(client.lend(loan_data(item_id=6, quantity=2)), 409, schemas.ERROR)
    check(client.loans(), 200, schemas.LOANS, {"items": [], "total": 0})
    check(client.item(6), 200, schemas.ITEM, {"available": 1})


@pytest.mark.req("REQ-06")
@pytest.mark.parametrize("action,state,available", [
    pytest.param(None, "REQUESTED", 0, id="TC-091"),
    pytest.param("reject", "REJECTED", 1, id="TC-092"),
    pytest.param("cancel", "CANCELLED", 1, id="TC-093"),
])
def test_stock_release(account, check, create, action, state, available):
    client = account("sv01")
    loan = create(client, item_id=6)
    if action:
        actor = account("staff", "STAFF") if action == "reject" else client
        check(actor.act(loan["id"], action), 200, schemas.LOAN, {"status": state})
        check(client.loan(loan["id"]), 200, schemas.LOAN, {"status": state})
    check(client.item(6), 200, schemas.ITEM, {"available": available})


@pytest.mark.req("REQ-07")
def test_TC_094_quota_exactly_three(account, create, check):
    client = account("sv01")
    create(client, item_id=5, quantity=2)
    create(client, item_id=6, quantity=1)
    body = check(client.loans(), 200, schemas.LOANS, {"total": 2})
    assert sum(x["quantity"] for x in body["items"]) == 3


@pytest.mark.req("REQ-07")
def test_TC_095_quota_four(account, create, check, photo):
    client = account("sv01")
    create(client, item_id=5, quantity=2)
    check(client.lend(loan_data(item_id=1, quantity=2, photo=photo())), 409, schemas.ERROR)
    body = check(client.loans(), 200, schemas.LOANS, {"total": 1})
    assert sum(x["quantity"] for x in body["items"]) == 2


@pytest.mark.req("REQ-07")
def test_TC_096_quota_after_cancel(account, create, check):
    client = account("sv01")
    old = create(client, item_id=5, quantity=2)
    check(client.act(old["id"], "cancel"), 200, schemas.LOAN, {"status": "CANCELLED"})
    check(client.loan(old["id"]), 200, schemas.LOAN, {"status": "CANCELLED"})
    create(client, item_id=5, quantity=3)
    body = check(client.loans(), 200, schemas.LOANS, {"total": 2})
    assert sum(x["quantity"] for x in body["items"]
               if x["status"] in ("REQUESTED", "APPROVED", "BORROWED")) == 3


@pytest.mark.req("REQ-08")
def test_TC_127_full_lifecycle(account, create, check):
    client = account("sv01")
    staff = account("staff", "STAFF")
    loan = create(client, item_id=5)
    for action, state in (("approve", "APPROVED"), ("handover", "BORROWED"), ("return", "RETURNED")):
        updated = check(staff.act(loan["id"], action), 200, schemas.LOAN, {"status": state})
        assert check(client.loan(loan["id"]), 200, schemas.LOAN) == updated
    check(client.item(5), 200, schemas.ITEM, {"available": 4})


@pytest.mark.req("REQ-08")
def test_TC_128_invalid_handover(account, create, check):
    client = account("sv01")
    staff = account("staff", "STAFF")
    loan = create(client)
    check(staff.act(loan["id"], "handover"), 409, schemas.ERROR)
    assert check(client.loan(loan["id"]), 200, schemas.LOAN) == loan
