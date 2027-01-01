"""REQ-09: authentication/authorization and two independent user sessions."""
import pytest

from api import schemas
from utils.factory import loan_data


@pytest.mark.req("REQ-09")
def test_TC_132_guest_list(guest, check):
    check(guest.loans(), 401, schemas.ERROR)


@pytest.mark.req("REQ-09")
def test_TC_133_guest_create(guest, check):
    check(guest.lend(loan_data()), 401, schemas.ERROR)


@pytest.mark.req("REQ-09")
def test_TC_134_staff_create(account, check):
    client = account("staff", "STAFF")
    check(client.lend(loan_data()), 403, schemas.ERROR)


@pytest.mark.req("REQ-09")
@pytest.mark.parametrize("action", [
    pytest.param("approve", id="TC-135"),
    pytest.param("reject", id="TC-141"),
])
def test_student_cannot_review(account, create, check, action):
    client = account("sv01")
    loan = create(client)
    check(client.act(loan["id"], action), 403, schemas.ERROR)
    assert check(client.loan(loan["id"]), 200, schemas.LOAN) == loan


@pytest.mark.req("REQ-09")
def test_TC_136_other_user_read(account, create, check):
    owner = account("sv02")
    other = account("sv01")
    loan = create(owner)
    check(other.loan(loan["id"]), 403, schemas.ERROR)


@pytest.mark.req("REQ-09")
def test_TC_137_other_user_cancel(account, create, check):
    owner = account("sv02")
    other = account("sv01")
    loan = create(owner)
    check(other.act(loan["id"], "cancel"), 403, schemas.ERROR)
    assert check(owner.loan(loan["id"]), 200, schemas.LOAN) == loan


@pytest.mark.req("REQ-09")
@pytest.mark.parametrize("role", [
    pytest.param("STUDENT", id="TC-138"),
    pytest.param("STAFF", id="TC-139"),
])
def test_loan_visibility(account, create, check, role):
    an, binh = account("sv01"), account("sv02")
    first = create(an)
    second = create(binh)
    client = an if role == "STUDENT" else account("staff", "STAFF")
    expected = [first] if role == "STUDENT" else [first, second]
    body = check(client.loans(), 200, schemas.LOANS, {"total": len(expected)})
    assert sorted(body["items"], key=lambda x: x["id"]) == sorted(expected, key=lambda x: x["id"])
    if role == "STAFF":
        for loan in expected:
            assert check(client.loan(loan["id"]), 200, schemas.LOAN) == loan


@pytest.mark.req("REQ-09")
def test_TC_140_missing_loan(account, check):
    check(account("sv01").loan(999), 404, schemas.ERROR)


@pytest.mark.req("REQ-09")
def test_TC_142_staff_cannot_cancel(account, create, check):
    owner = account("sv01")
    staff = account("staff", "STAFF")
    loan = create(owner)
    check(staff.act(loan["id"], "cancel"), 403, schemas.ERROR)
    assert check(owner.loan(loan["id"]), 200, schemas.LOAN) == loan
