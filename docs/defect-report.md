# Defect Report – EduLend v1

Nguồn Expected: FL01 §1.2; actual: JUnit v1 Windows, CI v1 run 53134578558. Dòng root cause chỉ phiên bản v1. Trạng thái cuối dựa trên retest.

## DEF-01 — Tổng phí trễ vượt trần

- Requirement: REQ-05
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, chạy test_deposit_and_late_fee với TC-073 (HIGH, thường, 3, trễ 6 ngày), TC-074 (HIGH, CLB, 3, trễ 7 ngày), TC-076 (NORMAL, thường, 2, trễ 26 ngày) và TC-077 (HIGH, thường, 3, trễ 10 ngày). Gọi rules.late_fee với các tham số tương ứng, đối chiếu trần tổng phí. Với TC-073-unit-service: fixture actual_service dùng MemoryRepo sạch, sinh viên sv01, stub 2027-01-01 09:00; seed phiếu BORROWED item 1, số lượng 3, hạn 2026-12-26; gọi review return, kiểm status RETURNED và late_fee.
- Expected: Tổng phí một phiếu tối đa 500.000 đ.
- Root cause: app/rules.py:38, late_fee: áp trần trước khi nhân số lượng.
- Severity / Priority: Major / P1 — Ảnh hưởng trực tiếp số tiền người dùng.
- Fix: Áp trần cho tổng phí sau phép nhân.
- Actual và test phát hiện:
  - `unit: tests.unit.test_business_rules::test_deposit_and_late_fee[TC-073]` — AssertionError: assert 540000 == 500000
  - `unit: tests.unit.test_business_rules::test_deposit_and_late_fee[TC-074]` — AssertionError: assert 540000 == 500000
  - `unit: tests.unit.test_business_rules::test_deposit_and_late_fee[TC-076]` — AssertionError: assert 520000 == 500000
  - `unit: tests.unit.test_business_rules::test_deposit_and_late_fee[TC-077]` — AssertionError: assert 900000 == 500000
  - `unit: tests.unit.test_service_loans::test_return_fee[TC-073-unit-service]` — assert 540000 == 500000
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-02 — Tìm kiếm phân biệt hoa thường

- Requirement: REQ-02
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, gọi rules.match_name với tên Laptop Dell và lần lượt từ khóa laptop, hai khoảng trắng + LaPtOp + hai khoảng trắng (TC-011-unit, TC-012-unit). Với API, dùng guest sạch, dữ liệu search_cases.json TC-011/012; GET /api/items với q tương ứng, kiểm JSON 200, danh sách id [1] và total=1.
- Expected: Tìm không phân biệt hoa thường, bỏ khoảng trắng hai đầu.
- Root cause: app/rules.py:54, match_name: so sánh trực tiếp chuỗi.
- Severity / Priority: Major / P2 — Người dùng bỏ sót thiết bị.
- Fix: Dùng casefold cho tên và từ khóa.
- Actual và test phát hiện:
  - `unit: tests.unit.test_business_rules::test_name_matching[TC-011-unit]` — AssertionError: assert False is True
  - `unit: tests.unit.test_business_rules::test_name_matching[TC-012-unit]` — AssertionError: assert False is True
  - `api: tests.api.test_login_and_catalog::test_catalog[TC-011]` — assert [] == [1]
  - `api: tests.api.test_login_and_catalog::test_catalog[TC-012]` — assert [] == [1]
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-03 — Gửi email khi thao tác không được phép

- Requirement: REQ-10
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, dùng isolated_service (FakeRepo sạch, fixed_now 2027-01-01 09:00), mail_mock spec Mailer; seed phiếu sv01 item 5, số lượng 2 lần lượt APPROVED và RETURNED. Gọi review(id, approve, recipient@edu.test) cho TC-146 hoặc review(id, reject, recipient@edu.test) cho TC-147; kiểm AppError 409, bản ghi không đổi và send.assert_not_called().
- Expected: 409, trạng thái không đổi, không gửi email.
- Root cause: app/service.py:124–126, review: notify trước change.
- Severity / Priority: Major / P1 — Thông báo sai kết quả nghiệp vụ.
- Fix: Chỉ gửi email sau khi change thành công.
- Actual và test phát hiện:
  - `unit: tests.unit.test_notifications::test_invalid_review_has_no_email[TC-146]` — AssertionError: Expected 'send' to not have been called. Called 1 times.
  - `unit: tests.unit.test_notifications::test_invalid_review_has_no_email[TC-147]` — AssertionError: Expected 'send' to not have been called. Called 1 times.
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-04 — Ảnh cắt cụt vẫn được chấp nhận

