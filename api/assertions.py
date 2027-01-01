"""Hỗ trợ 5 lớp assertion: status, header, schema, value và thời gian."""
from jsonschema import Draft202012Validator, FormatChecker


def assert_response(response, status, schema, values=None, headers=None, max_ms=None):
    assert response.status_code == status, response.text
    assert response.headers.get("Content-Type", "").split(";")[0].strip() == "application/json"
    for name, expected in (headers or {}).items():
        assert response.headers.get(name) == expected
    body = response.json()
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(body)
    for name, expected in (values or {}).items():
        assert body[name] == expected
    if max_ms is not None:
        assert response.elapsed.total_seconds() * 1000 < max_ms
    return body
