"""
common.py — CommonElementsPage (async)
────────────────────────────────────────────────────────────────────────────────
Shared UI elements across pages. All actions are async def + await.
"""

from playwright.async_api import Locator, expect                       # ← async_api

from src.config.logger import logger
from src.pages.base_page import AsyncBasePage


class CommonElementsPage(AsyncBasePage):
    def __init__(self, page):
        super().__init__(page)

        # ── Navigation ────────────────────────────────────────────────────────
        self.app_logo     = page.locator('//img[contains(@src,"logo")]')
        self.user_profile = '//button[contains(@class,"user-profile") or @aria-label="user menu"]'
        self.sidebar      = page.locator('[class*="sidebar"], nav[class*="side"]')

        # ── Generic text locator templates ────────────────────────────────────
        self.norm_text_span  = '//span[normalize-space()="{}"]'
        self.norm_text_div   = '//div[normalize-space()="{}"]'
        self.norm_text_label = '//label[normalize-space()="{}"]'

        # ── Navigation items ──────────────────────────────────────────────────
        self.home_nav_item    = page.locator('//span[normalize-space()="File Runs"]')
        self.account_nav_item = page.locator('//span[normalize-space()="Account"]')
        self.settings_nav     = page.locator('//span[normalize-space()="Settings"]')

        # ── Toast notifications ───────────────────────────────────────────────
        self.success_toast = page.locator('.p-toast-message-success, [class*="toast-success"]')
        self.error_toast   = page.locator('.p-toast-message-error,   [class*="toast-error"]')
        self.warn_toast    = page.locator('.p-toast-message-warn,    [class*="toast-warn"]')

        # ── Loading spinner ───────────────────────────────────────────────────
        self.spinner = page.locator('.p-progress-spinner, [class*="loading-spinner"]')

    # ══════════════════════════════════════════════════════════════════════════
    # ACTIONS — all async
    # ══════════════════════════════════════════════════════════════════════════

    async def wait_for_spinner_to_disappear(self, timeout: int = 30_000) -> None:  # ← async def
        try:
            await self.spinner.wait_for(state="hidden", timeout=timeout)      # ← await
            logger.debug("Spinner disappeared")
        except Exception:
            logger.debug("Spinner not present or already gone")

    async def verify_success_toast(self, timeout: int = 10_000) -> None:      # ← async def
        await expect(self.success_toast).to_be_visible(timeout=timeout)       # ← await
        logger.info("Success toast visible")

    async def dismiss_toast(self) -> None:                                    # ← async def
        if await self.is_visible(self.success_toast):                         # ← await
            await self.success_toast.click()                                  # ← await
        elif await self.is_visible(self.error_toast):                         # ← await
            await self.error_toast.click()                                    # ← await

    async def navigate_to_home(self) -> None:                                 # ← async def
        await self.click(self.home_nav_item)                                  # ← await
        logger.info("Navigated to File Runs")

    async def navigate_to_accounts(self) -> None:                             # ← async def
        await self.click(self.account_nav_item)                               # ← await
        logger.info("Navigated to Account management")

    def get_text_locator(self, text: str) -> Locator:
        return self.page.locator(self.norm_text_span.format(text))
