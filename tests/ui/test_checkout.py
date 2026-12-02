"""End-to-end checkout flow for Sauce Demo."""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

STANDARD_USER = "standard_user"
PASSWORD = "secret_sauce"
PRODUCTS = ["Sauce Labs Backpack", "Sauce Labs Bike Light"]
CUSTOMER = {
    "first_name": "Cortex",
    "last_name": "Tester",
    "postal_code": "560001",
}
EXPECTED_CONFIRMATION = "Thank you for your order!"


@pytest.fixture
def inventory_page(page: Page) -> InventoryPage:
    """Log in as standard_user and land on the inventory page."""
    LoginPage(page).open().login(STANDARD_USER, PASSWORD)
    expect(page).to_have_url(re.compile(r"/inventory\.html$"))
    return InventoryPage(page)


@pytest.fixture
def checkout_page(page: Page) -> CheckoutPage:
    return CheckoutPage(page)


@pytest.mark.e2e
@pytest.mark.smoke
def test_end_to_end_checkout(
    inventory_page: InventoryPage, checkout_page: CheckoutPage
) -> None:
    inventory_page.add_items_to_cart(PRODUCTS)

    # Auto-waiting sync point before reading the badge as an integer.
    expect(inventory_page.cart_badge).to_have_text(str(len(PRODUCTS)))
    assert inventory_page.get_cart_count() == 2

    inventory_page.go_to_cart()
    checkout_page.begin_checkout(**CUSTOMER)

    subtotal = checkout_page.get_subtotal()
    tax = checkout_page.get_tax()
    total = checkout_page.get_total()
    assert round(subtotal + tax, 2) == total

    confirmation = checkout_page.finish_order()
    assert confirmation == EXPECTED_CONFIRMATION