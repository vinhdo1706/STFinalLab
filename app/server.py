"""EduLend: web mượn thiết bị. HTTP server dùng thư viện chuẩn Python.

Chạy:  python -m app.server   → http://127.0.0.1:8000
"""
import json
import math
import os
import re
import secrets
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from app import rules
from app.service import AppError, LoanService, Mailer, MemoryRepo
from app.web import page_html

LOCK = threading.Lock()
MAX_BODY = 5_000_000
MAX_JSON_DEPTH = 100
MAX_FAILS = 3


def reset():
    """Đưa toàn bộ dữ liệu về ban đầu."""
    global USERS, SERVICE, SESSIONS, FAILS
    accounts = [("sv01", "Nguyễn An", "STUDENT", False), ("sv02", "Trần Bình", "STUDENT", True),
                ("sv03", "Lê Chi", "STUDENT", False), ("staff", "Phòng Quản trị", "STAFF", False)]
    USERS = {u: {"username": u, "name": n, "role": r, "club": c, "password": "123456",
                 "email": f"{u}@edu.test"} for u, n, r, c in accounts}
    rows = [(1, "Laptop Dell", "COMPUTER", "HIGH", 5, True), (2, "Máy tính bảng", "COMPUTER", "HIGH", 3, True),
            (3, "Máy chiếu", "VIDEO", "HIGH", 2, True), (4, "Máy ảnh", "VIDEO", "HIGH", 0, True),
            (5, "Micro không dây", "AUDIO", "NORMAL", 4, True), (6, "Loa kéo", "AUDIO", "NORMAL", 1, True),
            (7, "Micro cài áo", "AUDIO", "NORMAL", 6, False)]
    items = [dict(zip(("id", "name", "category", "level", "stock", "active"), r)) for r in rows]
    SERVICE = LoanService(MemoryRepo(items), Mailer())
    SESSIONS, FAILS = {}, {}


