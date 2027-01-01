"""REQ-02, REQ-05: oracle độc lập từ FL01 và decision table."""
import pytest

from app import rules


@pytest.mark.req("REQ-05")
@pytest.mark.parametrize("level,club,quantity,late_days,deposit,fee", [
    pytest.param("HIGH", False, 2, -1, 1000000, 0, id="TC-064"),
    pytest.param("HIGH", False, 2, 0, 1000000, 0, id="TC-065"),
    pytest.param("HIGH", False, 2, 1, 1000000, 60000, id="TC-066"),
    pytest.param("HIGH", True, 2, 1, 500000, 0, id="TC-067"),
    pytest.param("HIGH", True, 2, 2, 500000, 60000, id="TC-068"),
    pytest.param("NORMAL", False, 2, 2, 200000, 40000, id="TC-069"),
    pytest.param("NORMAL", True, 2, 2, 100000, 20000, id="TC-070"),
    pytest.param("NORMAL", True, 2, 0, 100000, 0, id="TC-071"),
    pytest.param("HIGH", False, 3, 5, 1500000, 450000, id="TC-072"),
    pytest.param("HIGH", False, 3, 6, 1500000, 500000, id="TC-073"),
    pytest.param("HIGH", True, 3, 7, 750000, 500000, id="TC-074"),
    pytest.param("NORMAL", False, 2, 25, 200000, 500000, id="TC-075"),
    pytest.param("NORMAL", False, 2, 26, 200000, 500000, id="TC-076"),
    pytest.param("HIGH", False, 3, 10, 1500000, 500000, id="TC-077"),
    pytest.param("NORMAL", True, 1, 1, 50000, 0, id="TC-078"),
    pytest.param("NORMAL", False, 1, -1, 100000, 0, id="TC-079"),
])
def test_deposit_and_late_fee(level, club, quantity, late_days, deposit, fee):
    assert rules.deposit(level, quantity, club) == deposit
    assert rules.late_fee(level, quantity, late_days, club) == fee


@pytest.mark.req("REQ-02")
@pytest.mark.parametrize("name,keyword,expected", [
    pytest.param("Laptop Dell", "laptop", True, id="TC-011-unit"),
    pytest.param("Laptop Dell", "  LaPtOp  ", True, id="TC-012-unit"),
    pytest.param("Laptop Dell", "không tồn tại xyz", False, id="TC-017-unit"),
    pytest.param("Laptop Dell", "  Laptop  ", True, id="TC-012-unit-trim"),
])
def test_name_matching(name, keyword, expected):
    assert rules.match_name(name, keyword) is expected
