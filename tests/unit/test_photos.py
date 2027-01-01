"""REQ-11: ảnh tổng hợp hợp lệ, dữ liệu sai và BVA theo byte."""
import base64
import struct
import zlib
from pathlib import Path

import pytest

from app.service import AppError
from utils.factory import loan_data

ASSETS = Path(__file__).resolve().parents[2] / "data" / "unit_assets"


def png_at_size(size):
    original = (ASSETS / "valid.png").read_bytes()
    # Chèn chunk tEXt hợp lệ trước IEND; CRC và kích thước đều đúng.
    kind = b"tEXt"
    prefix = b"comment\0"
    payload = prefix + b"a" * (size - len(original) - 12 - len(prefix))
    chunk = struct.pack(">I", len(payload)) + kind + payload
    chunk += struct.pack(">I", zlib.crc32(kind + payload))
    result = original[:-12] + chunk + original[-12:]
    assert len(result) == size
    return result


def encoded_photo(name, content):
    return {"name": name, "content": base64.b64encode(content).decode("ascii")}


@pytest.mark.req("REQ-11")
@pytest.mark.parametrize("name,kind,size,valid", [
    pytest.param(None, "missing", None, False, id="TC-151-unit"),
    pytest.param("card.txt", "text", None, False, id="TC-152-unit"),
    pytest.param("card.png", "text", None, False, id="TC-153-unit"),
    pytest.param("card.jpg", "jpg", None, True, id="TC-154-unit"),
    pytest.param("card.png", "png", None, True, id="TC-155-unit"),
    pytest.param("card.png", "png", 1999999, True, id="TC-156-unit"),
    pytest.param("card.png", "png", 2000000, True, id="TC-157-unit"),
    pytest.param("card.png", "png", 2000001, False, id="TC-158-unit"),
    pytest.param("card.png", "bad64", None, False, id="TC-159-unit"),
    pytest.param("card.png", "short_png", None, False, id="TC-153-unit-truncated-png"),
    pytest.param("card.jpg", "short_jpg", None, False, id="TC-153-unit-truncated-jpg"),
])
def test_high_value_photo(actual_service, student, fixed_now, name, kind, size, valid):
    if kind == "missing":
        photo = None
    elif kind == "bad64":
        photo = {"name": name, "content": "!not-base64!"}
    else:
        if size is not None:
            content = png_at_size(size)
        elif kind in ("jpg", "png"):
            content = (ASSETS / ("valid." + kind)).read_bytes()
        else:
            content = {"text": b"not an image", "short_png": b"\x89PNG",
                       "short_jpg": b"\xff\xd8\xff"}[kind]
        photo = encoded_photo(name, content)
    data = loan_data(item_id=1, today=fixed_now().date(), photo=photo)
    if valid:
        assert actual_service.create(student, data)["status"] == "REQUESTED"
    else:
        with pytest.raises(AppError) as exc:
            actual_service.create(student, data)
        assert exc.value.status == 422
        assert "photo" in exc.value.fields
        assert not actual_service.repo.loans
