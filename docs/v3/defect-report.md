# Defect Report – Kiểm thử mở rộng sau EduLend v2

Baseline: commit `c647919dfcc63882e4cb72fd8d12c2480c841af2`. Oracle: FL01 §1.2, REQ-04 và REQ-12. Báo cáo mười lỗi v1 được giữ nguyên tại [Defect Report v1](../defect-report.md).

## DEF-11 — Unicode không hợp lệ làm hỏng trạng thái phiếu
- Severity / Priority: Major / P1; REQ-04, REQ-12.
- Reproduce: Tạo trước một phiếu NORMAL hợp lệ với sv01, item 5, quantity 1. POST phiếu thứ hai với purpose hợp lệ về độ dài nhưng bổ sung high/low surrogate đơn hoặc cặp đảo thứ tự (TC-173–175); đọc GET /api/loans và GET /api/items/5.
- Expected: 400 JSON đối với JSON chứa chuỗi không biểu diễn được bằng UTF-8; dữ liệu giữ nguyên. Gọi trực tiếp service với purpose sai: 422, trường purpose.
- Actual: POST 500, GET loans 500, available giảm từ 3 xuống 2. Unit TC-191/192 không phát hiện purpose sai trên bản cũ.
- Root cause: JSON decoder chấp nhận surrogate đơn, loan_errors chỉ kiểm chiều dài, service lưu phiếu trước khi response UTF-8 được tạo.
- Fix: Kiểm tra dữ liệu JSON trước khi xử lý; kiểm tra khả năng mã hóa UTF-8 của purpose tại tầng nghiệp vụ.
- Retest: TC-173–175, TC-191–192; đối chứng Unicode hợp lệ TC-184–187, TC-193–194.

## DEF-12 — JSON không hợp lệ hoặc không an toàn được chấp nhận
- Severity / Priority: Major / P1; REQ-12.
- Reproduce: Cùng dữ liệu của DEF-11, đưa surrogate vào trường lồng/key, NaN, Infinity, -Infinity, số vượt miền hữu hạn hoặc JSON lồng 1500 cấp (TC-176–182).
- Expected: 400 JSON, không tạo phiếu hoặc giữ thêm thiết bị.
- Actual: 201; tồn kho giảm từ 3 xuống 2. Các kiểm tra đối chứng UTF-8 sai byte và phân quyền đã đạt từ trước.
- Root cause: json.loads không tự loại mọi chuỗi surrogate hay số không hữu hạn; không có giới hạn độ sâu ứng dụng.
- Fix: Duyệt giá trị và key JSON, kiểm tra UTF-8, số hữu hạn, giới hạn độ sâu; lỗi parse/RecursionError trả 400.
- Retest: TC-176–183, TC-188–189, TC-204–205.

## DEF-13 — ID số cực dài gây 500
- Severity / Priority: Major / P1; REQ-12.
- Reproduce: GET /api/items/ theo sau 4500 chữ số 9 (TC-190).
- Expected: 404 JSON.
- Actual: 500 trên Python 3.12.
- Root cause: int() chuyển ID vượt giới hạn số chữ số.
- Fix: Bắt ValueError riêng tại bước chuyển tham số route.
- Retest: TC-190.

## DEF-14 — Framing HTTP sai làm mất hoặc trả sai phản hồi
- Severity / Priority: Major / P1; REQ-12.
- Reproduce: POST /api/login qua HTTPConnection với Content-Length sai, âm, trùng, body ngắn hoặc Transfer-Encoding chunked (TC-195–199).
- Expected: 400 JSON, không traceback.
- Actual: Content-Length không phải số làm mất phản hồi; các trường hợp còn lại không trả 400 đúng dự kiến.
- Root cause: Đọc và chuyển Content-Length trước khung bắt lỗi, không đối chiếu độ dài thực nhận.
- Fix: Kiểm tra header framing và độ dài trước xử lý; đóng kết nối khi dữ liệu không hợp lệ.
- Retest: TC-195–199.

## DEF-15 — Phương thức HTTP không hỗ trợ trả 501 HTML
- Severity / Priority: Major / P1; REQ-12.
- Reproduce: OPTIONS, TRACE, HEAD /api/items (TC-200–202).
- Expected: 405; Content-Type JSON; HEAD không có body theo ngữ nghĩa HTTP.
- Actual: 501, Content-Type HTML.
- Root cause: BaseHTTPRequestHandler mặc định tạo lỗi HTML với phương thức chưa có handler.
- Fix: Trả 405 JSON tại nhánh lỗi 501 của API, không ghi body cho HEAD.
- Retest: TC-200–202.

## Trạng thái kiểm thử cục bộ

33/33 ca bổ sung vượt qua retest sau sửa. DEF-11–DEF-15: retest PASS. CI PR #2: 248/248 PASS, 12/12 REQ đạt. Xem [retest](retest.md) và [RTM](summary.md).
