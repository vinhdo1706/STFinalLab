"""Chạy Unit thật, xuất JUnit/HTML và bảng truy vết từ kết quả thực tế."""
import argparse
import csv
import hashlib
import json
import platform
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_prerequisites(root):
    expected = json.loads((root / "tools/unit-prerequisite-hashes.json").read_text(encoding="utf-8"))
    return {name: (root / name).is_file() and hash_file(root / name) == digest
            for name, digest in expected.items()}


def trace(xml, design, output):
    with design.open(encoding="utf-8-sig", newline="") as f:
        cases = {r["id"]: r for r in csv.DictReader(f)}
    planned = {k for k, v in cases.items() if v["level"].lower() == "unit"}
    rows = []
    for case in ET.parse(xml).getroot().iter("testcase"):
        name = case.attrib["name"]
        match = re.search(r"TC[-_](\d{3})", name)
        tc = "TC-" + match.group(1) if match else ""
        req = sorted({p.attrib["value"] for p in case.findall("./properties/property")
                      if p.attrib["name"] == "req"})
        designation = ("sample" if not tc else "planned" if tc in planned and
                       "-unit" not in name else "supporting")
        status, detail = "PASS", ""
        for tag in ("failure", "error", "skipped"):
            el = case.find(tag)
            if el is not None:
                status = {"failure": "FAIL", "error": "ERROR", "skipped": "SKIP"}[tag]
                detail = el.attrib.get("message", "")
                break
        rows.append({"node": case.attrib["classname"] + "::" + name, "req": ";".join(req),
                     "tc": tc, "type": designation, "status": status,
                     "design_expected": cases.get(tc, {}).get("expected", ""),
                     "actual_detail": detail})
    with output.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    count = Counter(r["tc"] for r in rows if r["type"] == "planned")
    bad_req = [r["node"] for r in rows if r["tc"] and
               cases.get(r["tc"], {}).get("requirement") not in r["req"].split(";")]
    return {"counts": dict(Counter(r["status"] for r in rows)),
            "planned_count": len(planned), "planned_observed": len(planned & count.keys()),
            "missing": sorted(planned - count.keys()),
            "duplicate_planned": sorted(k for k, n in count.items() if n != 1),
            "bad_req": bad_req,
            "state_cases": sum(r["type"] == "planned" and r["tc"] in
                               {f"TC-{n:03d}" for n in range(97, 127)} for r in rows),
            "types": dict(Counter(r["type"] for r in rows))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    folder = (args.out or ROOT / "reports" / ("unit-check-" + timestamp)).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    before = check_prerequisites(ROOT)
    if not all(before.values()):
        print("Prerequisite mismatch:", [k for k, v in before.items() if not v])
        return 2
    cmd = [sys.executable, "-m", "pytest", "tests/unit", "-q", "--tb=short",
           "--junitxml=" + str(folder / "unit.xml"),
           "--html=" + str(folder / "unit.html"), "--self-contained-html"]
    with (folder / "pytest.log").open("w", encoding="utf-8") as log:
        run = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                             env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    print((folder / "pytest.log").read_text(encoding="utf-8", errors="replace"))
    after = check_prerequisites(ROOT)
    result = {"platform": platform.platform(), "python": platform.python_version(),
              "pytest_exit_code": run.returncode, "prerequisites_before": before,
              "prerequisites_after": after}
    try:
        result.update(trace(folder / "unit.xml", ROOT / "docs/test-cases.csv",
                            folder / "unit-traceability.csv"))
    except (OSError, ET.ParseError, IndexError) as exc:
        result["trace_error"] = str(exc)
    counts = result.get("counts", {})
    okay = (all(after.values()) and run.returncode in (0, 1) and
            result.get("planned_count") == 94 and result.get("planned_observed") == 94 and
            result.get("state_cases") == 30 and not result.get("missing") and
            not result.get("duplicate_planned") and not result.get("bad_req") and
            not counts.get("ERROR") and not counts.get("SKIP") and
            (run.returncode == (1 if counts.get("FAIL") else 0)))
    result["execution_verified"] = okay
    (folder / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    archive = folder.parent / ("STFinalLab_unit_check_" + timestamp + ".zip")
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        for file in sorted(folder.iterdir()):
            if file.is_file():
                z.write(file, file.name)
    print("Execution verified:", okay, "| actual tests:", counts, "| pytest exit:", run.returncode)
    print("Evidence ZIP:", archive)
    return 0 if okay else 2


if __name__ == "__main__":
    sys.exit(main())
