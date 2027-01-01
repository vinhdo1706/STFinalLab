from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import settings


class SeleniumLoginPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, settings.TIMEOUT)

    def open(self):
        self.driver.get(settings.BASE_URL + "/login")
        return self

    def login(self, username, password):
        name = self.wait.until(EC.visibility_of_element_located((By.ID, "username")))
        name.clear()
        name.send_keys(username)
        field = self.driver.find_element(By.ID, "password")
        field.clear()
        field.send_keys(password)
        self.driver.find_element(By.ID, "login").click()

    def account_name(self):
        return self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "[data-testid=user]"))).text

    def error_message(self):
        locator = (By.CSS_SELECTOR, "[role=alert]")
        self.wait.until(lambda driver: driver.find_element(*locator).text.strip())
        return self.driver.find_element(*locator).text
