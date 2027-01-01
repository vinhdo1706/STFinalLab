"""REQ-12: malformed request framing and unsupported HTTP methods."""
import http.client
import json
import socket
from urllib.parse import urlsplit

import pytest

from api import schemas


@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("headers,body", [
    pytest.param([("Content-Length", "abc")], b"", id="TC-195"),
    pytest.param([("Content-Length", "-1")], b"", id="TC-196"),
    pytest.param([("Content-Length", "10")], b"{}", id="TC-197"),
    pytest.param([("Content-Length", "0"), ("Content-Length", "2")], b"{}", id="TC-198"),
    pytest.param([("Transfer-Encoding", "chunked")], b"0\r\n\r\n", id="TC-199"),
])
def test_invalid_framing(fresh, headers, body):
    url = urlsplit(fresh)
    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=3)
    try:
        conn.putrequest("POST", "/api/login")
        conn.putheader("Content-Type", "application/json")
        for name, value in headers:
            conn.putheader(name, value)
        conn.endheaders(body)
        conn.sock.shutdown(socket.SHUT_WR)
        response = conn.getresponse()
        data = response.read()
        assert response.status == 400
        assert response.getheader("Content-Type").startswith("application/json")
        assert isinstance(json.loads(data)["error"], str)
        assert b"traceback" not in data.lower()
    finally:
        conn.close()


@pytest.mark.req("REQ-12")
@pytest.mark.parametrize("method", [
    pytest.param("OPTIONS", id="TC-200"),
    pytest.param("TRACE", id="TC-201"),
])
def test_unsupported_method(guest, check, method):
    check(guest.call(method, "/api/items"), 405, schemas.ERROR)


@pytest.mark.req("REQ-12")
def test_TC_202_head_method(guest):
    response = guest.call("HEAD", "/api/items")
    assert response.status_code == 405
    assert response.headers["Content-Type"].startswith("application/json")
    # HTTP HEAD has no message body, even for an error response.
    assert response.content == b""
