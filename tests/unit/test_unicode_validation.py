"""REQ-04/12: a loan purpose must be representable in UTF-8."""
from datetime import date

import pytest

from app import rules
from app.service import AppError
from utils.factory import loan_data


@pytest.mark.req("REQ-04")
@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("suffix", [
    pytest.param(chr(0xD800), id="TC-191"),
    pytest.param(chr(0xDFFF), id="TC-192"),
])
def test_invalid_unicode_rejected_before_storage(actual_service, student, suffix):
    today = actual_service.now().date()
    data = loan_data(today=today, purpose="Mượn thiết bị học tập" + suffix)
    assert set(rules.loan_errors(data, today)) == {"purpose"}
    with pytest.raises(AppError) as exc:
        actual_service.create(student, data)
    assert exc.value.status == 422
    assert set(exc.value.fields) == {"purpose"}
    assert actual_service.repo.loans == {}
    assert actual_service.item(5)["available"] == 4


@pytest.mark.req("REQ-04")
@pytest.mark.parametrize("purpose", [
    pytest.param("😀" * 10, id="TC-193"),
    pytest.param("ệ" * 200, id="TC-194"),
])
def test_valid_unicode_length(purpose):
    today = date(2027, 1, 1)
    assert rules.loan_errors(loan_data(today=today, purpose=purpose), today) == {}


@pytest.mark.req("REQ-11")
def test_TC_203_image_extension_mismatch():
    from pathlib import Path

    image = Path(__file__).resolve().parents[2] / "data" / "unit_assets" / "valid.jpg"
    assert rules.photo_error("card.png", image.read_bytes()) is not None
