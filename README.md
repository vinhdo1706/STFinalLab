# EduLend – Software Testing Final Lab

Bài kiểm thử hệ thống mượn thiết bị EduLend. Bộ test sử dụng pytest, requests, Playwright và Selenium; GitHub Actions chạy bốn tầng kiểm thử.

## Môi trường và cài đặt

Cần Python 3.12 (phiên bản CI) hoặc Python 3.10.11 (đã kiểm chứng clean clone trên Windows), Git và Google Chrome. Selenium Manager quản lý ChromeDriver.

Mở PowerShell tại thư mục muốn lưu bài:

```powershell
git clone https://github.com/vinhdo1706/STFinalLab.git
cd STFinalLab
py -3.12 -m venv .venv
# Nếu dùng Python 3.10.11, thay dòng tạo venv bằng: py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
Copy-Item .env.example .env
```

Dùng mật khẩu tài khoản mẫu trong ứng dụng. Không commit .env hoặc mật khẩu cá nhân. Trên Linux/macOS, dùng python3 và .venv/bin/python thay cho đường dẫn Python Windows.

## Chạy ứng dụng và kiểm thử

Để khám phá ứng dụng:

```powershell
.\.venv\Scripts\python.exe -m app.server
```

Truy cập http://127.0.0.1:8000. Dừng server bằng Ctrl+C trước khi chạy test; fixture tự bật/tắt server và reset dữ liệu.

Chạy toàn bộ suite và tạo báo cáo mới tại reports/clone-check (không ghi đè báo cáo lịch sử):

```powershell
$env:ST_UI_EVIDENCE_DIR = Join-Path (Get-Location) 'reports/clone-check/screenshots'
.\.venv\Scripts\python.exe -m utils.report clone-check
.\.venv\Scripts\python.exe tools/check_ci_report.py reports/clone-check
```

Chạy riêng một tầng (unit, api, ui hoặc selenium):

```powershell
.\.venv\Scripts\python.exe -m pytest tests/unit -q
.\.venv\Scripts\python.exe -m pytest tests/unit --cov=app.rules --cov-report=term-missing
.\.venv\Scripts\python.exe -m utils.mutants
```

## Kết quả kiểm thử

| Phiên bản | Tổng | PASS | FAIL | ERROR | SKIP | REQ đạt | Phát hành |
|---|---:|---:|---:|---:|---:|---:|---|
| v1 | 215 | 189 | 26 | 0 | 0 | 3/12 | NO-GO |
| v2 | 215 | 215 | 0 | 0 | 0 | 12/12 | GO (kiểm thử cục bộ) |
| v3 | 248 | 248 | 0 | 0 | 0 | 12/12 | GO (CI) |

v2: 26/26 test thất bại ở v1 đã vượt qua retest; hai lượt regression đều đạt. Statement coverage app.rules 98,36%; mutation 5/5 KILLED.

v3: kiểm thử mở rộng 33 ca về Unicode, JSON, framing HTTP và định dạng ảnh; 205 test case thiết kế, không sửa expected cũ. Retest 33/33 PASS, hai lần regression Unit/API 237/237 PASS, CI 248/248 PASS. Statement coverage app.rules 100% (65/65), mutation 6/6 KILLED. Báo cáo v1/v2 được bảo toàn.

- [Test Plan](docs/test-plan.md), [Test Design](docs/test-design.md), [Test Cases](docs/test-cases.csv)
- [Exploratory Charters](docs/exploratory-charters.md), [Defect Report](docs/defect-report.md)
- [Report v1 và RTM](docs/v1/summary.md), [Dashboard v1](docs/v1/dashboard.html)
- [Report v2 và RTM](docs/v2/summary.md), [Dashboard v2](docs/v2/dashboard.html)
- [Report v3 và RTM](docs/v3/summary.md), [Dashboard v3](docs/v3/dashboard.html), [Defect Report v3](docs/v3/defect-report.md), [Retest](docs/v3/retest.md), [Coverage](docs/v3/coverage.md), [Mutation](docs/v3/mutation.md)
- [So sánh](docs/v2/comparison.csv), [Coverage](docs/v2/coverage.md), [Mutation](docs/v2/mutation.md)

Tải dashboard HTML và mở bằng trình duyệt để xem báo cáo. Kết quả CI và artifact thực tế tại [GitHub Actions](https://github.com/vinhdo1706/STFinalLab/actions). Baseline v1 được lưu tại [tag v1](https://github.com/vinhdo1706/STFinalLab/tree/v1) và [lần chạy CI v1](https://github.com/vinhdo1706/STFinalLab/actions/runs/53134578558).

- [PR #1 đã merge](https://github.com/vinhdo1706/STFinalLab/pull/1)
- [CI PR xanh](https://github.com/vinhdo1706/STFinalLab/actions/runs/53141529947)
- [CI main xanh](https://github.com/vinhdo1706/STFinalLab/actions/runs/53141656904)
- [PR #2](https://github.com/vinhdo1706/STFinalLab/pull/2), [CI RED kiểm thử mở rộng](https://github.com/vinhdo1706/STFinalLab/actions/runs/53217801009), [CI GREEN v3](https://github.com/vinhdo1706/STFinalLab/actions/runs/53218111349).
- Clean clone v2 Windows Python 3.10.11: 215/215 PASS, 12/12 REQ đạt; CI dùng Python 3.12.

## Cấu trúc

- app/: ứng dụng EduLend
- tests/: unit, api, ui, selenium
- api/, pages/, fixtures/, config/, utils/: khung kiểm thử
- data/: dữ liệu test và danh sách yêu cầu
- docs/: thiết kế, defect, báo cáo v1/v2/v3
- .github/workflows/: CI
- reports/: kết quả chạy cục bộ, không đưa vào Git (trừ .gitkeep)
