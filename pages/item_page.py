from playwright.sync_api import expect

from pages.base_page import BasePage


class ItemPage(BasePage):
    def open_item(self, item_id):
        self.open(f"/items/{item_id}")
        expect(self.page.get_by_test_id("available")).not_to_have_text("Đang tải...")
        return self

    def fill_request(self, data, photo_path=None):
        for label, key in (("Số lượng", "quantity"), ("Ngày nhận", "date"),
                           ("Số ngày mượn", "days"), ("Mục đích", "purpose")):
            self.page.get_by_label(label).fill(str(data[key]))
        if photo_path is not None:
            self.page.get_by_label("Ảnh thẻ sinh viên (JPG, PNG)").set_input_files(str(photo_path))
        return self

    def submit(self):
        self.page.get_by_role("button", name="Gửi yêu cầu").click()

    @property
    def available(self):
        return self.page.get_by_test_id("available")
