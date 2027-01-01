# EduLend – Test Report

**Đề xuất phát hành: GO: mọi requirement đều đạt**

## Kết quả theo tầng

| Tầng | Số test | Đạt | Không đạt | Thời gian |
|---|---|---|---|---|
| unit | 134 | 134 | 0 | 0.6 s |
| api | 70 | 70 | 0 | 4.1 s |
| ui | 9 | 9 | 0 | 10.0 s |
| selenium | 2 | 2 | 0 | 11.4 s |

## Requirement Traceability Matrix

| Mã | Requirement | Rủi ro | Unit | API | UI | Selenium | Không đạt | Kết luận |
|---|---|---|---|---|---|---|---|---|
| REQ-01 | Đăng nhập và đăng xuất | cao | 0 | 9 | 0 | 2 | 0 | ĐẠT |
| REQ-02 | Tìm và lọc thiết bị | thấp | 4 | 7 | 3 | 0 | 0 | ĐẠT |
| REQ-03 | Chi tiết và số lượng còn | vừa | 3 | 3 | 0 | 0 | 0 | ĐẠT |
| REQ-04 | Kiểm tra dữ liệu phiếu mượn | cao | 40 | 4 | 1 | 0 | 0 | ĐẠT |
| REQ-05 | Đặt cọc và phí trả trễ | cao | 24 | 4 | 0 | 0 | 0 | ĐẠT |
| REQ-06 | Không mượn quá số lượng còn | cao | 10 | 4 | 0 | 0 | 0 | ĐẠT |
| REQ-07 | Giới hạn 3 thiết bị đang giữ | vừa | 3 | 3 | 0 | 0 | 0 | ĐẠT |
| REQ-08 | Vòng đời phiếu mượn | cao | 30 | 2 | 3 | 0 | 0 | ĐẠT |
| REQ-09 | Phân quyền | cao | 2 | 11 | 1 | 0 | 0 | ĐẠT |
| REQ-10 | Email thông báo | vừa | 7 | 0 | 0 | 0 | 0 | ĐẠT |
| REQ-11 | Ảnh thẻ sinh viên | vừa | 11 | 11 | 1 | 0 | 0 | ĐẠT |
| REQ-12 | Hợp đồng chung của API | cao | 0 | 12 | 0 | 0 | 0 | ĐẠT |

## Test không đạt

| Requirement | Tầng | Test | Thông báo |
|---|---|---|---|
