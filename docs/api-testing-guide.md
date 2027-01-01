# API testing — EduLend

Use the activated project virtual environment:

    python tools/verify_api.py

The verifier chooses a free loopback port and the existing test-server fixture
starts the application in test mode and resets data before each test. It does
not reset the running exploratory server. The original API smoke test remains.

67 planned API tests use the IDs in docs/test-cases.csv. Two supporting tests
check truncated image data (TC-153 variants). They are not extra planned cases.
Search data come from data/search_cases.json; invalid-loan data from
data/loan_validation.json. Photo fixtures are synthetic valid images from
T16–T17. No real account information, password or session token is exported
as an evidence field. The five-layer assertion demonstration TC-167 checks
201, JSON content type and Location, schema, business fields and elapsed
time below 500 ms, then reads back the loan. Other calls use the same
assertion helper, with the duration limit applied to valid creation requests.
The elapsed property is the HTTP client's measured response time; it is not
a load-test measurement.

TC-007 retains the strict P3/test-design interpretation: third consecutive
wrong password returns 423, and the subsequent correct attempt returns 423.
Both actual outcomes are preserved for later analysis. No Expected values
are derived from application actual output. The diagnostic report is not the
complete v1 release report.
