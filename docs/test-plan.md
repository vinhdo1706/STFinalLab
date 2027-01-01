# Test Plan – EduLend v1

Nguồn: STFinalLab – EduLend (Requirement), mục 1.1–1.7, 2.1 và checklist mục 6; baseline EduLend trong Source Code.zip. Expected lấy từ acceptance criterion, không lấy từ kết quả chạy v1.

| Mục | Nội dung |
|---|---|
| Mục tiêu | Kiểm tra 12 REQ, phát hiện sai lệch nghiệp vụ, hợp đồng API, quyền truy cập, UI; bảo toàn kết quả v1 và xác định điều kiện regression v2. |
| Trong phạm vi | Đăng nhập/đăng xuất; tìm, lọc, chi tiết và tồn kho; lập, hủy, duyệt, từ chối, giao, trả phiếu; đặt cọc/phí trễ; phân quyền; email giả lập; ảnh thẻ; API JSON, lỗi và thời gian tạo phiếu. |
| Ngoài phạm vi | EduRoom, email thật, hệ thống sản xuất, tải lớn, triển khai hosting, chức năng gia hạn chưa thuộc yêu cầu hiện tại. |
| Test level | Unit (rules/service), API (requests), UI (Playwright POM và Selenium WebDriverWait). |
| Test type | Functional, negative, authorization, contract, response time (một request tạo phiếu <500 ms), smoke, exploratory, retest, regression, coverage, mutation. |
| Kỹ thuật | EP, BVA cho REQ-04; decision table cho REQ-05; state transition 6 × 5 cho REQ-08; error guessing cho dữ liệu sai, tách phiên và upload. |
| Môi trường | Windows, VS Code, Python 3.10.11, venv, Chrome/Chromium; ứng dụng local 127.0.0.1:8000; GitHub Actions theo đề. Môi trường CI ghi nhận riêng. Không chạy test vào trang bên ngoài. |
| Dữ liệu | sv01, sv02, sv03, staff; mật khẩu từ TEST_PASSWORD; thiết bị ID 1–7 theo mục 1.1. D là ngày local hiện tại hoặc ngày cố định khi unit inject clock. Dữ liệu giả lập, ảnh JPG/PNG thử nghiệm không chứa thông tin cá nhân; mỗi test reset độc lập, không phụ thuộc thứ tự. |
| Entry criteria | Bản ZIP đúng SHA-256; app/ nguyên trạng; dependency và trình duyệt đã chuẩn bị; hai smoke test đạt; đọc đủ 12 REQ; test case và expected có truy vết; exploratory có ít nhất 2 charter và ghi nhận đủ 30 phút trước khi chốt thiết kế. |
| Exit criteria | v1: thực thi đủ ≥30 unit, ≥30 API, ≥8 Playwright, ≥2 Selenium; đủ 12 REQ trong RTM, ghi lại mọi fail; không yêu cầu v1 xanh. v2: toàn bộ test đạt; 0 defect chưa xử lý làm vi phạm REQ bắt buộc; coverage app.rules ≥95%; ≥5 mutant có kết quả; hai lượt chạy liên tiếp nhất quán; CI đỏ v1/xanh v2; kiểm tra clone sạch và README. Nếu không đạt, ghi NO-GO và lý do. |
| Sản phẩm | Test Plan; thiết kế test; CSV; nhật ký exploratory; mã nguồn test; reports/v1 và v2; defect report; coverage/mutation; Git/CI/PR; PDF và dashboard theo yêu cầu. |

## Rủi ro và thứ tự ưu tiên

| Rủi ro | Requirement | Ưu tiên test | Lý do |
|---|---|---|---|
| Khóa tài khoản hoặc phiên cũ vẫn hoạt động | REQ-01 | Cao | Ngăn truy cập trái phép và tránh khóa nhầm người dùng. |
| Tìm/lọc sai, nút mượn thiết bị hết | REQ-02 | Vừa | Người dùng khó tìm hàng hoặc chọn hàng không thể mượn. |
| Tồn kho không đúng | REQ-03, REQ-06 | Cao | Có thể cấp vượt tồn, đặc biệt chiếc cuối cùng. |
| Chấp nhận phiếu sai hoặc thiếu thông báo lỗi | REQ-04, REQ-11 | Cao | Dữ liệu không hợp lệ ảnh hưởng nghiệp vụ và xác minh HIGH. |
| Tính tiền đặt cọc/phí trễ sai, vượt trần | REQ-05 | Cao | Ảnh hưởng trực tiếp số tiền người dùng chịu. |
| Vượt giới hạn tổng ba thiết bị | REQ-07 | Cao | Cấp phát không công bằng và sai chính sách. |
| Chuyển trạng thái không hợp lệ hoặc hủy nhầm | REQ-08 | Cao | Sai vòng đời, giữ/trả tồn sai và tác động không thể đảo ngược. |
| Xem/hủy phiếu của người khác, gọi chức năng staff | REQ-09 | Cao | Rò rỉ dữ liệu và thay đổi trái phép. |
| Gửi email trùng hoặc lỗi mail làm hỏng duyệt | REQ-10 | Vừa | Thông báo sai, gián đoạn xử lý phiếu. |
| Body/query sai gây 5xx hoặc lộ traceback; phản hồi chậm | REQ-12 | Cao | Gián đoạn API, lộ thông tin và không đạt giới hạn hiệu năng. |

## Thứ tự kiểm thử
1. Smoke và exploratory trên v1; giữ nhật ký quan sát độc lập.
2. Unit: rules, trạng thái, service với đồng hồ stub, mail mock, repo fake.
3. API: status, header, schema, value, time; xác thực, phân quyền, dữ liệu sai và đọc lại sau thao tác.
4. UI: Selenium login; Playwright dropdown, tab mới, xác nhận, upload và luồng sv01/staff đến trả.
5. Lưu report v1 trước khi sửa app; sau đó mới defect, sửa, retest, regression, coverage, mutant và CI xanh.

## Điểm cần làm rõ
- REQ-01: câu “Sai 3 lần liên tiếp → 423, kể cả lần sau nhập đúng” có thể hiểu trả 423 ngay lần sai thứ ba hoặc lần tiếp theo sau ba lần sai. Ghi riêng response lần thứ ba và lần thứ tư đúng mật khẩu; trường hợp test thứ ba ghi rõ cách hiểu nghiêm ngặt, không đổi expected theo actual.
- REQ-04: chọn chuỗi ký tự không có khoảng trắng đầu/cuối để kiểm tra biên độ dài; không suy ra quy định trim mục đích từ code.
- REQ-11: giới hạn 2 MB được dùng là 2.000.000 byte. Ảnh thực nghiệm là ảnh hợp lệ với kích thước đúng; nội dung giả không được coi là ảnh hợp lệ.
- REQ-12: đo thời gian request tạo phiếu thành công, không tính thời gian khởi động server; không diễn giải thành kiểm thử tải.

## Truy vết thiết kế
Xem `test-design.md`, `test-cases.csv` và `exploratory-charters.md`. Trạng thái thực thi và defect chỉ được ghi khi có quan sát thực tế.
