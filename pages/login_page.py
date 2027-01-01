from pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/login"

    def login(self, username, password):
        self.page.get_by_label("Tên đăng nhập").fill(username)
        self.page.get_by_label("Mật khẩu").fill(password)
        self.page.get_by_role("button", name="Đăng nhập").click()
        return self
