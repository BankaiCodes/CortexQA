"""Page Object for the Sauce Demo login page."""

from __future__ import annotations

from playwright.sync_api import Page

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Encapsulates locators and actions of https://www.saucedemo.com/."""

    PATH = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input = page.locator("#user-name")
        self.password_input = page.locator("#password")
        self.login_button = page.locator("#login-button")
        self.error_message = page.locator("[data-test='error']")

    def open(self) -> "LoginPage":
        self.navigate(self.PATH)
        return self

    def login(self, username: str, password: str) -> None:
        self.fill(self.username_input, username)
        self.fill(self.password_input, password)
        self.click(self.login_button)

    def get_error_message(self) -> str:
        return self.get_text(self.error_message)

    def is_error_displayed(self) -> bool:
        return self.is_visible(self.error_message)