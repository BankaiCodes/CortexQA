"""Page Object for the Sauce Demo cart and two-step checkout flow."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Covers cart -> information -> overview -> confirmation pages."""

    CART_PATH = "/cart.html"
    _AMOUNT_PATTERN = re.compile(r"\$\s*([\d,]+(?:\.\d+)?)")

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # Cart page
        self.checkout_button = page.locator("[data-test='checkout']")
        # Step one: customer information
        self.first_name_input = page.locator("[data-test='firstName']")
        self.last_name_input = page.locator("[data-test='lastName']")
        self.postal_code_input = page.locator("[data-test='postalCode']")
        self.continue_button = page.locator("[data-test='continue']")
        # Step two: overview
        self.subtotal_label = page.locator("[data-test='subtotal-label']")
        self.tax_label = page.locator("[data-test='tax-label']")
        self.total_label = page.locator("[data-test='total-label']")
        self.finish_button = page.locator("[data-test='finish']")
        # Confirmation
        self.complete_header = page.locator("[data-test='complete-header']")

    def click_checkout(self) -> None:
        self.click(self.checkout_button)

    def fill_customer_information(
        self, first_name: str, last_name: str, postal_code: str
    ) -> None:
        self.fill(self.first_name_input, first_name)
        self.fill(self.last_name_input, last_name)
        self.fill(self.postal_code_input, postal_code)

    def click_continue(self) -> None:
        self.click(self.continue_button)

    def begin_checkout(
        self, first_name: str, last_name: str, postal_code: str
    ) -> None:
        """Checkout -> fill customer info -> Continue to the overview."""
        self.click_checkout()
        self.fill_customer_information(first_name, last_name, postal_code)
        self.click_continue()

    def _read_amount(self, locator: Locator) -> float:
        """Parse a label such as 'Tax: $3.20' into 3.2."""
        raw_text = self.get_text(locator)
        match = self._AMOUNT_PATTERN.search(raw_text)
        if match is None:
            raise ValueError(f"No currency amount found in {raw_text!r}")
        return float(match.group(1).replace(",", ""))

    def get_subtotal(self) -> float:
        return self._read_amount(self.subtotal_label)

    def get_tax(self) -> float:
        return self._read_amount(self.tax_label)

    def get_total(self) -> float:
        return self._read_amount(self.total_label)

    def finish_order(self) -> str:
        """Click Finish and return the confirmation header text."""
        self.click(self.finish_button)
        return self.get_text(self.complete_header)