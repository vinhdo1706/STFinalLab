"""Validate actual XML results independently of the supplied report generator."""
import argparse
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

LAYERS = ("unit", "api", "ui", "selenium")
MINIMUM = dict(zip(LAYERS, (30, 30, 8, 2)))


def read_cases(xml_path):
    rows = []
    for case in ET.parse(xml_path).iter("testcase"):
        name = case.get("name", "")
        cls = case.get("classname", "")
        props = case.findall("./properties/property")
        req = sorted({p.get("value") for p in props if p.get("name") == "req"})
        state, message = "PASS", ""
        for tag, status in (("error", "ERROR"), ("failure", "FAIL"), ("skipped", "SKIP")):
            element = case.find(tag)
            if element is not None:
                state, message = status, element.get("message", "")
                break
        rows.append({"node": cls + "::" + name, "status": state, "req": req,
                     "seconds": float(case.get("time", "0")), "message": message,
                     "screenshots": [p.get("value") for p in props if p.get("name") == "screenshot"]})
    return rows


def inspect_report(folder, project):
    reqs = list(csv.DictReader((project / "data/requirements.csv").open(encoding="utf-8-sig")))
    expected_reqs = {f"REQ-{i:02d}" for i in range(1, 13)}
    issues = []
    if len(reqs) != 12 or {r["id"] for r in reqs} != expected_reqs:
        issues.append("Requirement register is not exactly REQ-01 to REQ-12")
    all_rows = []
    by_layer = {}
    for layer in LAYERS:
        try:
            rows = read_cases(folder / f"{layer}.xml")
        except (OSError, ET.ParseError, ValueError) as exc:
            issues.append(f"{layer}: {exc}")
            rows = []
        counts = Counter(r["status"] for r in rows)
        by_layer[layer] = dict(counts)
        if len(rows) < MINIMUM[layer] or counts["ERROR"] or counts["SKIP"]:
            issues.append(f"{layer}: insufficient tests or ERROR/SKIP")
        for row in rows:
            row["layer"] = layer
            if not row["node"].startswith("tests." + layer + "."):
                issues.append("Wrong layer: " + row["node"])
            if not row["req"] or not set(row["req"]) <= expected_reqs:
                issues.append("Missing/unknown REQ: " + row["node"])
            if layer in ("ui", "selenium"):
                pics = row["screenshots"]
                if not pics or any(not (folder / "screenshots" / pic).is_file()
                        or (folder / "screenshots" / pic).read_bytes()[:8] != b"\x89PNG\r\n\x1a\n"
                        for pic in pics):
                    issues.append("Missing screenshot: " + row["node"])
        if not (folder / f"{layer}.html").is_file():
            issues.append("Missing HTML: " + layer)
        all_rows.extend(rows)
    nodes = Counter(r["node"] for r in all_rows)
    if any(n != 1 for n in nodes.values()):
        issues.append("Duplicate test nodes")
    if {r for row in all_rows for r in row["req"]} != expected_reqs:
        issues.append("Incomplete RTM coverage")
    if not all((folder / x).is_file() for x in ("summary.md", "dashboard.html")):
        issues.append("Missing official report output")
    counts = dict(Counter(r["status"] for r in all_rows))
    return {"issues": issues, "counts": counts, "by_layer": by_layer, "rows": all_rows,
            "requirements": reqs, "complete": not issues}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    result = inspect_report(args.report.resolve(), Path(__file__).resolve().parents[1])
    print(json.dumps({k: v for k, v in result.items() if k not in ("rows", "requirements")},
                     ensure_ascii=False, indent=2))
    # A valid red report has completed tests with FAIL; report command itself exits 1.
    return 0 if result["complete"] else 2


if __name__ == "__main__":
    sys.exit(main())
