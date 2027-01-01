"""REQ-11/12: binary image data, malformed JSON and response contract."""
from datetime import date, timedelta

import pytest

from api import schemas
from utils.factory import loan_data


@pytest.mark.req("REQ-11")
@pytest.mark.parametrize("kind,size,name,valid", [
    pytest.param("missing", None, None, False, id="TC-151"),
    pytest.param("text", None, "file.txt", False, id="TC-152"),
    pytest.param("text", None, "file.png", False, id="TC-153"),
    pytest.param("jpg", None, "file.jpg", True, id="TC-154"),
    pytest.param("png", None, "file.png", True, id="TC-155"),
    pytest.param("png", 1999999, "file.png", True, id="TC-156"),
    pytest.param("png", 2000000, "file.png", True, id="TC-157"),
    pytest.param("png", 2000001, "file.png", False, id="TC-158"),
    pytest.param("bad64", None, "file.png", False, id="TC-159"),
    pytest.param("short_png", None, "file.png", False, id="TC-153-api-truncated-png"),
    pytest.param("short_jpg", None, "file.jpg", False, id="TC-153-api-truncated-jpg"),
])
def test_photos(account, create, check, photo, kind, size, name, valid):
    client = account("sv01")
    if kind == "missing":
        payload = None
    elif kind == "bad64":
        payload = {"name": name, "content": "!invalid!"}
    else:
        payload = photo(kind, size, name)
    if valid:
        loan = create(client, item_id=1, photo=payload)
        assert loan["status"] == "REQUESTED"
    else:
        body = check(client.lend(loan_data(item_id=1, photo=payload)), 422, schemas.ERROR)
        assert "photo" in body["fields"]
        check(client.loans(), 200, schemas.LOANS, {"total": 0, "items": []})


@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("raw,status", [
    pytest.param("{", 400, id="TC-161"),
    pytest.param("[]", "4xx", id="TC-162"),
    pytest.param("null", "4xx", id="TC-163"),
])
def test_bad_json(account, check, raw, status):
    client = account("sv01")
    check(client.call("POST", "/api/loans", data=raw,
                      headers={"Content-Type": "application/json"}), status, schemas.ERROR)
    check(client.loans(), 200, schemas.LOANS, {"total": 0, "items": []})


@pytest.mark.req("REQ-12")
def test_TC_164_bad_query(guest, check):
    check(guest.call("GET", "/api/items", params={"available": "abc"}), "4xx", schemas.ERROR)


@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("changes,status,fields", [
    pytest.param({"item_id": True}, "4xx", None, id="TC-165"),
    pytest.param({"quantity": True}, 422, {"quantity"}, id="TC-166"),
    pytest.param({"item_id": 999, "quantity": 0}, 404, None, id="TC-169"),
    pytest.param({"item_id": 7, "quantity": 0}, 422, {"quantity"}, id="TC-170"),
])
def test_invalid_types_and_order(account, check, changes, status, fields):
    client = account("sv01")
    body = check(client.lend(loan_data(**changes)), status, schemas.ERROR)
    if fields is not None:
        assert set(body["fields"]) == fields
    check(client.loans(), 200, schemas.LOANS, {"total": 0, "items": []})


@pytest.mark.req("REQ-12")
def test_TC_167_five_assertion_layers(account, check):
    # Arrange
    client = account("sv01")
    today = date.today()
    data = loan_data(today=today, item_id=5, quantity=1)
    # Act
    response = client.lend(data)
    # Assert: status, header, schema, values, elapsed < 500 ms.
    expected = {"item_id": 5, "item": "Micro không dây", "user": "sv01",
                "club": False, "quantity": 1, "date": today.isoformat(),
                "due": (today + timedelta(days=3)).isoformat(), "purpose": data["purpose"],
                "deposit": 100000, "late_fee": 0, "status": "REQUESTED"}
    loan = check(response, 201, schemas.LOAN, expected, max_ms=500)
    assert response.headers["Location"] == f"/api/loans/{loan['id']}"
    assert check(client.loan(loan["id"]), 200, schemas.LOAN) == loan


@pytest.mark.req("REQ-12")
def test_TC_168_unknown_path(guest, check):
    check(guest.call("GET", "/api/unknown"), "4xx", schemas.ERROR)


@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("role,status", [
    pytest.param("guest", 401, id="TC-171"),
    pytest.param("staff", 403, id="TC-172"),
])
def test_auth_before_json(guest, account, check, role, status):
    client = guest if role == "guest" else account("staff", "STAFF")
    check(client.call("POST", "/api/loans", data="{",
                      headers={"Content-Type": "application/json"}), status, schemas.ERROR)
