# UI tests — EduLend

T21: Playwright TC-018, 019, 020, 063, 129, 130, 143, 160.
T22: Playwright TC-131 (two isolated browser contexts, student and staff).
T23: Selenium TC-009, 010 (WebDriverWait and Selenium Page Object).
All 11 are planned tests in docs/test-cases.csv.

Run in the project's Python virtual environment:

    python tools/verify_ui.py

The existing POM and test-server fixtures are reused, including a fresh
test database for each test. The verifier selects a free loopback port.
Playwright requires installed Chromium; Selenium requires Chrome and a
working matching driver (Selenium Manager). No browser installation is
forced. If needed, install Playwright Chromium in the activated environment:

    python -m playwright install chromium

The test code uses no fixed sleeps. User-interface assertions wait on
observable DOM state or HTTP response. Both cancel actions register a dialog
listener before clicking. Upload uses the synthetic PNG from T16–T17.
Screenshots are captured at relevant steps and at test teardown, saved
under the diagnostic report folder. The popup itself is captured separately.
No real student photo is used.

Verification distinguishes test outcomes from browser setup errors. A test
that cannot open a browser is not a finding against EduLend. The Linux
collection and browser setup probes supplied with the package are not a
successful UI execution, and no PASS/FAIL is claimed from them.
