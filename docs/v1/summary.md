# EduLend – Test Report

**Đề xuất phát hành: NO-GO: REQ-01 không đạt (rủi ro cao); REQ-02 không đạt (rủi ro thấp); REQ-05 không đạt (rủi ro cao); REQ-06 không đạt (rủi ro cao); REQ-07 không đạt (rủi ro vừa); REQ-09 không đạt (rủi ro cao); REQ-10 không đạt (rủi ro vừa); REQ-11 không đạt (rủi ro vừa); REQ-12 không đạt (rủi ro cao)**

## Kết quả theo tầng

| Tầng | Số test | Đạt | Không đạt | Thời gian |
|---|---|---|---|---|
| unit | 134 | 119 | 15 | 0.3 s |
| api | 70 | 60 | 10 | 3.1 s |
| ui | 9 | 8 | 1 | 10.1 s |
| selenium | 2 | 2 | 0 | 11.2 s |

## Requirement Traceability Matrix

| Mã | Requirement | Rủi ro | Unit | API | UI | Selenium | Không đạt | Kết luận |
|---|---|---|---|---|---|---|---|---|
| REQ-01 | Đăng nhập và đăng xuất | cao | 0 | 9 | 0 | 2 | 1 | KHÔNG ĐẠT |
| REQ-02 | Tìm và lọc thiết bị | thấp | 4 | 7 | 3 | 0 | 5 | KHÔNG ĐẠT |
| REQ-03 | Chi tiết và số lượng còn | vừa | 3 | 3 | 0 | 0 | 0 | ĐẠT |
| REQ-04 | Kiểm tra dữ liệu phiếu mượn | cao | 40 | 4 | 1 | 0 | 0 | ĐẠT |
| REQ-05 | Đặt cọc và phí trả trễ | cao | 24 | 4 | 0 | 0 | 5 | KHÔNG ĐẠT |
| REQ-06 | Không mượn quá số lượng còn | cao | 10 | 4 | 0 | 0 | 3 | KHÔNG ĐẠT |
| REQ-07 | Giới hạn 3 thiết bị đang giữ | vừa | 3 | 3 | 0 | 0 | 4 | KHÔNG ĐẠT |
| REQ-08 | Vòng đời phiếu mượn | cao | 30 | 2 | 3 | 0 | 0 | ĐẠT |
| REQ-09 | Phân quyền | cao | 2 | 11 | 1 | 0 | 1 | KHÔNG ĐẠT |
| REQ-10 | Email thông báo | vừa | 7 | 0 | 0 | 0 | 2 | KHÔNG ĐẠT |
| REQ-11 | Ảnh thẻ sinh viên | vừa | 11 | 11 | 1 | 0 | 4 | KHÔNG ĐẠT |
| REQ-12 | Hợp đồng chung của API | cao | 0 | 12 | 0 | 0 | 1 | KHÔNG ĐẠT |

## Test không đạt

| Requirement | Tầng | Test | Thông báo |
|---|---|---|---|
| REQ-05 | unit | test_deposit_and_late_fee[TC-073] | AssertionError: assert 540000 == 500000 |
| REQ-05 | unit | test_deposit_and_late_fee[TC-074] | AssertionError: assert 540000 == 500000 |
| REQ-05 | unit | test_deposit_and_late_fee[TC-076] | AssertionError: assert 520000 == 500000 |
| REQ-05 | unit | test_deposit_and_late_fee[TC-077] | AssertionError: assert 900000 == 500000 |
| REQ-02 | unit | test_name_matching[TC-011-unit] | AssertionError: assert False is True |
| REQ-02 | unit | test_name_matching[TC-012-unit] | AssertionError: assert False is True |
| REQ-10 | unit | test_invalid_review_has_no_email[TC-146] | AssertionError: Expected 'send' to not have been called. Called 1 times. |
| REQ-10 | unit | test_invalid_review_has_no_email[TC-147] | AssertionError: Expected 'send' to not have been called. Called 1 times. |
| REQ-11 | unit | test_high_value_photo[TC-153-unit-truncated-png] | Failed: DID NOT RAISE AppError |
| REQ-11 | unit | test_high_value_photo[TC-153-unit-truncated-jpg] | Failed: DID NOT RAISE AppError |
| REQ-06 | unit | test_available_by_status[TC-087] | assert 2 == 4 |
| REQ-06 | unit | test_last_item_and_release[TC-092-unit] | assert 0 == 1 |
| REQ-07 | unit | test_TC_094_unit_total_three | app.service.AppError: Mỗi sinh viên giữ tối đa 3 thiết bị |
| REQ-07 | unit | test_TC_096_unit_quota_after_cancel | app.service.AppError: Mỗi sinh viên giữ tối đa 3 thiết bị |
| REQ-05 | unit | test_return_fee[TC-073-unit-service] | assert 540000 == 500000 |
| REQ-09 | api | test_TC_136_other_user_read | AssertionError: {"item_id": 5, "item": "Micro không dây", "user": "sv02", "club": true, "quantity": 1, "date": "2027-01-01", "due": "2027-01-04", "pur |
| REQ-11 | api | test_photos[TC-153-api-truncated-png] | AssertionError: {"item_id": 1, "item": "Laptop Dell", "user": "sv01", "club": false, "quantity": 1, "date": "2027-01-01", "due": "2027-01-04", "purpos |
| REQ-11 | api | test_photos[TC-153-api-truncated-jpg] | AssertionError: {"item_id": 1, "item": "Laptop Dell", "user": "sv01", "club": false, "quantity": 1, "date": "2027-01-01", "due": "2027-01-04", "purpos |
| REQ-12 | api | test_TC_164_bad_query | AssertionError: {"error": "Lỗi máy chủ"} |
| REQ-06 | api | test_stock_release[TC-092] | AssertionError |
| REQ-07 | api | test_TC_094_quota_exactly_three | AssertionError: {"error": "Mỗi sinh viên giữ tối đa 3 thiết bị"} |
| REQ-07 | api | test_TC_096_quota_after_cancel | AssertionError: {"error": "Mỗi sinh viên giữ tối đa 3 thiết bị"} |
| REQ-01 | api | test_TC_007_account_lock | assert [401, 401, 401, 423] == [401, 401, 423, 423] |
| REQ-02 | api | test_catalog[TC-011] | assert [] == [1] |
| REQ-02 | api | test_catalog[TC-012] | assert [] == [1] |
| REQ-02 | ui | test_TC_019_unavailable_no_borrow_link[chromium] | AssertionError: Micro cài áo: 0; Máy ảnh: 1; expected 0 links each |
