# Thiết kế test – EduLend

Nguồn oracle: FL01, mục 1.2. D là ngày hiện tại theo đồng hồ local hoặc ngày cố định trong unit test. Với mỗi biên REQ-04 chỉ thay một trường, các trường khác hợp lệ; kiểm tra tổng hợp lỗi riêng. Case hợp lệ của unit có nghĩa validation chấp nhận, chưa khẳng định nghiệp vụ tồn/quota.

## EP và BVA – REQ-04

| Trường | EP hợp lệ | EP không hợp lệ | Biên kiểm tra và oracle |
|---|---|---|---|
| quantity | Số nguyên 1–3 | <1, >3, thiếu, string, bool, số thực | 0 lỗi; 1 đúng; 2 đúng; 3 đúng; 4 lỗi |
| date | D đến D+7 | Trước D, sau D+7, sai định dạng, thiếu | D−1 lỗi; D đúng; D+1 đúng; D+6 đúng; D+7 đúng; D+8 lỗi |
| days | Số nguyên 1–14 | <1, >14, thiếu, string, bool, số thực | 0 lỗi; 1 đúng; 2 đúng; 13 đúng; 14 đúng; 15 lỗi |
| purpose | Chuỗi dài 10–200 | <10, >200, không phải chuỗi, thiếu | 9 lỗi; 10 đúng; 11 đúng; 199 đúng; 200 đúng; 201 lỗi |

Hợp lệ: không có lỗi trường; API đủ điều kiện trả 201, due = date + days. Không hợp lệ: 422 fields đúng các trường sai, không tạo phiếu. Thiết bị ngừng cho mượn: 409 sau khi dữ liệu hợp lệ. Kiểm tra thứ tự 401 → 403 → 400 → 404 → 422 → 409.

## Decision table – REQ-05

Cọc = đơn giá × quantity × hệ số CLB (0,5 hoặc 1). Phí = min(500.000, đơn giá trễ × quantity × max(0, late_days − số ngày miễn)). Trần cho cả phiếu, không phải mỗi thiết bị. Đơn giá cọc HIGH 500.000, NORMAL 100.000; đơn giá trễ HIGH 30.000, NORMAL 10.000. Các giá trị dưới đây tính độc lập từ REQ; đơn vị đồng.

| Rule | Level | CLB | SL | Ngày trễ | Cọc | Phí |
|---|---|---|---:|---:|---:|---:|
| DT-01 | HIGH | Không | 2 | -1 | 1,000,000 | 0 |
| DT-02 | HIGH | Không | 2 | 0 | 1,000,000 | 0 |
| DT-03 | HIGH | Không | 2 | 1 | 1,000,000 | 60,000 |
| DT-04 | HIGH | Có | 2 | 1 | 500,000 | 0 |
| DT-05 | HIGH | Có | 2 | 2 | 500,000 | 60,000 |
| DT-06 | NORMAL | Không | 2 | 2 | 200,000 | 40,000 |
| DT-07 | NORMAL | Có | 2 | 2 | 100,000 | 20,000 |
| DT-08 | NORMAL | Có | 2 | 0 | 100,000 | 0 |
| DT-09 | HIGH | Không | 3 | 5 | 1,500,000 | 450,000 |
| DT-10 | HIGH | Không | 3 | 6 | 1,500,000 | 500,000 |
| DT-11 | HIGH | Có | 3 | 7 | 750,000 | 500,000 |
| DT-12 | NORMAL | Không | 2 | 25 | 200,000 | 500,000 |
| DT-13 | NORMAL | Không | 2 | 26 | 200,000 | 500,000 |
| DT-14 | HIGH | Không | 3 | 10 | 1,500,000 | 500,000 |
| DT-15 | NORMAL | Có | 1 | 1 | 50,000 | 0 |
| DT-16 | NORMAL | Không | 1 | -1 | 100,000 | 0 |

## State transition – REQ-08 (6 × 5)

Ô hợp lệ ghi trạng thái mới; ô 409 giữ nguyên trạng thái. Unit next_status trả None khi không hợp lệ; kiểm tra API/service 409 và state không đổi. Bảng giả định chủ phiếu gọi cancel hoặc STAFF gọi bốn action còn lại, đã xác thực.

| Trạng thái | approve | reject | cancel | handover | return |
|---|---|---|---|---|---|
| REQUESTED | APPROVED | REJECTED | CANCELLED | 409 | 409 |
| APPROVED | 409 | 409 | CANCELLED | BORROWED | 409 |
| BORROWED | 409 | 409 | 409 | 409 | RETURNED |
| REJECTED | 409 | 409 | 409 | 409 | 409 |
| CANCELLED | 409 | 409 | 409 | 409 | 409 |
| RETURNED | 409 | 409 | 409 | 409 | 409 |

