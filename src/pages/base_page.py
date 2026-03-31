"""
base_page.py — AsyncBasePage
────────────────────────────────────────────────────────────────────────────────
Parent class for ALL page objects in the SRM async framework.

ASYNC CHANGES vs sync BasePage
────────────────────────────────
  • Every method that calls a Playwright API is now  async def + await
  • Import: playwright.async_api  (not sync_api)
  • Type hint: Page from playwright.async_api
  • expect() must be awaited:  await expect(locator).to_be_visible()

All page objects inherit AsyncBasePage and call super().__init__(page).
"""

import os
from pathlib import Path

from playwright.async_api import Page, Locator, expect, TimeoutError as PWTimeoutError  # ← async_api

from src.config.logger import logger


class AsyncBasePage:
    """Shared async Playwright helpers — all methods are async def."""

    DEFAULT_TIMEOUT: int = 15_000
    SHORT_TIMEOUT:   int = 5_000

    def __init__(self, page: Page):
        self.page = page

    # ══════════════════════════════════════════════════════════════════════════
    # CLICK HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def click(self, locator: Locator, timeout: int = DEFAULT_TIMEOUT) -> None:
        """Wait for visible + enabled, then click."""
        await expect(locator).to_be_visible(timeout=timeout)           # ← await
        await locator.click()                                          # ← await

    async def click_if_visible(self, locator: Locator, timeout: int = SHORT_TIMEOUT) -> bool:
        """Click only if visible. Returns True if clicked."""
        try:
            await locator.wait_for(state="visible", timeout=timeout)  # ← await
            await locator.click()                                      # ← await
            return True
        except PWTimeoutError:
            return False

    async def double_click(self, locator: Locator, timeout: int = DEFAULT_TIMEOUT) -> None:
        await expect(locator).to_be_visible(timeout=timeout)           # ← await
        await locator.dblclick()                                       # ← await

    # ══════════════════════════════════════════════════════════════════════════
    # FILL HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def fill(self, locator: Locator, value: str, timeout: int = DEFAULT_TIMEOUT) -> None:
        """Wait for element, clear, then fill."""
        await expect(locator).to_be_visible(timeout=timeout)           # ← await
        await locator.clear()                                          # ← await
        await locator.fill(value)                                      # ← await

    async def type_slow(self, locator: Locator, value: str, delay: int = 50) -> None:
        """Type character-by-character — for autocomplete fields."""
        await expect(locator).to_be_visible(timeout=self.DEFAULT_TIMEOUT)  # ← await
        await locator.clear()                                          # ← await
        await locator.type(value, delay=delay)                         # ← await

    # ══════════════════════════════════════════════════════════════════════════
    # VISIBILITY / STATE CHECKS
    # ══════════════════════════════════════════════════════════════════════════

    async def is_visible(self, locator: Locator, timeout: int = SHORT_TIMEOUT) -> bool:
        try:
            await locator.wait_for(state="visible", timeout=timeout)  # ← await
            return True
        except PWTimeoutError:
            return False

    async def is_enabled(self, locator: Locator) -> bool:
        return await locator.is_enabled()                              # ← await

    async def wait_for_visible(self, locator: Locator, timeout: int = DEFAULT_TIMEOUT) -> None:
        await locator.wait_for(state="visible", timeout=timeout)       # ← await

    async def wait_for_hidden(self, locator: Locator, timeout: int = DEFAULT_TIMEOUT) -> None:
        await locator.wait_for(state="hidden", timeout=timeout)        # ← await

    # ══════════════════════════════════════════════════════════════════════════
    # NAVIGATION HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def wait_for_url_contains(self, fragment: str, timeout: int = DEFAULT_TIMEOUT) -> None:
        await self.page.wait_for_url(f"**{fragment}**", timeout=timeout)  # ← await

    async def wait_for_load(self, state: str = "networkidle", timeout: int = DEFAULT_TIMEOUT) -> None:
        await self.page.wait_for_load_state(state, timeout=timeout)    # ← await

    # ══════════════════════════════════════════════════════════════════════════
    # DROPDOWN HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def select_dropdown_option(
        self,
        trigger_locator: Locator,
        panel_locator: Locator,
        option_text: str,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        """Open a PrimeNG dropdown and choose an option by text."""
        await self.click(trigger_locator, timeout=timeout)             # ← await
        await panel_locator.wait_for(state="visible", timeout=timeout) # ← await
        option = panel_locator.locator('li[role="option"]', has_text=option_text)
        await expect(option).to_be_visible(timeout=timeout)            # ← await
        await option.click()                                           # ← await
        logger.info(f"Selected dropdown option: '{option_text}'")

    # ══════════════════════════════════════════════════════════════════════════
    # SCREENSHOT HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def take_screenshot(self, name: str = "screenshot", full_page: bool = True) -> bytes:
        """Capture screenshot → saves to reports/screenshots/ → returns bytes."""
        safe_name = name.replace(" ", "_").replace("/", "-")
        path = Path("reports/screenshots") / f"{safe_name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        png_bytes = await self.page.screenshot(path=str(path), full_page=full_page)  # ← await
        logger.info(f"Screenshot saved: {path}")
        return png_bytes

    # ══════════════════════════════════════════════════════════════════════════
    # TEXT / VALUE GETTERS
    # ══════════════════════════════════════════════════════════════════════════

    async def get_text(self, locator: Locator, timeout: int = DEFAULT_TIMEOUT) -> str:
        await expect(locator).to_be_visible(timeout=timeout)           # ← await
        return (await locator.text_content() or "").strip()            # ← await

    async def get_input_value(self, locator: Locator, timeout: int = DEFAULT_TIMEOUT) -> str:
        await expect(locator).to_be_visible(timeout=timeout)           # ← await
        return await locator.input_value()                             # ← await

    # ══════════════════════════════════════════════════════════════════════════
    # SCROLL HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def scroll_into_view(self, locator: Locator) -> None:
        await locator.scroll_into_view_if_needed()                     # ← await

    async def scroll_to_top(self) -> None:
        await self.page.evaluate("window.scrollTo(0, 0)")             # ← await

    async def scroll_to_bottom(self) -> None:
        await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")  # ← await
