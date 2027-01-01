"""REQ-01 to REQ-03: sessions, data-driven catalog and read-back."""
import pytest

from api import schemas
from api.client import LendApi
from config import settings
from utils.data_loader import load_cases


@pytest.mark.req("REQ-01")
@pytest.mark.parametrize("username,name,role,club", [
    pytest.param("sv01", "Nguyễn An", "STUDENT", False, id="TC-001"),
    pytest.param("sv02", "Trần Bình", "STUDENT", True, id="TC-002"),
    pytest.param("staff", "Phòng Quản trị", "STAFF", False, id="TC-003"),
])
def test_login_identity(guest, check, username, name, role, club):
    res = guest.login(username)
    check(res, 200, schemas.LOGIN, {"username": username, "name": name, "role": role, "club": club})
    assert guest.http.cookies.get("session")
    assert "session=" in res.headers["Set-Cookie"]


@pytest.mark.req("REQ-01")
@pytest.mark.parametrize("kind,status", [
    pytest.param("wrong", 401, id="TC-004"),
    pytest.param("missing_username", 422, id="TC-005"),
    pytest.param("missing_password", 422, id="TC-006"),
])
def test_invalid_login(guest, check, kind, status):
    payload = {"username": "sv01", "password": settings.PASSWORD}
    if kind == "wrong":
        payload["password"] = "invalid-test-password"
    else:
        payload.pop(kind.removeprefix("missing_"))
    check(guest.call("POST", "/api/login", json=payload), status, schemas.ERROR)
    assert not guest.http.cookies.get("session")


@pytest.mark.req("REQ-01")
def test_TC_007_account_lock(guest, check):
    responses = [guest.login("sv03", "invalid-test-password") for _ in range(3)]
    responses.append(guest.login("sv03"))
    # Collect all four HTTP results even if the third differs.
    actual = []
    for res in responses:
        check(res, "4xx", schemas.ERROR)
        actual.append(res.status_code)
    assert actual == [401, 401, 423, 423]


@pytest.mark.req("REQ-01")
def test_TC_008_logout_invalidates_old_cookie(account, check):
    client = account("sv01")
    old = client.http.cookies.get("session")
    check(client.logout(), 200, schemas.OK)
    other = LendApi()
    try:
        check(other.call("GET", "/api/loans", headers={"Cookie": "session=" + old}),
              401, schemas.ERROR)
    finally:
        other.http.close()


@pytest.mark.req("REQ-02")
@pytest.mark.parametrize("case", [
    pytest.param(p.values[0], id=p.values[0]["tc"]) for p in load_cases("search_cases.json")
])
def test_catalog(guest, check, case):
    res = guest.items(case["q"], case["category"], case["available"])
    if case["status"] == 422:
        body = check(res, 422, schemas.ERROR)
        assert set(body["fields"]) == set(case["fields"])
    else:
        body = check(res, 200, schemas.ITEMS)
        assert sorted(x["id"] for x in body["items"]) == sorted(case["ids"])
        assert body["total"] == len(case["ids"])


@pytest.mark.req("REQ-03")
def test_TC_021_item_detail(guest, check):
    check(guest.item(5), 200, schemas.ITEM, {"id": 5, "stock": 4, "available": 4})


@pytest.mark.req("REQ-03")
def test_TC_022_missing_item(guest, check):
    check(guest.item(999), 404, schemas.ERROR)


@pytest.mark.req("REQ-03")
def test_TC_023_item_after_loan(account, check, create):
    client = account("sv01")
    create(client, item_id=5, quantity=2)
    check(client.item(5), 200, schemas.ITEM, {"available": 2})
