"""Dữ liệu giả lập độc lập cho từng ca kiểm thử, kể cả ngày cố định của unit."""
import base64
from datetime import date, timedelta
from pathlib import Path


def loan_data(item_id=5, quantity=1, days=3, purpose="Mượn thiết bị học tập",
              today=None, date_offset=0, photo=None, **overrides):
    day = today if today is not None else date.today()
    data = {"item_id": item_id, "quantity": quantity, "days": days,
            "date": (day + timedelta(days=date_offset)).isoformat(),
            "purpose": purpose, "photo": photo}
    data.update(overrides)
    return data


def photo_data(path):
    file = Path(path)
    return {"name": file.name, "content": base64.b64encode(file.read_bytes()).decode("ascii")}
