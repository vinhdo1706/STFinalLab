"""REQ-04: EP/BVA từ bảng thiết kế, chỉ thay một trường mỗi ca."""
from datetime import date

import pytest

from app import rules
from utils.data_loader import load_cases
from utils.factory import loan_data


TODAY = date(2027, 1, 1)
# Giữ nguyên dữ liệu JSON T13; bổ sung các biên chưa có trong JSON.
BASE_CASES = load_cases("loan_validation.json")
MORE_CASES = [
    ("TC-026", {"quantity": 2}, []),
    ("TC-030", {"date_offset": 0}, []),
    ("TC-031", {"date_offset": 1}, []),
    ("TC-032", {"date_offset": 6}, []),
    ("TC-036", {"days": 1}, []),
    ("TC-037", {"days": 2}, []),
    ("TC-038", {"days": 13}, []),
    ("TC-043", {"purpose": "a" * 11}, []),
    ("TC-044", {"purpose": "a" * 199}, []),
    ("TC-045", {"purpose": "a" * 200}, []),
    ("TC-046", {"purpose": "a" * 201}, ["purpose"]),
    ("TC-049", {"quantity": 1.5}, ["quantity"]),
    ("TC-050", {}, ["quantity"]),
    ("TC-051", {"date": "abc"}, ["date"]),
    ("TC-052", {}, ["date"]),
    ("TC-053", {"days": "3"}, ["days"]),
    ("TC-054", {"days": True}, ["days"]),
    ("TC-055", {"days": 1.5}, ["days"]),
    ("TC-056", {}, ["days"]),
    ("TC-057", {"purpose": 123}, ["purpose"]),
    ("TC-058", {}, ["purpose"]),
]
MISSING = {
    "TC-050": "quantity", "TC-052": "date",
    "TC-056": "days", "TC-058": "purpose",
}
CASES = [
    pytest.param(p.values[0]["tc"], p.values[0]["overrides"], p.values[0]["fields"],
                 id=p.values[0]["tc"])
    for p in BASE_CASES
] + [pytest.param(tc, changes, fields, id=tc) for tc, changes, fields in MORE_CASES]


@pytest.mark.req("REQ-04")
@pytest.mark.parametrize("tc,changes,fields", CASES)
def test_validation(tc, changes, fields):
    data = loan_data(today=TODAY, **changes)
    if tc in MISSING:
        data.pop(MISSING[tc])
    assert set(rules.loan_errors(data, TODAY)) == set(fields)
