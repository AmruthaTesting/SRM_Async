"""
login.py — LoginPage (async)
────────────────────────────────────────────────────────────────────────────────
Covers the SRM login screen.  All actions are async def + await.

ASYNC CHANGES vs sync version
───────────────────────────────
  from playwright.sync_api  →  from playwright.async_api
  def log_in(...)           →  async def log_in(...)
  self.fill(...)            →  await self.fill(...)
  self.click(...)           →  await self.click(...)
  expect(...).to_be_visible →  await expect(...).to_be_visible(...)
"""

from playwright.async_api import expect                               # ← async_api

from src.config import env
from src.config.logger import logger
from src.pages.base_page import AsyncBasePage
from src.pages.common import CommonElementsPage


class LoginPage(AsyncBasePage):
    def __init__(self, page):
        super().__init__(page)
        self.common = CommonElementsPage(page)

        # ── Locators (defined synchronously — used with await) ────────────────
        self.email        = page.locator('//input[@formcontrolname="username"]')
        self.password     = page.locator('//input[@formcontrolname="password"]')
        self.continue_btn = page.locator('//span[normalize-space()="Continue"]')
        self.local_login  = page.locator('//span[normalize-space()="Local Login"]')
        self.pk1_login    = page.locator('//span[normalize-space()="Pk1Cloud Login"]')
        self.product_logo = page.locator('//img[@src="/assets/logos/Product_Logo.svg"]')
        self.error_toast  = page.locator('.p-toast-message-error, [class*="error-toast"]')

    # ══════════════════════════════════════════════════════════════════════════
    # ACTIONS — all async
    # ══════════════════════════════════════════════════════════════════════════

    async def log_in(self, login: str = None, password: str = None) -> None:   # ← async def
        """
        Log in with credentials (falls back to env.USER / env.PASSWORD).
        Eliminates time.sleep() — Playwright auto-waits via AsyncBasePage.fill().
        """
        login    = login    or env.USER
        password = password or env.PASSWORD

        await self.wait_for_visible(self.email)                        # ← await
        await self.fill(self.email, login)                             # ← await
        await self.fill(self.password, password)                       # ← await
        await self.click(self.continue_btn)                            # ← await
        logger.info(f"Logged in as: {login}")

    async def log_out(self) -> None:                                   # ← async def
        """Click user profile → Log out → wait for login form."""
        await self.click(self.page.locator(self.common.user_profile))  # ← await
        await self.click(
            self.page.locator(self.common.norm_text_span.format("Log out"))  # ← await
        )
        await self.wait_for_visible(self.email)                        # ← await
        logger.info("Logged out successfully")

    async def verify_login_page_visible(self) -> None:                # ← async def
        await expect(self.email).to_be_visible(timeout=10_000)        # ← await
        await expect(self.continue_btn).to_be_visible(timeout=10_000) # ← await

    async def verify_login_failed(self) -> None:                      # ← async def
        await expect(self.error_toast).to_be_visible(timeout=10_000)  # ← await
        logger.info("Login error toast visible — expected for negative test")
