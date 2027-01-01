"""Nghiệp vụ mượn thiết bị. Kho dữ liệu, email và đồng hồ được truyền từ ngoài vào."""
import base64
import binascii
import logging
from datetime import datetime, timedelta

from app import rules

log = logging.getLogger("edu.service")
MAX_ITEMS = 3                                          # tổng số thiết bị một sinh viên được giữ


class AppError(Exception):
    """Lỗi có mã trạng thái HTTP để server trả về cho client."""

    def __init__(self, status, message, fields=None):
        super().__init__(message)
        self.status, self.message, self.fields = status, message, fields


class Mailer:
    """Gửi email. Bản dùng trong lab chỉ ghi vào danh sách outbox."""

    def __init__(self):
        self.outbox = []

    def send(self, to, subject, body):
        self.outbox.append((to, subject, body))


class MemoryRepo:
    """Kho dữ liệu trong bộ nhớ: tắt server là về dữ liệu gốc."""

    def __init__(self, items):
        self.items = {i["id"]: i for i in items}
        self.loans = {}

    def add(self, loan):
        loan["id"] = len(self.loans) + 1
        self.loans[loan["id"]] = loan
        return loan

    def holding(self):
        """Các phiếu đang giữ thiết bị."""
        return [x for x in self.loans.values() if x["status"] in ("REQUESTED", "APPROVED", "BORROWED")]


class LoanService:
    def __init__(self, repo, mailer, now=datetime.now):
        self.repo, self.mailer, self.now = repo, mailer, now

    def item(self, item_id):
        item = self.repo.items.get(item_id) if rules.is_int(item_id) else None
        if item is None:
            raise AppError(404, "Không có thiết bị này")
        held = sum(x["quantity"] for x in self.repo.holding() if x["item_id"] == item_id)
        return {**item, "available": item["stock"] - held}

    def loan(self, loan_id):
        loan = self.repo.loans.get(loan_id)
        if loan is None:
            raise AppError(404, "Không có phiếu mượn này")
        return loan

    def create(self, user, data):
        item = self.item(data.get("item_id"))
        errors = rules.loan_errors(data, self.now().date())
        photo_error = self._photo_error(item, data.get("photo"))
        if photo_error:
            errors["photo"] = photo_error
        if errors:
            raise AppError(422, "Dữ liệu không hợp lệ", errors)
        if not item["active"]:
            raise AppError(409, "Thiết bị đã ngừng cho mượn")
        held = sum(x["quantity"] for x in self.repo.holding() if x["user"] == user["username"])
        if held + data["quantity"] > MAX_ITEMS:
            raise AppError(409, "Mỗi sinh viên giữ tối đa 3 thiết bị")
        if data["quantity"] > item["available"]:
            raise AppError(409, "Không đủ thiết bị")
        start = rules.parse_date(data["date"])
        return self.repo.add({
            "item_id": item["id"], "item": item["name"], "user": user["username"],
            "club": user["club"], "quantity": data["quantity"], "date": data["date"],
            "due": (start + timedelta(days=data["days"])).isoformat(),
            "purpose": data["purpose"].strip(), "late_fee": 0,
            "deposit": rules.deposit(item["level"], data["quantity"], user["club"]),
            "status": "REQUESTED",
        })

    def _photo_error(self, item, photo):
        if item["level"] != "HIGH":
            return None
        if not isinstance(photo, dict):
            return "Thiết bị giá trị cao cần ảnh thẻ sinh viên"
        try:
            content = base64.b64decode(photo.get("content") or "", validate=True)
        except (binascii.Error, TypeError, ValueError):
            return "Không đọc được ảnh"
        return rules.photo_error(str(photo.get("name")), content)

    def change(self, loan, action):
        status = rules.next_status(loan["status"], action)
        if status is None:
            raise AppError(409, f"Không thực hiện được khi phiếu đang {loan['status']}")
        loan["status"] = status
        return loan

    def cancel(self, user, loan_id):
        loan = self.loan(loan_id)
        if loan["user"] != user["username"]:
            raise AppError(403, "Không phải phiếu mượn của bạn")
        return self.change(loan, "cancel")

    def notify(self, loan, action, email):
        """Gửi email kết quả duyệt; email lỗi không được làm hỏng nghiệp vụ."""
        try:
            self.mailer.send(email, f"EduLend: {action}", f"{loan['item']} x{loan['quantity']}")
        except OSError as e:
            log.warning("Không gửi được email cho phiếu %s: %s", loan["id"], e)

    def review(self, loan_id, action, email):
        """STAFF duyệt (approve), từ chối (reject), giao (handover), nhận lại (return)."""
        loan = self.loan(loan_id)
        self.change(loan, action)
        if action in ("approve", "reject"):
            self.notify(loan, action, email)
        if action == "return":
            late_days = (self.now().date() - rules.parse_date(loan["due"])).days
            level = self.repo.items[loan["item_id"]]["level"]
            loan["late_fee"] = rules.late_fee(level, loan["quantity"], late_days, loan["club"])
        return loan
