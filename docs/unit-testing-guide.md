# Unit tests — EduLend

Run in the project's activated Python virtual environment:

```powershell
python -m pytest tests/unit -q
python tools/verify_unit.py
```

Tests cover the 94 Unit cases in docs/test-cases.csv plus supporting
unit-level checks for API cases. API cases must still be executed at API level.
The inherited sample smoke is retained. Markers record REQ in JUnit.
The clock stub is fixed to 2027-01-01 only inside tests. FakeRepo isolates
service transitions and email. Mock(spec=Mailer) observes mail calls.
MemoryRepo remains real for stock and quota checks. PNG and JPG assets
are synthetic; the PNG boundary data include a valid CRC-protected tEXt chunk.
Expected values are specified by requirements/design, not baseline actuals.
A failed assertion on v1 is evidence; do not edit app or expected values to make it green.
Verification outputs are diagnostic, not the full v1 report.
