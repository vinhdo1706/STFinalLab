import pytest

from app import rules


# Ví dụ mẫu: giữ lại, rồi viết tiếp các test của em
@pytest.mark.smoke
@pytest.mark.req("REQ-05")
def test_positive_deposit_high_value_item():
    assert rules.deposit("HIGH", 1, False) == 500_000