- Requirement: REQ-11
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, fixture actual_service sạch, sv01, ngày cố định 2027-01-01. TC-153-unit-truncated-png/jpg: tạo card.png từ b'\x89PNG' hoặc card.jpg từ b'\xff\xd8\xff', mã hóa Base64. Dùng loan_data(item_id=1, quantity=1, days=3, date_offset=0, purpose='Mượn thiết bị học tập', photo=payload); gọi create, kiểm 422, fields.photo, repo không có phiếu. API TC-153-api-truncated-png/jpg dùng account sv01 với fresh reset, file.png/file.jpg cùng byte; POST /api/loans, kiểm 422 JSON fields.photo rồi GET /api/loans total=0, items=[].
- Expected: 422 và fields.photo; không tạo phiếu.
- Root cause: app/rules.py:75–80, photo_error: chỉ kiểm tra vài byte đầu.
- Severity / Priority: Major / P1 — Bỏ qua điều kiện xác minh thẻ.
- Fix: Kiểm tra kích thước, định dạng, cấu trúc và giải mã bằng Pillow.
- Actual và test phát hiện:
  - `unit: tests.unit.test_photos::test_high_value_photo[TC-153-unit-truncated-png]` — Failed: DID NOT RAISE AppError
  - `unit: tests.unit.test_photos::test_high_value_photo[TC-153-unit-truncated-jpg]` — Failed: DID NOT RAISE AppError
  - `api: tests.api.test_bad_requests::test_photos[TC-153-api-truncated-png]` — AssertionError: {"item_id": 1, "item": "Laptop Dell", "user": "sv01", "club": false, "quantity": 1, "date": "2027-01-01", "due": "2027-01-04", "purpose": "Mượn thiết bị học tập", "late_fee": 0, "deposit": 500000, "status": "REQUESTED", "id": 1}
  - `api: tests.api.test_bad_requests::test_photos[TC-153-api-truncated-jpg]` — AssertionError: {"item_id": 1, "item": "Laptop Dell", "user": "sv01", "club": false, "quantity": 1, "date": "2027-01-01", "due": "2027-01-04", "purpose": "Mượn thiết bị học tập", "late_fee": 0, "deposit": 500000, "status": "REQUESTED", "id": 1}
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-05 — Phiếu bị từ chối vẫn giữ tồn kho

- Requirement: REQ-06
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, TC-087: actual_service/MemoryRepo sạch, seed REJECTED của sv01, item 5 stock=4, quantity=2; đọc item(5), expected available=4. TC-092-unit: sv01 tạo phiếu item 6 stock=1, quantity=1, nhận hôm nay, 3 ngày; kiểm available=0; review reject; kiểm status REJECTED và available=1. API TC-092: fresh reset, sv01 POST /api/loans item 6, quantity=1; staff reject (200); sv01 GET lại phiếu để kiểm REJECTED; GET /api/items/6 để kiểm available=1.
- Expected: Phiếu REJECTED không giữ thiết bị.
- Root cause: app/service.py:45, holding: thiếu loại REJECTED.
- Severity / Priority: Major / P1 — Tồn sai, từ chối mượn hợp lệ.
- Fix: Chỉ giữ REQUESTED, APPROVED, BORROWED.
- Actual và test phát hiện:
  - `unit: tests.unit.test_service_loans::test_available_by_status[TC-087]` — assert 2 == 4
  - `unit: tests.unit.test_service_loans::test_last_item_and_release[TC-092-unit]` — assert 0 == 1
  - `api: tests.api.test_loan_business::test_stock_release[TC-092]` — AssertionError
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-06 — Từ chối tổng đúng 3 thiết bị

- Requirement: REQ-07
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, TC-094 unit/API: sv01 trên kho sạch, tạo item 5 quantity=2 rồi item 6 quantity=1, ngày nhận hôm nay, 3 ngày; kiểm cả hai tạo thành công và tổng giữ=3. TC-096-unit: seed REQUESTED item 6 quantity=1, sv01 hủy rồi tạo item 5 quantity=3. TC-096 API: sv01 tạo item 5 quantity=2, hủy và đọc lại CANCELLED, tạo item 5 quantity=3, đọc danh sách và cộng chỉ trạng thái giữ; expected tổng 3.
- Expected: Cho phép tổng bằng 3, từ chối khi lớn hơn 3.
- Root cause: app/service.py:76, create: >= MAX_ITEMS.
- Severity / Priority: Major / P1 — Vi phạm giới hạn được phép.
- Fix: Đổi thành > MAX_ITEMS.
- Actual và test phát hiện:
  - `unit: tests.unit.test_service_loans::test_TC_094_unit_total_three` — app.service.AppError: Mỗi sinh viên giữ tối đa 3 thiết bị
  - `unit: tests.unit.test_service_loans::test_TC_096_unit_quota_after_cancel` — app.service.AppError: Mỗi sinh viên giữ tối đa 3 thiết bị
  - `api: tests.api.test_loan_business::test_TC_094_quota_exactly_three` — AssertionError: {"error": "Mỗi sinh viên giữ tối đa 3 thiết bị"}
  - `api: tests.api.test_loan_business::test_TC_096_quota_after_cancel` — AssertionError: {"error": "Mỗi sinh viên giữ tối đa 3 thiết bị"}
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-07 — Sinh viên đọc được phiếu của người khác

