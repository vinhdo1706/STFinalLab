"""REQ-12: invalid JSON must not corrupt inventory or loan data."""
import json

import pytest

from api import schemas
from utils.factory import loan_data


@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("kind", [
    pytest.param("high-surrogate", id="TC-173"),
    pytest.param("low-surrogate", id="TC-174"),
    pytest.param("reversed-pair", id="TC-175"),
    pytest.param("nested-surrogate", id="TC-176"),
    pytest.param("surrogate-key", id="TC-177"),
    pytest.param("nan", id="TC-178"),
    pytest.param("infinity", id="TC-179"),
    pytest.param("negative-infinity", id="TC-180"),
    pytest.param("overflow", id="TC-181"),
    pytest.param("deep-json", id="TC-182"),
    pytest.param("bad-utf8", id="TC-183"),
])
def test_invalid_json_keeps_state(account, create, check, request, kind):
    client = account("sv01")
    existing = create(client, item_id=5)
    data = loan_data(item_id=5)
    if kind in ("high-surrogate", "low-surrogate", "reversed-pair"):
        suffix = {"high-surrogate": chr(0xD800), "low-surrogate": chr(0xDC00),
                  "reversed-pair": chr(0xDC00) + chr(0xD800)}[kind]
        data["purpose"] += suffix
    elif kind == "nested-surrogate":
        data["photo"] = {"name": chr(0xD800), "content": ""}
    elif kind == "surrogate-key":
        data[chr(0xD800)] = "value"
    elif kind in ("nan", "infinity", "negative-infinity"):
        data["extra"] = {"nan": float("nan"), "infinity": float("inf"),
                         "negative-infinity": -float("inf")}[kind]
    raw = json.dumps(data).encode("ascii")
    if kind == "overflow":
        raw = raw[:-1] + b', "extra": 1e999}'
    elif kind == "deep-json":
        raw = raw[:-1] + b', "extra": ' + b"[" * 1500 + b"0" + b"]" * 1500 + b"}"
    elif kind == "bad-utf8":
        raw = raw[:-1] + b', "extra": "\xff"}'
    response = client.call("POST", "/api/loans", data=raw,
                           headers={"Content-Type": "application/json"})
    after = client.loans()
    stock = client.item(5)
    request.node.user_properties.append(
        ("readback", f"POST={response.status_code}; GET loans={after.status_code}; "
         f"available={stock.json().get('available')}"))
    check(response, 400, schemas.ERROR)
    check(after, 200, schemas.LOANS, {"total": 1, "items": [existing]})
    check(stock, 200, schemas.ITEM, {"available": 3})
    # A rejected request must neither consume quota nor allocate a loan ID.
    assert create(client, item_id=5, quantity=2)["id"] == existing["id"] + 1


@pytest.mark.req("REQ-12")
@pytest.mark.req("REQ-04")
@pytest.mark.parametrize("purpose", [
    pytest.param("Mượn thiết bị học tập", id="TC-184"),
    pytest.param("😀" * 10, id="TC-185"),
    pytest.param("ệ" * 200, id="TC-186"),
    pytest.param("  " + "e\u0301" * 5 + "  ", id="TC-187"),
])
def test_valid_unicode_round_trip(account, create, check, purpose):
    client = account("sv01")
    loan = create(client, purpose=purpose)
    assert loan["purpose"] == purpose.strip()
    check(client.loans(), 200, schemas.LOANS, {"total": 1, "items": [loan]})


@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("role,status", [
    pytest.param("guest", 401, id="TC-188"),
    pytest.param("staff", 403, id="TC-189"),
])
def test_auth_before_invalid_unicode(guest, account, check, role, status):
    client = guest if role == "guest" else account("staff", "STAFF")
    data = loan_data(purpose="Mượn thiết bị" + chr(0xD800))
    check(client.lend(data), status, schemas.ERROR)


@pytest.mark.req("REQ-12")
def test_TC_190_oversized_numeric_id(guest, check):
    check(guest.item("9" * 4500), 404, schemas.ERROR)


@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("depth,status", [
    pytest.param(100, 201, id="TC-204"),
    pytest.param(101, 400, id="TC-205"),
])
def test_json_depth_boundary(account, check, depth, status):
    client = account("sv01")
    # Root object depth 0; a scalar at the end of the array chain is depth N.
    raw = json.dumps(loan_data()).encode("ascii")
    raw = raw[:-1] + b', "extra": ' + b"[" * (depth - 1) + b"0" + b"]" * (depth - 1) + b"}"
    res = client.call("POST", "/api/loans", data=raw,
                      headers={"Content-Type": "application/json"})
    if status == 201:
        loan = check(res, 201, schemas.LOAN, max_ms=500)
        check(client.loans(), 200, schemas.LOANS, {"total": 1, "items": [loan]})
    else:
        check(res, 400, schemas.ERROR)
        check(client.loans(), 200, schemas.LOANS, {"total": 0, "items": []})
        check(client.item(5), 200, schemas.ITEM, {"available": 4})
