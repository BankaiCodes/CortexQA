"""Reusable base class wrapping common Playwright Page interactions."""

from __future__ import annotations

from playwright.sync_api import Locator, Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

Target = str | Locator


class BasePage:
    """Thin wrapper around Playwright's Page for shared page-object behaviour."""

    DEFAULT_TIMEOUT_MS = 5_000

    def __init__(self, page: Page) -> None:
        self.page = page

    def _resolve(self, target: Target) -> Locator:
        """Accept either a selector string or an existing Locator."""
        if isinstance(target, Locator):
            return target
        return self.page.locator(target)

    def navigate(self, path: str = "/") -> None:
        """Open a path relative to the configured base_url (or a full URL)."""
        self.page.goto(path)

    def click(self, target: Target) -> None:
        self._resolve(target).click()

    def fill(self, target: Target, value: str) -> None:
        self._resolve(target).fill(value)

    def get_text(self, target: Target) -> str:
        """Return the element's visible text, waiting for it to appear."""
        locator = self._resolve(target)
        locator.wait_for(state="visible", timeout=self.DEFAULT_TIMEOUT_MS)
        return locator.inner_text().strip()

    def is_visible(
        self, target: Target, timeout: float | None = None
    ) -> bool:
        """Return True if the element becomes visible within the timeout."""
        try:
            self._resolve(target).wait_for(
                state="visible", timeout=timeout or self.DEFAULT_TIMEOUT_MS
            )
        except PlaywrightTimeoutError:
            return False
        return True