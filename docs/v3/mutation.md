# Mutation – EduLend v3

Thực thi: `python -m utils.mutants`. Các mutant thực hiện trên bản sao tạm, không thay đổi bản chính.

| Mutant | Kết quả |
|---|---|
| M1 mượn được 4 thiết bị một phiếu | KILLED |
| M2 bỏ trần phí cả phiếu | KILLED |
| M3 tìm tên phân biệt hoa thường | KILLED |
| M4 từ chối đúng 3 thiết bị | KILLED |
| M5 giữ tồn phiếu đã từ chối | KILLED |
| M6 chấp nhận Unicode không hợp lệ | KILLED |

Tổng: 6/6 KILLED, gồm 5 mutant gốc và M6 kiểm tra từ chối Unicode không hợp lệ.
