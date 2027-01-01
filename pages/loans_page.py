from pages.base_page import BasePage


class LoansPage(BasePage):
    path = "/loans"

    def row(self, loan_id):
        return self.page.get_by_test_id("loan-row").filter(
            has=self.page.get_by_role("cell", name=f"#{loan_id}", exact=True))

    def state(self, loan_id):
        return self.row(loan_id).get_by_test_id("state")

    def cancel(self, loan_id, confirm=True):
        handler = (lambda dialog: dialog.accept()) if confirm else (lambda dialog: dialog.dismiss())
        self.page.once("dialog", handler)
        self.row(loan_id).get_by_role("button", name="Hủy", exact=True).click()
