"""
application.py — Frontend facade (async)
────────────────────────────────────────────────────────────────────────────────
The single object every test receives via the `frontend` async fixture.

ASYNC CHANGES vs sync version
───────────────────────────────
  • Import from playwright.async_api
  • All page methods are now async — callers must await them
  • open_url(), reload() → async def + await page.goto()

Usage in tests (all calls must be awaited):
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.home.click_start_file_runs()
    await frontend.account.select_first_account()
"""

from playwright.async_api import Page                                  # ← async_api

from src.config import env
from src.config.logger import logger
from src.pages.login import LoginPage
from src.pages.account import AccountElementsPage
from src.pages.home import HomeElementsPage
from src.pages.common import CommonElementsPage
from src.utils.helper import UIHelper


class Frontend:
    """Async facade — bundles every page object."""

    def __init__(self, page: Page):
        self.page = page

        # ── Page objects (all async) ──────────────────────────────────────────
        self.auth    = LoginPage(page)
        self.home    = HomeElementsPage(page)
        self.common  = CommonElementsPage(page)
        self.account = AccountElementsPage(page)

        # ── Utilities ─────────────────────────────────────────────────────────
        self.helper     = UIHelper(page)
        self.resolution = env.RESOLUTION

        logger.debug("Async Frontend facade initialised")

    # ── Navigation ────────────────────────────────────────────────────────────

    async def open_url(self, url: str = None) -> None:                        # ← async def
        target = url or env.URL
        await self.page.goto(target)                                          # ← await
        # 'body' may exist but be temporarily hidden by app loaders; 'attached' is more reliable.
        await self.page.wait_for_selector("body", state="attached")           # ← await
        logger.info(f"Opened URL: {target}")

    def get_current_url(self) -> str:
        return self.page.url

    async def set_viewport_size(self, width: int, height: int) -> None:       # ← async def
        await self.page.set_viewport_size({"width": width, "height": height}) # ← await

    async def reload(self) -> None:                                           # ← async def
        await self.page.reload()                                              # ← await
        await self.page.wait_for_selector("body", state="attached")           # ← await
        logger.info("Page reloaded")
