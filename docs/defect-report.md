# Defect Report – EduLend v1

Nguồn Expected: FL01 §1.2; actual: JUnit v1 Windows, CI v1 run 53134578558. Dòng root cause chỉ phiên bản v1. Trạng thái cuối dựa trên retest.

## DEF-01 — Tổng phí trễ vượt trần

- Requirement: REQ-05
- Môi trường: EduLend v1, Windows; CI Ubuntu.
- Reproduce: dữ liệu gốc hoặc fixture reset; Tính phí HIGH 3 thiết bị trễ 6 hoặc 10 ngày, NORMAL 2 thiết bị trễ 26 ngày; hoặc trả phiếu đã mượn.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; Tìm Laptop Dell bằng laptop hoặc '  LaPtOp  '.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; Phiếu ở trạng thái không cho phép duyệt/từ chối; staff yêu cầu chuyển trạng thái.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; sv01 gửi phiếu HIGH với ảnh chỉ có header PNG/JPG.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; Tạo phiếu rồi reject, xem available hoặc mượn chiếc cuối.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; sv01 gửi phiếu khiến tổng đang giữ đúng 3; hoặc hủy rồi mượn tiếp.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; sv02 tạo phiếu, sv01 GET /api/loans/{id} của sv02.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; GET /api/items?available=abc.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; sv03 nhập sai 3 lần, rồi nhập đúng.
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
- Reproduce: dữ liệu gốc hoặc fixture reset; Mở trang danh sách, xem Máy ảnh (available=0).
- Expected: Không link Mượn nếu hết hoặc ngừng cho mượn.
- Root cause: app/web.py:47, HOME: chỉ kiểm tra active.
- Severity / Priority: Minor / P2 — Giao diện mời thao tác không khả dụng.
- Fix: Thêm điều kiện available > 0.
- Actual và test phát hiện:
  - `ui: tests.ui.test_catalog::test_TC_019_unavailable_no_borrow_link[chromium]` — AssertionError: Micro cài áo: 0; Máy ảnh: 1; expected 0 links each
- Retest: các test nêu trên; regression toàn bộ bốn tầng.
- Trạng thái: Retest PASS; regression hai lượt PASS trên v2. Kết quả CI: xem GitHub Actions.
