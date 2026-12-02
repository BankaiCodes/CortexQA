"""Data-driven authentication tests for Sauce Demo."""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage

VALID_LOGIN_DATA = [
    pytest.param(
        "standard_user",
        "secret_sauce",
        "/inventory.html",
        id="valid-standard-user",
    ),
]

INVALID_LOGIN_DATA = [
    pytest.param(
        "locked_out_user",
        "secret_sauce",
        "Epic sadface: Sorry, this user has been locked out.",
        id="locked-out-user",
    ),
    pytest.param(
        "standard_user",
        "wrong_pass",
        "Epic sadface: Username and password do not match any user "
        "in this service",
        id="invalid-password",
    ),
    pytest.param(
        "",
        "",
        "Epic sadface: Username is required",
        id="empty-credentials",
    ),
]


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page).open()


@pytest.mark.auth
@pytest.mark.smoke
@pytest.mark.parametrize(
    ("username", "password", "expected_path"), VALID_LOGIN_DATA
)
def test_valid_login_redirects_to_inventory(
    login_page: LoginPage,
    page: Page,
    username: str,
    password: str,
    expected_path: str,
) -> None:
    login_page.login(username, password)

    expect(page).to_have_url(re.compile(f"{re.escape(expected_path)}$"))


@pytest.mark.auth
@pytest.mark.parametrize(
    ("username", "password", "expected_error"), INVALID_LOGIN_DATA
)
def test_invalid_login_shows_error(
    login_page: LoginPage,
    page: Page,
    username: str,
    password: str,
    expected_error: str,
) -> None:
    login_page.login(username, password)

    expect(login_page.error_message).to_be_visible()
    assert login_page.get_error_message() == expected_error
    expect(page).not_to_have_url(re.compile(r"/inventory\.html$"))