reset()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    # ---------- khung xử lý chung ----------
    def handle_any(self):
        url = urlparse(self.path)
        self.query = {k: v[0] for k, v in parse_qs(url.query, keep_blank_values=True).items()}
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        self.sid = cookie["session"].value if "session" in cookie else None
        self.set_cookie = None
        lengths = self.headers.get_all("Content-Length", [])
        try:
            if self.headers.get("Transfer-Encoding") or len(lengths) > 1:
                raise ValueError
            length = lengths[0].strip() if lengths else "0"
            if not re.fullmatch(r"[0-9]+", length):
                raise ValueError
            size = int(length)
        except ValueError:
            self.close_connection = True
            return self.send_json(400, {"error": "Độ dài body không hợp lệ"})
        if size > MAX_BODY:
            self.close_connection = True
            return self.send_json(413, {"error": "Dữ liệu quá lớn"})
        raw = self.rfile.read(size)
        if len(raw) != size:
            self.close_connection = True
            return self.send_json(400, {"error": "Body không đầy đủ"})
        with LOCK:
            self.user = USERS.get(SESSIONS.get(self.sid))
            if not url.path.startswith("/api/"):
                return self.send_page(url.path)
            try:
                self.send_json(*self.route(url.path, raw))
            except AppError as e:
                body = {"error": e.message}
                if e.fields:
                    body["fields"] = e.fields
                self.send_json(e.status, body)
            except Exception:                      # không lộ traceback cho client
                self.send_json(500, {"error": "Lỗi máy chủ"})

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_any

    def send_error(self, code, message=None, explain=None):
        # BaseHTTPRequestHandler mặc định trả 501 HTML cho phương thức lạ.
        path = getattr(self, "path", "")
        if code == 501 and path.startswith("/api/"):
            self.set_cookie = None
            self.close_connection = True
            return self.send_json(405, {"error": "Phương thức không hỗ trợ"})
        super().send_error(code, message, explain)

    def route(self, path, raw):
        known = False
        for method, pattern, role, action in ROUTES:
            match = re.fullmatch(pattern, path)
            if not match:
                continue
            known = True
            if method != self.command:
                continue
            if role and self.user is None:
                raise AppError(401, "Cần đăng nhập")
            if role in ("STUDENT", "STAFF") and self.user["role"] != role:
                raise AppError(403, "Không có quyền thực hiện")
            self.body = self.read_json(raw)
            try:
                args = [int(g) if g.isdigit() else g for g in match.groups()]
            except ValueError:
                raise AppError(404, "Không tìm thấy")
            return action(self, *args)
        raise AppError(405 if known else 404, "Phương thức không hỗ trợ" if known else "Không tìm thấy")

    def read_json(self, raw):
        if not raw:
            return {}
        try:
            body = json.loads(raw)
            self.validate_json(body)
        except (ValueError, RecursionError):
            raise AppError(400, "JSON không hợp lệ")
        if not isinstance(body, dict):
            raise AppError(400, "Body phải là object")
        return body

    @staticmethod
    def validate_json(body):
        # Chỉ chấp nhận dữ liệu JSON có thể biểu diễn hợp lệ; giới hạn độ sâu
        # lớn hơn nhiều so với schema phiếu mượn để tránh lỗi khi xử lý.
        pending = [(body, 0)]
        while pending:
            value, depth = pending.pop()
            if depth > MAX_JSON_DEPTH:
                raise ValueError("JSON quá sâu")
            if isinstance(value, str):
                value.encode("utf-8")
            elif isinstance(value, float) and not math.isfinite(value):
                raise ValueError("Số không hữu hạn")
            elif isinstance(value, dict):
                for key, child in value.items():
                    key.encode("utf-8")
                    pending.append((child, depth + 1))
            elif isinstance(value, list):
                pending.extend((child, depth + 1) for child in value)

    def reply(self, status, content_type, data, headers=()):
        self.send_response(status)
        for name, value in headers:
            self.send_header(name, value)
        if self.set_cookie is not None:
            self.send_header("Set-Cookie", f"session={self.set_cookie}; Path=/; HttpOnly; SameSite=Lax")
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def send_json(self, status, body, headers=()):
        self.reply(status, "application/json; charset=utf-8",
                   json.dumps(body, ensure_ascii=False).encode(), headers)

    def send_page(self, path):
        need_login = path in ("/loans", "/staff") or path.startswith("/items/")
        if need_login and self.user is None:
            return self.reply(302, "text/html", b"", [("Location", "/login")])
        if path == "/staff" and self.user["role"] != "STAFF":
            return self.reply(302, "text/html", b"", [("Location", "/")])
        html = page_html(path, self.user)
        self.reply(200 if html else 404, "text/html; charset=utf-8", (html or "<h1>404</h1>").encode())

    # ---------- API ----------
    def health(self):
        return 200, {"status": "ok"}

    def login(self):
        name, password = self.body.get("username"), self.body.get("password")
        if not isinstance(name, str) or not isinstance(password, str) or not name or not password:
            raise AppError(422, "Nhập tên đăng nhập và mật khẩu")
        if FAILS.get(name, 0) >= MAX_FAILS:
            raise AppError(423, "Tài khoản tạm khóa")
        user = USERS.get(name)
        if user is None or user["password"] != password:
            if user:
                FAILS[name] = FAILS.get(name, 0) + 1
                if FAILS[name] >= MAX_FAILS:
                    raise AppError(423, "Tài khoản tạm khóa")
            raise AppError(401, "Sai tên đăng nhập hoặc mật khẩu")
        FAILS.pop(name, None)
        SESSIONS.pop(self.sid, None)
        self.set_cookie = secrets.token_hex(16)     # mã phiên mới sau mỗi lần đăng nhập
        SESSIONS[self.set_cookie] = name
        return 200, {k: user[k] for k in ("username", "name", "role", "club")}

    def logout(self):
        SESSIONS.pop(self.sid, None)
        self.set_cookie = ""
        return 200, {"status": "ok"}

    def items(self):
        category = self.query.get("category", "")
        if category not in ("", "COMPUTER", "VIDEO", "AUDIO"):
            raise AppError(422, "Dữ liệu không hợp lệ", {"category": "Nhóm là COMPUTER, VIDEO hoặc AUDIO"})
        available = self.query.get("available", "")
        if available not in ("", "0", "1"):
            raise AppError(422, "Dữ liệu không hợp lệ", {"available": "Giá trị là 0 hoặc 1"})
        only_available = available == "1"
        found = [SERVICE.item(i) for i, item in SERVICE.repo.items.items()
                 if category in ("", item["category"]) and rules.match_name(item["name"], self.query.get("q", ""))]
        if only_available:
            found = [i for i in found if i["available"] > 0 and i["active"]]
        return 200, {"items": found, "total": len(found)}

    def item(self, item_id):
        return 200, SERVICE.item(item_id)

    def loan_create(self):
        loan = SERVICE.create(self.user, self.body)
        return 201, loan, [("Location", f"/api/loans/{loan['id']}")]

    def loan_list(self):
        items = [x for x in SERVICE.repo.loans.values()
                 if self.user["role"] == "STAFF" or x["user"] == self.user["username"]]
        return 200, {"items": items, "total": len(items)}

    def loan_get(self, loan_id):
        loan = SERVICE.loan(loan_id)
        if self.user["role"] != "STAFF" and loan["user"] != self.user["username"]:
            raise AppError(403, "Không phải phiếu mượn của bạn")
        return 200, loan

    def loan_cancel(self, loan_id):
        return 200, SERVICE.cancel(self.user, loan_id)

    def loan_review(self, loan_id, action):
        email = USERS[SERVICE.loan(loan_id)["user"]]["email"]
        return 200, SERVICE.review(loan_id, action, email)

    def test_reset(self):
        reset()
        return 200, {"status": "reset"}


H = Handler
ROUTES = [  # (method, đường dẫn, vai trò cần có, hàm xử lý); ANY: chỉ cần đăng nhập
    ("GET", "/api/health", None, H.health),
    ("POST", "/api/login", None, H.login),
    ("POST", "/api/logout", None, H.logout),
    ("GET", "/api/items", None, H.items),
    ("GET", r"/api/items/(\d+)", None, H.item),
    ("POST", "/api/loans", "STUDENT", H.loan_create),
    ("GET", "/api/loans", "ANY", H.loan_list),
    ("GET", r"/api/loans/(\d+)", "ANY", H.loan_get),
    ("POST", r"/api/loans/(\d+)/cancel", "STUDENT", H.loan_cancel),
    ("POST", r"/api/loans/(\d+)/(approve|reject|handover|return)", "STAFF", H.loan_review),
]
if os.getenv("EDU_TEST_MODE") == "1":              # chỉ có trong môi trường kiểm thử
    ROUTES.append(("POST", "/api/test/reset", None, H.test_reset))

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    print(f"EduLend: http://127.0.0.1:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
