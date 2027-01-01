"""Bảng REQ-08 đủ 6 trạng thái × 5 hành động, không lấy oracle từ app."""
import pytest

from app import rules
from app.service import AppError


ACTIONS = ("approve", "reject", "cancel", "handover", "return")
MATRIX = [
    ("REQUESTED", ("APPROVED", "REJECTED", "CANCELLED", None, None)),
    ("APPROVED", (None, None, "CANCELLED", "BORROWED", None)),
    ("BORROWED", (None, None, None, None, "RETURNED")),
    ("REJECTED", (None, None, None, None, None)),
    ("CANCELLED", (None, None, None, None, None)),
    ("RETURNED", (None, None, None, None, None)),
]
CASES = [
    pytest.param(state, action, expected, id=f"TC-{97 + row * 5 + col:03d}")
    for row, (state, values) in enumerate(MATRIX)
    for col, (action, expected) in enumerate(zip(ACTIONS, values))
]


@pytest.mark.req("REQ-08")
@pytest.mark.parametrize("state,action,expected", CASES)
def test_state_transition(isolated_service, seeded_loan, state, action, expected):
    loan = seeded_loan(isolated_service, status=state)
    assert rules.next_status(state, action) == expected
    if expected is None:
        initial = loan.copy()
        with pytest.raises(AppError) as exc:
            isolated_service.change(loan, action)
        assert exc.value.status == 409
        assert loan == initial
    else:
        result = isolated_service.change(loan, action)
        assert result["status"] == expected
        assert isolated_service.loan(loan["id"])["status"] == expected
