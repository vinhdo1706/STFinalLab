from playwright.sync_api import expect

from pages.base_page import BasePage


class CatalogPage(BasePage):
    def search(self, q="", category="", available=False):
        self.page.get_by_label("Tên thiết bị").fill(q)
        self.page.get_by_label("Nhóm").select_option(category)
        self.page.get_by_role("checkbox", name="Chỉ hiện thiết bị còn").set_checked(available)
        self.page.get_by_role("button", name="Tìm").click()
        return self

    def card(self, name):
        return self.page.get_by_test_id("item-card").filter(
            has=self.page.get_by_role("heading", name=name, exact=True))

    def borrow(self, name):
        self.card(name).get_by_role("link", name=f"Mượn {name}", exact=True).click()

    def open_rules(self):
        with self.page.expect_popup() as popup:
            self.page.get_by_role("link", name="Quy định").click()
        rules = popup.value
        expect(rules.get_by_role("heading", name="Quy định mượn thiết bị")).to_be_visible()
        return rules
