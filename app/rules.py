"""Quy tắc nghiệp vụ của EduLend: hàm thuần, không cần server, không đọc đồng hồ."""
from datetime import date, timedelta
from io import BytesIO

from PIL import Image

MAX_QUANTITY = 3
MAX_LOAN_DAYS = 14
MAX_DAYS_AHEAD = 7
DEPOSIT = {"HIGH": 500_000, "NORMAL": 100_000}       # tiền đặt cọc mỗi thiết bị
LATE_PRICE = {"HIGH": 30_000, "NORMAL": 10_000}      # mỗi thiết bị, mỗi ngày trễ
MAX_LATE_FEE = 500_000                                # cho cả phiếu mượn
MAX_FILE_BYTES = 2_000_000

TRANSITIONS = {
    ("REQUESTED", "approve"): "APPROVED",
    ("REQUESTED", "reject"): "REJECTED",
    ("REQUESTED", "cancel"): "CANCELLED",
    ("APPROVED", "cancel"): "CANCELLED",
    ("APPROVED", "handover"): "BORROWED",
    ("BORROWED", "return"): "RETURNED",
}


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def deposit(level, quantity, is_club):
    """Tiền đặt cọc của phiếu mượn (đồng); câu lạc bộ đặt một nửa."""
    amount = DEPOSIT[level] * quantity
    return amount // 2 if is_club else amount


def late_fee(level, quantity, late_days, is_club):
    """Phí trả trễ (đồng). late_days <= 0 nghĩa là trả đúng hạn."""
    if is_club:
        late_days -= 1                                # câu lạc bộ được miễn ngày trễ đầu tiên
    if late_days <= 0:
        return 0
    return min(late_days * LATE_PRICE[level] * quantity, MAX_LATE_FEE)


def next_status(status, action):
    """Trạng thái mới, hoặc None nếu không được phép chuyển."""
    return TRANSITIONS.get((status, action))


def parse_date(text):
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return None


def match_name(name, keyword):
    return keyword.strip().casefold() in name.casefold()


def loan_errors(data, today):
    """Trả về {tên trường: thông báo}. Dict rỗng nghĩa là hợp lệ."""
    errors = {}
    if not is_int(data.get("quantity")) or not 1 <= data["quantity"] <= MAX_QUANTITY:
        errors["quantity"] = "Số lượng từ 1 đến 3"
    day = parse_date(data.get("date"))
    if day is None or not today <= day <= today + timedelta(days=MAX_DAYS_AHEAD):
        errors["date"] = "Ngày nhận từ hôm nay đến 7 ngày tới"
    if not is_int(data.get("days")) or not 1 <= data["days"] <= MAX_LOAN_DAYS:
        errors["days"] = "Số ngày mượn từ 1 đến 14"
    purpose = data.get("purpose")
    if not isinstance(purpose, str) or not 10 <= len(purpose.strip()) <= 200:
        errors["purpose"] = "Mục đích dài 10–200 ký tự"
    else:
        try:
            purpose.encode("utf-8")
        except UnicodeEncodeError:
            errors["purpose"] = "Mục đích chứa ký tự Unicode không hợp lệ"
    return errors


def photo_error(name, content):
    """Ảnh thẻ sinh viên: JPG hoặc PNG thật, tối đa 2 MB. Trả về thông báo hoặc None."""
    if len(content) > MAX_FILE_BYTES:
        return "Ảnh tối đa 2 MB"
    extension = name.lower()
    expected = "JPEG" if extension.endswith((".jpg", ".jpeg")) else "PNG" if extension.endswith(".png") else None
    if expected is None:
        return "Ảnh thẻ phải là file JPG hoặc PNG"
    try:
        with Image.open(BytesIO(content)) as image:
            if image.format != expected:
                return "Ảnh thẻ phải là file JPG hoặc PNG"
            image.verify()
        # verify() kiểm tra cấu trúc; load() kiểm tra dữ liệu ảnh giải mã được.
        with Image.open(BytesIO(content)) as image:
            image.load()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return "Ảnh thẻ phải là file JPG hoặc PNG"
    return None
