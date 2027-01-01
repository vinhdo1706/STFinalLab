"""Execute UI suites on a separate test server; archive actual screenshots."""
import argparse
import csv
import hashlib
import json
import os
import platform
import re
import socket
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def check_prerequisites():
    expected = json.loads((ROOT / "tools/ui-prerequisite-hashes.json").read_text(encoding="utf-8"))
    return {name: (ROOT / name).is_file() and
            hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
            for name, digest in expected.items()}


def trace(folder):
    with (ROOT / "docs/test-cases.csv").open(encoding="utf-8-sig", newline="") as f:
        cases = {r["id"]: r for r in csv.DictReader(f)
                 if r["level"].lower() in ("playwright", "selenium")}
    rows = []
    for case in ET.parse(folder / "ui.xml").getroot().iter("testcase"):
        name = case.attrib["name"]
        match = re.search(r"TC[-_](\d{3})", name)
        tc = "TC-" + match.group(1) if match else ""
        props = case.findall("./properties/property")
        req = sorted({p.attrib["value"] for p in props if p.attrib["name"] == "req"})
        screenshots = [p.attrib["value"] for p in props if p.attrib["name"] == "screenshot"]
        # JUnit setup/teardown errors take precedence over business assertions.
        status, detail = "PASS", ""
        for tag, state in (("error", "ERROR"), ("failure", "FAIL"), ("skipped", "SKIP")):
            el = case.find(tag)
            if el is not None:
                status, detail = state, el.attrib.get("message", "")
                break
        rows.append({"node": case.attrib["classname"] + "::" + name,
                     "req": ";".join(req), "tc": tc, "level": cases.get(tc, {}).get("level", ""),
                     "status": status, "design_expected": cases.get(tc, {}).get("expected", ""),
                     "actual_detail": detail, "screenshots": ";".join(screenshots)})
    with (folder / "ui-traceability.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["node", "req", "tc", "level", "status",
                                              "design_expected", "actual_detail", "screenshots"])
        writer.writeheader()
        writer.writerows(rows)
    counts = Counter(r["tc"] for r in rows)
    missing_evidence = []
    for row in rows:
        shots = row["screenshots"].split(";") if row["screenshots"] else []
        if row["status"] in ("PASS", "FAIL") and not shots:
            missing_evidence.append(row["tc"])
        for shot in shots:
            path = folder / "screenshots" / shot
            if not path.is_file() or path.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
                missing_evidence.append(row["tc"] + ":" + shot)
    return {"counts": dict(Counter(r["status"] for r in rows)),
            "planned_count": len(cases), "planned_observed": len(cases.keys() & counts.keys()),
            "missing": sorted(cases.keys() - counts.keys()),
            "unexpected": sorted(counts.keys() - cases.keys()),
            "duplicate": sorted(k for k, n in counts.items() if n != 1),
            "bad_req": [r["tc"] for r in rows if cases.get(r["tc"], {}).get("requirement")
                        not in r["req"].split(";")],
            "playwright_count": sum(r["level"] == "Playwright" for r in rows),
            "selenium_count": sum(r["level"] == "Selenium" for r in rows),
            "missing_evidence": missing_evidence,
            "screenshot_count": len(list((folder / "screenshots").glob("*.png")))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    folder = (args.out or ROOT / "reports" / ("ui-check-" + stamp)).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    before = check_prerequisites()
    if not all(before.values()):
        print("Prerequisite mismatch:", [k for k, v in before.items() if not v])
        return 2
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        base_url = f"http://127.0.0.1:{sock.getsockname()[1]}"
    cmd = [sys.executable, "-m", "pytest", "tests/ui", "tests/selenium", "-q", "--tb=short",
           "--junitxml=" + str(folder / "ui.xml"), "--html=" + str(folder / "ui.html"),
           "--self-contained-html", "--browser", "chromium"]
    env = {**os.environ, "BASE_URL": base_url, "PYTHONIOENCODING": "utf-8",
           "ST_UI_EVIDENCE_DIR": str(folder / "screenshots")}
    with (folder / "pytest.log").open("w", encoding="utf-8") as log:
        run = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    print((folder / "pytest.log").read_text(encoding="utf-8", errors="replace"))
    after = check_prerequisites()
    result = {"platform": platform.platform(), "python": platform.python_version(),
              "isolated_base_url": base_url, "pytest_exit_code": run.returncode,
              "prerequisites_before": before, "prerequisites_after": after}
    try:
        result.update(trace(folder))
    except (OSError, ET.ParseError, ValueError) as exc:
        result["trace_error"] = str(exc)
    counts = result.get("counts", {})
    okay = (all(after.values()) and run.returncode in (0, 1) and
            result.get("planned_count") == result.get("planned_observed") == 11 and
            result.get("playwright_count") == 9 and result.get("selenium_count") == 2 and
            not any(result.get(key) for key in ("missing", "unexpected", "duplicate", "bad_req", "missing_evidence")) and
            not counts.get("ERROR") and not counts.get("SKIP") and
            run.returncode == (1 if counts.get("FAIL") else 0))
    result["execution_verified"] = okay
    (folder / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    archive = folder.parent / ("STFinalLab_ui_check_" + stamp + ".zip")
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        for file in sorted(folder.rglob("*")):
            if file.is_file():
                z.write(file, file.relative_to(folder))
    print("Execution verified:", okay, "| actual tests:", counts, "| pytest exit:", run.returncode)
    print("Evidence ZIP:", archive)
    return 0 if okay else 2


if __name__ == "__main__":
    sys.exit(main())
