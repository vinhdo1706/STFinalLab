"""Helpers for HTTP assertions and per-test isolation."""
import base64
import struct
import zlib
from pathlib import Path

import pytest

from api import schemas
from api.assertions import assert_response
from api.client import LendApi
from utils.factory import loan_data

ASSETS = Path(__file__).resolve().parents[2] / "data" / "unit_assets"


@pytest.fixture
def check(request):
    def verify(response, status, schema, values=None, headers=None, max_ms=None):
        # Record actual status and elapsed time without session tokens or passwords.
        elapsed = round(response.elapsed.total_seconds() * 1000, 3)
        request.node.user_properties.append(("http", f"{response.request.method} {response.request.path_url} "
                                f"-> {response.status_code}; {elapsed} ms"))
        if max_ms is not None:
            request.node.user_properties.append(("create_ms", str(elapsed)))
        if status == "4xx":
            assert 400 <= response.status_code < 500, response.text
            status = response.status_code
        body = assert_response(response, status, schema, values, headers, max_ms)
        if status >= 400:
            assert "traceback" not in response.text.lower()
        return body
    return verify


@pytest.fixture
def account(fresh, check):
    sessions = []
    def open_account(username, expected_role="STUDENT"):
        client = LendApi()
        sessions.append(client)
        check(client.login(username), 200, schemas.LOGIN,
              {"username": username, "role": expected_role})
        assert client.http.cookies.get("session")
        return client
    yield open_account
    for client in sessions:
        client.http.close()


@pytest.fixture
def photo():
    def make(kind="png", size=None, name=None):
        if kind in ("jpg", "png"):
            content = (ASSETS / ("valid." + kind)).read_bytes()
            if size is not None:
                prefix = b"comment\0"
                payload = prefix + b"a" * (size - len(content) - 12 - len(prefix))
                chunk_type = b"tEXt"
                chunk = struct.pack(">I", len(payload)) + chunk_type + payload
                chunk += struct.pack(">I", zlib.crc32(chunk_type + payload))
                content = content[:-12] + chunk + content[-12:]
                assert len(content) == size
        else:
            content = {"text": b"not an image", "short_png": b"\x89PNG",
                       "short_jpg": b"\xff\xd8\xff"}[kind]
        return {"name": name or "card." + kind,
                "content": base64.b64encode(content).decode("ascii")}
    return make


@pytest.fixture
def create(check):
    def lend(client, **changes):
        data = loan_data(**changes)
        res = client.lend(data)
        loan = check(res, 201, schemas.LOAN, {
            "item_id": data["item_id"], "quantity": data["quantity"],
            "date": data["date"], "purpose": data["purpose"].strip(),
            "status": "REQUESTED", "late_fee": 0,
        }, max_ms=500)
        assert res.headers.get("Location") == f"/api/loans/{loan['id']}"
        assert check(client.loan(loan["id"]), 200, schemas.LOAN) == loan
        return loan
    return lend
