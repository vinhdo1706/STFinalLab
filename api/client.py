import logging

import requests

from config import settings

log = logging.getLogger("edu.api")


class LendApi:
    """Gom mọi lời gọi API vào một lớp; mỗi đối tượng là một phiên đăng nhập riêng."""

    def __init__(self):
        self.http = requests.Session()

    def call(self, method, path, **kwargs):
        res = self.http.request(method, settings.BASE_URL + path, timeout=settings.TIMEOUT, **kwargs)
        log.info("%s %s -> %s (%d ms)", method, path, res.status_code,
                 res.elapsed.total_seconds() * 1000)
        return res

    def login(self, username, password=settings.PASSWORD):
        return self.call("POST", "/api/login", json={"username": username, "password": password})

    # TODO: logout, items, item, lend, loans, loan, act

    def logout(self):
        return self.call("POST", "/api/logout")

    def items(self, q="", category="", available=False):
        return self.call("GET", "/api/items", params={
            "q": q, "category": category, "available": int(available)
        })

    def item(self, item_id):
        return self.call("GET", f"/api/items/{item_id}")

    def lend(self, data):
        return self.call("POST", "/api/loans", json=data)

    def loans(self):
        return self.call("GET", "/api/loans")

    def loan(self, loan_id):
        return self.call("GET", f"/api/loans/{loan_id}")

    def act(self, loan_id, action):
        return self.call("POST", f"/api/loans/{loan_id}/{action}")
