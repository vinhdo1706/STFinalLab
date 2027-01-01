from config import settings


class BasePage:
    path = "/"

    def __init__(self, page):
        self.page = page
        self.alert = page.get_by_role("alert")
        self.status = page.get_by_role("status")

    def open(self, path=None):
        self.page.goto(settings.BASE_URL + (path or self.path))
        return self
