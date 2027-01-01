import pytest


# Ví dụ mẫu: giữ lại, rồi viết tiếp các test của em
@pytest.mark.smoke
@pytest.mark.req("REQ-01")
def test_positive_login(guest):
    res = guest.login("sv01")
    assert res.status_code == 200
    assert res.json()["role"] == "STUDENT"
