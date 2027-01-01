"""Test doubles cục bộ; mỗi test có dữ liệu độc lập và đồng hồ cố định."""
from datetime import datetime
from unittest.mock import Mock

import pytest

from app.service import LoanService, Mailer, MemoryRepo


class FakeRepo:
    """Kho giả trong bộ nhớ dành riêng cho test chuyển trạng thái và mail."""

    def __init__(self, items):
        self.items = {item["id"]: item.copy() for item in items}
        self.loans = {}

    def add(self, loan):
        loan = {**loan, "id": len(self.loans) + 1}
        self.loans[loan["id"]] = loan
        return loan

    def holding(self):
        return [loan for loan in self.loans.values()
                if loan["status"] in ("REQUESTED", "APPROVED", "BORROWED")]


@pytest.fixture
def fixed_now():
    # Stub: thời gian dự đoán được, không cần thay đồng hồ máy.
    return lambda: datetime(2027, 1, 1, 9, 0)


@pytest.fixture
def inventory():
    return [
        {"id": 1, "name": "Laptop Dell", "category": "COMPUTER",
         "level": "HIGH", "stock": 5, "active": True},
        {"id": 5, "name": "Micro không dây", "category": "AUDIO",
         "level": "NORMAL", "stock": 4, "active": True},
        {"id": 6, "name": "Loa kéo", "category": "AUDIO",
         "level": "NORMAL", "stock": 1, "active": True},
        {"id": 7, "name": "Micro cài áo", "category": "AUDIO",
         "level": "NORMAL", "stock": 6, "active": False},
    ]


@pytest.fixture
def mail_mock():
    return Mock(spec=Mailer)


@pytest.fixture
def isolated_service(inventory, mail_mock, fixed_now):
    return LoanService(FakeRepo(inventory), mail_mock, now=fixed_now)


@pytest.fixture
def actual_service(inventory, mail_mock, fixed_now):
    # Dùng MemoryRepo thật để kiểm tra logic holding của chính ứng dụng.
    return LoanService(MemoryRepo(inventory), mail_mock, now=fixed_now)


@pytest.fixture
def student():
    return {"username": "sv01", "club": False}


@pytest.fixture
def club_student():
    return {"username": "sv02", "club": True}


@pytest.fixture
def seeded_loan():
    def seed(service, status="REQUESTED", quantity=2, item_id=5,
             user="sv01", club=False, due="2027-01-01"):
        return service.repo.add({
            "item_id": item_id, "item": service.repo.items[item_id]["name"],
            "user": user, "club": club, "quantity": quantity, "date": "2026-12-29",
            "due": due, "purpose": "Mượn thiết bị học tập", "late_fee": 0,
            "deposit": 0, "status": status,
        })
    return seed
