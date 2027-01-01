# Testing Framework – EduLend

## Cấu hình và isolation

- `config/settings.py` đọc TEST_ENV, BASE_URL, TEST_PASSWORD từ .env hoặc môi trường CI; cấu hình local có timeout 5 giây, CI 15 giây.
- Fixture `server` có session scope, tạo tiến trình server test-mode và dừng khi kết thúc; fixture `fresh` có function scope, reset dữ liệu trước mỗi test. Giữ cả cơ chế polling được giảng viên cấp; không thêm sleep vào test tự viết.
- `guest`, `an`, `binh`, `staff` dùng các LendApi riêng; `open_as` dùng browser context riêng. Không tái sử dụng đăng nhập giữa test.
- `verify_framework.py` tạo bản sao tạm với cổng localhost riêng; không reset server exploratory hoặc sửa code ứng dụng đang chạy.

## API

`LendApi`: login/logout, items/item, lend/loans/loan, act. Lời gọi raw `call` dùng cho dữ liệu không hợp lệ (ví dụ available=abc, body sai kiểu). Không gọi api.items cho kiểu available sai, vì helper chủ đích nhận boolean. `api/schemas.py` mô tả JSON response; `assert_response` kiểm tra status, content type/headers, schema, value và thời gian nếu được chỉ định. Chỉ áp dụng ngưỡng 500 ms cho tạo phiếu thành công theo REQ-12; kiểm tra Location, session header và đọc lại dữ liệu tại test phù hợp.

## Data

`utils.factory.loan_data` dựng dict mới mỗi lần, có thể inject ngày cố định cho unit hoặc sử dụng ngày hệ thống tại API/UI. `photo_data` chuyển ảnh thử nghiệm thành payload base64. Không dùng ảnh thẻ thật. `data/loan_validation.json` và `data/search_cases.json` có tên ca, mã TC và expected theo FL01, dùng với `utils.data_loader.load_cases`. Test triển khai ở công việc tiếp theo.

## UI

- Playwright: LoginPage, CatalogPage, ItemPage, LoansPage, StaffPage; dùng label, role, data-testid; có dropdown, popup, upload, dialog và hành động theo từng dòng phiếu.
- Selenium: SeleniumLoginPage dùng WebDriverWait, không sleep.
- Fixture browser/driver/open_as gốc giữ nguyên. Việc xác nhận runtime Chrome và Chromium trên Windows thuộc bước nghiệm thu framework trước khi triển khai suite chính thức.

## Report / RTM

`pytest.mark.req("REQ-xx")` được hook trong conftest gốc chuyển vào JUnit XML, `utils.report` gốc tổng hợp per-layer HTML/XML và ma trận 12 REQ. Kết quả framework-check chỉ kiểm chứng đường đi này, không phải report v1. `tools/check_report.py` kiểm tra tối thiểu 30 Unit, 30 API, 8 Playwright, 2 Selenium, marker đúng, đủ 12 REQ, không bỏ sót tầng hoặc file; v1 cho phép assertion fail, v2 phải dùng --require-green. Không chỉ tin exit code report.py, vì báo cáo thiếu tầng có thể ghi NO-GO nhưng exit 0.

Ví dụ sau khi suite thực sự được thực thi (chưa chạy ở đợt này):

    python -m utils.report v1
    python tools/check_report.py reports/v1

    python -m utils.report v2
    python tools/check_report.py reports/v2 --require-green

Report v1 và CI đỏ phải được bảo toàn trước khi sửa app/.
