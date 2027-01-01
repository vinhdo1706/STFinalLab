from pages.loans_page import LoansPage


class StaffPage(LoansPage):
    path = "/staff"

    def act(self, loan_id, action):
        buttons = {"approve": "Duyệt", "reject": "Từ chối",
                   "handover": "Giao thiết bị", "return": "Nhận lại"}
        self.row(loan_id).get_by_role("button", name=buttons[action], exact=True).click()
