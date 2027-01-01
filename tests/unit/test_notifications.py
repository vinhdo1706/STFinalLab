"""REQ-10: mock có spec; kiểm tra số lần, đối số, trạng thái và lỗi."""
import pytest

from app.service import AppError


EMAIL = "recipient@edu.test"


@pytest.mark.req("REQ-10")
@pytest.mark.parametrize("action,expected", [
    pytest.param("approve", "APPROVED", id="TC-144"),
    pytest.param("reject", "REJECTED", id="TC-145"),
])
def test_review_sends_once(isolated_service, mail_mock, seeded_loan, action, expected):
    loan = seeded_loan(isolated_service)
    result = isolated_service.review(loan["id"], action, EMAIL)
    assert result["status"] == expected
    mail_mock.send.assert_called_once()
    to, subject, body = mail_mock.send.call_args.args
    assert to == EMAIL
    assert isinstance(subject, str) and subject
    assert isinstance(body, str) and body


@pytest.mark.req("REQ-10")
@pytest.mark.parametrize("state,action", [
    pytest.param("APPROVED", "approve", id="TC-146"),
    pytest.param("RETURNED", "reject", id="TC-147"),
])
def test_invalid_review_has_no_email(isolated_service, mail_mock, seeded_loan, state, action):
    loan = seeded_loan(isolated_service, status=state)
    initial = loan.copy()
    with pytest.raises(AppError) as exc:
        isolated_service.review(loan["id"], action, EMAIL)
    assert exc.value.status == 409
    assert loan == initial
    mail_mock.send.assert_not_called()


@pytest.mark.req("REQ-10")
@pytest.mark.parametrize("state,action,expected", [
    pytest.param("APPROVED", "handover", "BORROWED", id="TC-148"),
    pytest.param("BORROWED", "return", "RETURNED", id="TC-149"),
])
def test_handover_return_has_no_email(isolated_service, mail_mock, seeded_loan, state, action, expected):
    loan = seeded_loan(isolated_service, status=state)
    assert isolated_service.review(loan["id"], action, EMAIL)["status"] == expected
    mail_mock.send.assert_not_called()


@pytest.mark.req("REQ-10")
def test_TC_150_mail_failure_does_not_block_approval(isolated_service, mail_mock, seeded_loan):
    loan = seeded_loan(isolated_service)
    mail_mock.send.side_effect = OSError("test mail unavailable")
    assert isolated_service.review(loan["id"], "approve", EMAIL)["status"] == "APPROVED"
    mail_mock.send.assert_called_once()