Tổng 30 tổ hợp: 6 hợp lệ, 24 không hợp lệ. Dialog hủy: dismiss giữ nguyên, accept thực hiện hủy nếu trạng thái cho phép.

## Truy vết 12 REQ

| REQ | Oracle tóm tắt |
|---|---|
| REQ-01 | Đăng nhập đúng 200 + cookie, sai 401, thiếu 422, khóa 423; logout vô hiệu phiên. |
| REQ-02 | Tên không phân biệt hoa thường, trim; kết hợp lọc; category lạ 422, không link khi hết/ngừng, Quy định tab mới. |
| REQ-03 | Chi tiết 200, không có 404; available = stock − holding. |
| REQ-04 | Bốn trường hợp lệ, đủ fields sai 422, due đúng, inactive 409. |
| REQ-05 | Cọc, phí, CLB, ngày miễn, trần cả phiếu. |
| REQ-06 | Giữ tồn chỉ REQUESTED/APPROVED/BORROWED, quá tồn 409. |
| REQ-07 | Tổng holding ≤3 trên nhiều phiếu; vượt 409. |
| REQ-08 | 6 chuyển hợp lệ, 24 không hợp lệ; dialog hủy. |
| REQ-09 | 401/403, quyền sở hữu phiếu, student /staff về trang chủ. |
| REQ-10 | Mỗi approve/reject thành công một email, lỗi 409/giao/trả không gửi; OSError không hỏng duyệt. |
| REQ-11 | HIGH yêu cầu JPG/PNG thực, ≤2.000.000 byte; sai 422 photo. |
| REQ-12 | JSON, sai body/query/type 4xx, không traceback, tạo <500 ms. |

## RTM thiết kế (chưa phải RTM thực thi)

| REQ | ID test case | Số ca |
|---|---|---:|
| REQ-01 | TC-001 – TC-010 | 10 |
| REQ-02 | TC-011 – TC-020 | 10 |
| REQ-03 | TC-021 – TC-023 | 3 |
| REQ-04 | TC-024 – TC-063 | 40 |
| REQ-05 | TC-064 – TC-083 | 20 |
| REQ-06 | TC-084 – TC-093 | 10 |
| REQ-07 | TC-094 – TC-096 | 3 |
| REQ-08 | TC-097 – TC-131 | 35 |
| REQ-09 | TC-132 – TC-143 | 12 |
| REQ-10 | TC-144 – TC-150 | 7 |
| REQ-11 | TC-151 – TC-160 | 10 |
| REQ-12 | TC-161 – TC-172 | 12 |

Oracle chung: API trả JSON cho toàn bộ response; khi lỗi kiểm tra không có traceback; đọc lại trạng thái/tồn sau các thao tác làm thay đổi dữ liệu. Mọi test độc lập, không ghi mật khẩu vào test.

## Bổ sung kiểm thử biên sau v2

TC-173–TC-205 mở rộng bộ thiết kế gốc TC-001–TC-172, không thay đổi expected cũ.
- TC-173–183: JSON sai Unicode, số không hữu hạn, cấu trúc quá sâu hoặc byte UTF-8 lỗi; kiểm tra status, JSON schema, không traceback, danh sách phiếu, tồn kho và khả năng tạo phiếu tiếp theo.
- TC-184–187, TC-193–194: Unicode hợp lệ, tiếng Việt, emoji, dấu tổ hợp, biên 10/200 ký tự; tiêu chí độ dài tính theo code point như Python str.
- TC-188–190: thứ tự xác thực/phân quyền trước JSON, ID số quá dài.
- TC-191–192: tính toàn vẹn kho tại tầng nghiệp vụ khi gọi trực tiếp LoanService.
- TC-195–202: framing HTTP sai, phương thức không hỗ trợ và ngữ nghĩa HEAD (không trả body).

Giới hạn chấp nhận JSON lồng tối đa 100 cấp là ràng buộc phòng vệ của bản sửa, không phải yêu cầu mới từ đề; schema mượn thực tế chỉ có object lồng của photo.

- TC-203: ảnh JPEG có phần mở rộng PNG; kiểm tra nhánh định dạng không khớp. TC-204–205: kiểm tra ngay tại và vượt giới hạn độ sâu 100 cấp.
