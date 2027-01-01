"""Chạy các tầng test rồi lập RTM, dashboard và đề xuất phát hành.

    python -m utils.report v1            chạy đủ 4 tầng, kết quả trong reports/v1
    python -m utils.report ci --no-run   chỉ tổng hợp các file XML đã có
"""
import csv
import html
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

from config.settings import ROOT

LAYERS = ("unit", "api", "ui", "selenium")


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    for layer in LAYERS:
        (out / f"{layer}.xml").unlink(missing_ok=True)       # không để kết quả cũ lẫn vào
        subprocess.run([sys.executable, "-m", "pytest", f"tests/{layer}", "-q", "--tb=short", "--no-header",
                        f"--junitxml={out / (layer + '.xml')}", f"--html={out / (layer + '.html')}",
                        "--self-contained-html"], cwd=ROOT)


def read(out):
    """Trả về (mỗi requirement: Counter theo tầng và 'bad', tổng theo tầng, danh sách lỗi)."""
    by_req, by_layer, failures = defaultdict(Counter), {}, []
    for layer in LAYERS:
        file = out / f"{layer}.xml"
        if not file.exists():
            continue
        count = by_layer[layer] = Counter()
        for case in ET.parse(file).iter("testcase"):
            node = next((case.find(t) for t in ("failure", "error", "skipped") if case.find(t) is not None), None)
            count["total"] += 1
            count["bad"] += node is not None
            count["ms"] += round(1000 * float(case.get("time", 0)))
            reqs = [p.get("value") for p in case.iter("property") if p.get("name") == "req"]
            for req in reqs:
                by_req[req][layer] += 1
                by_req[req]["bad"] += node is not None
            if node is not None:
                message = (node.get("message") or node.tag).splitlines()[0][:150]
                failures.append([" ".join(reqs), layer, case.get("name"), message])
    return by_req, by_layer, failures


def summarize(out):
    by_req, by_layer, failures = read(out)
    with open(ROOT / "data/requirements.csv", encoding="utf-8") as f:
        reqs = list(csv.DictReader(f))
    rtm, blockers = [], [f"chưa chạy tầng {x}" for x in LAYERS if x not in by_layer]
    for r in reqs:
        c = by_req[r["id"]]
        total = sum(c[x] for x in LAYERS)
        result = "CHƯA TEST" if not total else "KHÔNG ĐẠT" if c["bad"] else "ĐẠT"
        if result != "ĐẠT":
            blockers.append(f"{r['id']} {result.lower()} (rủi ro {r['risk']})")
        rtm.append([r["id"], r["name"], r["risk"], *(c[x] for x in LAYERS), c["bad"], result])
    layers = [[x, c["total"], c["total"] - c["bad"], c["bad"], f"{c['ms'] / 1000:.1f} s"]
              for x, c in by_layer.items()]
    decision = "NO-GO: " + "; ".join(blockers) if blockers else "GO: mọi requirement đều đạt"
    tables = [("Kết quả theo tầng", ["Tầng", "Số test", "Đạt", "Không đạt", "Thời gian"], layers),
              ("Requirement Traceability Matrix",
               ["Mã", "Requirement", "Rủi ro", "Unit", "API", "UI", "Selenium", "Không đạt", "Kết luận"], rtm),
              ("Test không đạt", ["Requirement", "Tầng", "Test", "Thông báo"], failures)]
    write(out, decision, tables)
    return decision, sum(c["bad"] for c in by_layer.values())


def write(out, decision, tables):
    lines, parts = ["# EduLend – Test Report", "", f"**Đề xuất phát hành: {decision}**"], []
    for title, head, rows in tables:
        lines += ["", f"## {title}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        lines += ["| " + " | ".join(str(v).replace("|", "/") for v in row) + " |" for row in rows]
        body = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in row) + "</tr>" for row in rows)
        parts.append(f"<h2>{title}</h2><table><tr>{''.join(f'<th>{h}</th>' for h in head)}</tr>{body}</table>")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    color = "#A8322A" if decision.startswith("NO") else "#1E6B34"
    page = "".join(parts).replace("<td>ĐẠT<", "<td class=ok>ĐẠT<").replace("<td>KHÔNG ĐẠT<", "<td class=bad>KHÔNG ĐẠT<")
    (out / "dashboard.html").write_text(
        f"""<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><title>EduLend – Test Report</title><style>
body{{font:14px Arial;margin:28px;color:#14233C}}table{{border-collapse:collapse;width:100%}}h1,h2{{color:#17385F}}
td,th{{border:1px solid #CBD5E1;padding:6px 8px;text-align:left}}th{{background:#16385E;color:#fff}}
.ok{{color:#1E6B34;font-weight:700}}.bad{{color:#A8322A;font-weight:700}}
.go{{background:{color};color:#fff;padding:12px 16px;border-radius:8px;font-size:16px}}</style>
<h1>EduLend – Test Report</h1><p class="go">{html.escape(decision)}</p>{page}</html>""", encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")                 # Windows in được tiếng Việt
    folder = ROOT / "reports" / (sys.argv[1] if len(sys.argv) > 1 else "latest")
    if "--no-run" not in sys.argv:
        run(folder)
    result, bad = summarize(folder)
    print(f"\n{result}\nBáo cáo: {folder.relative_to(ROOT)}/dashboard.html")
    sys.exit(1 if bad else 0)
