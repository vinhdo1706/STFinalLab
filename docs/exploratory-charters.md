# Exploratory testing – EduLend v1

Mục tiêu: khám phá ứng dụng trên máy Windows, ≥30 phút hoạt động thực tế, ít nhất hai charter. Mỗi charter dự kiến 15 phút; mở rộng nếu cần. Không sử dụng thông tin nhạy cảm hoặc ảnh thẻ thật. Không sửa app/; ghi observed riêng khỏi expected. Dữ liệu có thể reset khi chuyển charter bằng khởi động lại server, không xóa dữ liệu ngoài lab.

## EX-01 – Tìm thiết bị và lập phiếu (15 phút)
- Phạm vi: REQ-02, 03, 04, 05, 06, 07, 11, 12.
- Tài khoản sv01, sv02; thiết bị 1, 4, 5, 6, 7; D hôm nay.
- Thử tìm “  laptop  ”, lọc COMPUTER và còn hàng; kiểm tra thiết bị hết/ngừng và tab Quy định.
- Mở chi tiết; thử phiếu Micro với quantity 0, days 15, purpose ngắn; xem đủ lỗi và không tạo phiếu.
- Lập phiếu NORMAL hợp lệ, quan sát mã phiếu, đặt cọc, hạn trả và available. Thử tổng đúng 3 và vượt 3.
- Thiết bị HIGH: bỏ ảnh, ảnh sai định dạng, ảnh JPG/PNG thử nghiệm hợp lệ; kiểm tra cảnh báo và đặt cọc sv01/sv02.
- Quan sát Network nếu có: status, JSON, thời gian; không chụp cookie, password hay thông tin cá nhân.
- Oracle: mục 1.2 của FL01; CSV nhóm REQ-02–07, 11, 12.

## EX-02 – Phiên, quyền và vòng đời (15 phút)
- Phạm vi: REQ-01, 03, 06, 08, 09, 10, 12.
- Hai phiên trình duyệt tách biệt (ví dụ Chrome và Edge hoặc cửa sổ thường/ẩn danh). sv01 tạo phiếu; sv02 thử đọc phiếu khác (API GET trong phiên đã đăng nhập); staff duyệt, giao, nhận lại.
- Kiểm tra danh sách phiếu của từng người, thử /staff bằng student; quan sát 401 khi chưa login và 403 khi sai quyền.
- Tạo phiếu mới, hủy: thử từ chối dialog rồi xác nhận; quan sát trạng thái và tồn kho. Thử từ chối phiếu qua staff; kiểm tra tồn được giải phóng.
- Dùng sv03 thử sai ba lần rồi đúng; ghi riêng từng response. Đăng xuất và kiểm tra truy cập lại trang cần đăng nhập.
- REQ-10: chỉ ghi mail nếu có phương tiện quan sát thật; xác minh số lần gửi bằng unit test double ở đợt sau, không suy đoán từ UI.
- Oracle: mục 1.2 của FL01; CSV nhóm REQ-01, 03, 06, 08–10, 12.

## Nhật ký thực thi
Đã thực hiện hai charter EX-01 và EX-02 qua sáu phần (Part01–Part06), với 47 quan sát và 6 sai lệch riêng biệt. Tổng thời lượng các phiên là 33 phút 01 giây; đây là thời lượng phiên, không phải số đo hoạt động thuần. Nhật ký ghi expected, actual và minh chứng quan sát; kết quả chi tiết được trình bày trong mục exploratory testing của báo cáo. Các ca xác nhận nghiệp vụ và email được kiểm tra độc lập bằng test tự động; không suy diễn kết quả từ UI.