- Requirement: REQ-09
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, dùng hai HTTP session tách biệt sau fresh reset. Đăng nhập sv02 (CLB) và sv01, sv02 tạo item 5 quantity=1, nhận hôm nay, mượn 3 ngày, mục đích mặc định; kiểm phiếu REQUESTED 201 và đọc lại của chủ. Từ session sv01 GET /api/loans/{id} của sv02 (TC-136), kiểm 403 JSON ERROR, không trả dữ liệu phiếu.
- Expected: 403, không lộ dữ liệu phiếu.
- Root cause: app/server.py:176–177, loan_get: thiếu kiểm tra chủ sở hữu.
- Severity / Priority: Critical / P1 — Rò thông tin người khác.
- Fix: Kiểm tra STAFF hoặc username chủ phiếu.
- Actual và test phát hiện:
  - `api: tests.api.test_access_control::test_TC_136_other_user_read` — AssertionError: {"item_id": 5, "item": "Micro không dây", "user": "sv02", "club": true, "quantity": 1, "date": "2027-01-01", "due": "2027-01-04", "purpose": "Mượn thiết bị học tập", "late_fee": 0, "deposit": 50000, "status": "REQUESTED", "id": 1}
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-08 — Tham số available sai gây HTTP 500

- Requirement: REQ-12
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, fresh reset, dùng guest chưa đăng nhập; GET /api/items?available=abc (TC-164). Kiểm status thuộc 4xx, JSON theo ERROR schema và không có traceback.
- Expected: 4xx JSON, không traceback.
- Root cause: app/server.py:157, items: int() nhận chuỗi sai.
- Severity / Priority: Major / P1 — Lỗi client bị xử lý như lỗi server.
- Fix: Validate giá trị trước khi lọc, trả 422.
- Actual và test phát hiện:
  - `api: tests.api.test_bad_requests::test_TC_164_bad_query` — AssertionError: {"error": "Lỗi máy chủ"}
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-09 — Lần sai thứ ba chưa trả 423

- Requirement: REQ-01
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, fresh reset, guest mới; gọi POST /api/login cho sv03 với mật khẩu thử sai ba lần liên tiếp, rồi mật khẩu mẫu đúng từ settings (TC-007). Ghi đủ bốn response; kiểm schema ERROR, 4xx và dãy status [401, 401, 423, 423].
- Expected: 401, 401, 423, 423 (cách hiểu nghiêm ngặt trong test plan).
- Root cause: app/server.py:139–141, login: kiểm tra khóa trước tăng bộ đếm.
- Severity / Priority: Major / P1 — Phản hồi khóa trễ một lần.
- Fix: Sau khi tăng bộ đếm, kiểm tra ngưỡng ngay.
- Actual và test phát hiện:
  - `api: tests.api.test_login_and_catalog::test_TC_007_account_lock` — assert [401, 401, 401, 423] == [401, 401, 423, 423]
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.

## DEF-10 — Thiết bị hết vẫn có link Mượn

- Requirement: REQ-02
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: Trên v1, fresh UI context, mở CatalogPage, xác nhận 7 thiết bị, tìm không lọc. Định vị card Micro cài áo (Ngừng cho mượn) và Máy ảnh (Hết thiết bị); chụp ảnh trước assertion, đếm link Mượn tương ứng của hai card (TC-019). Expected cặp (0, 0).
- Expected: Không link Mượn nếu hết hoặc ngừng cho mượn.
- Root cause: app/web.py:47, HOME: chỉ kiểm tra active.
- Severity / Priority: Minor / P2 — Giao diện mời thao tác không khả dụng.
- Fix: Thêm điều kiện available > 0.
- Actual và test phát hiện:
  - `ui: tests.ui.test_catalog::test_TC_019_unavailable_no_borrow_link[chromium]` — AssertionError: Micro cài áo: 0; Máy ảnh: 1; expected 0 links each
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.
