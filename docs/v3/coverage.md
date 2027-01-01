# Coverage – EduLend v3

Thực thi cục bộ trên Linux, Python 3.12.16, sau sửa:

`python -m pytest tests/unit tests/api -q --cov=app.rules --cov-report=term-missing`

- 237/237 test Unit/API PASS.
- app.rules: 65 statements, 65 covered, 0 missed.
- Statement coverage: 65/65 = 100%.
- Phạm vi coverage: app.rules; không diễn giải thành coverage toàn ứng dụng.
