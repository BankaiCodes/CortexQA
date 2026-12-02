"""Page Object for the Sauce Demo inventory (products) page."""

from __future__ import annotations

from playwright.sync_api import Locator, Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """Encapsulates https://www.saucedemo.com/inventory.html."""

    PATH = "/inventory.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = page.locator("[data-test='title']")
        self.inventory_items = page.locator("[data-test='inventory-item']")
        self.cart_badge = page.locator("[data-test='shopping-cart-badge']")
        self.cart_link = page.locator("[data-test='shopping-cart-link']")

    def open(self) -> "InventoryPage":
        """Navigate directly (requires an authenticated session)."""
        self.navigate(self.PATH)
        return self

    def is_loaded(self) -> bool:
        return self.is_visible(self.title)

    def _item_card(self, product_name: str) -> Locator:
        """Return the product card whose name exactly matches."""
        card = self.inventory_items.filter(
            has=self.page.get_by_text(product_name, exact=True)
        )
        try:
            card.wait_for(state="visible", timeout=self.DEFAULT_TIMEOUT_MS)
        except PlaywrightTimeoutError as exc:
            raise ValueError(
                f"Product not found on inventory page: {product_name!r}"
            ) from exc
        return card

    def add_item_to_cart(self, product_name: str) -> None:
        card = self._item_card(product_name)
        self.click(card.get_by_role("button", name="Add to cart"))

    def add_items_to_cart(self, product_names: list[str]) -> None:
        for product_name in product_names:
            self.add_item_to_cart(product_name)

    def get_cart_count(self) -> int:
        """Return the cart badge as an int (0 when the badge is absent)."""
        if not self.is_visible(self.cart_badge, timeout=1_000):
            return 0
        return int(self.get_text(self.cart_badge))

    def go_to_cart(self) -> None:
        self.click(self.cart_link)