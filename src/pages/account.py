"""
account.py — AccountElementsPage (async)
────────────────────────────────────────────────────────────────────────────────
Covers Account selection page and Account management.
All actions are async def + await.
"""

from playwright.async_api import Locator, expect                       # ← async_api

from src.config.logger import logger
from src.pages.base_page import AsyncBasePage


class AccountElementsPage(AsyncBasePage):
    def __init__(self, page):
        super().__init__(page)

        # ── Page header ───────────────────────────────────────────────────────
        self.page_title = page.locator(
            '//span[normalize-space()="Account"] | //h1[normalize-space()="Account"]'
        )

        # ── Account grid ──────────────────────────────────────────────────────
        self.account_table    = page.locator('table, [class*="account-grid"], [class*="account-list"]')
        self.account_grid     = self.account_table
        self.account_rows     = page.locator('tbody tr, [class*="account-row"]')
        self.first_account    = page.locator('tbody tr:first-child, [class*="account-row"]:first-child')

        # ── Search ────────────────────────────────────────────────────────────
        self.search_input         = page.locator('input[placeholder*="Search"], input[type="search"]')
        self.account_search_box   = self.search_input   # alias used by tests

        # ── Add account ───────────────────────────────────────────────────────
        self.add_account_btn = page.locator(
            '//button[contains(.,"Add Account") or contains(@label,"Add Account")]'
        )

        # ── Account form fields ───────────────────────────────────────────────
        self.account_name_input    = page.locator('//input[@formcontrolname="accountName"]')
        self.account_code_input    = page.locator('//input[@formcontrolname="accountCode"]')
        self.account_status_toggle = page.locator('[formcontrolname="status"], [class*="status-toggle"]')
        self.save_btn = page.locator('//button[normalize-space()="Save" or contains(@label,"Save")]')
        self.cancel_btn = page.locator('//button[normalize-space()="Cancel" or contains(@label,"Cancel")]')

        # ── Action buttons ────────────────────────────────────────────────────
        self.edit_btn   = page.locator('//button[contains(.,"Edit")   or contains(@label,"Edit")]')
        self.delete_btn = page.locator('//button[contains(.,"Delete") or contains(@label,"Delete")]')

        # ── Sub-menu items ────────────────────────────────────────────────────
        self.sub_menu_items = page.locator('[class*="sub-menu"] li, [class*="submenu"] li')

        # ── Status badges ─────────────────────────────────────────────────────
        self.status_active   = page.locator('[class*="badge-active"],  [class*="status-active"]')
        self.status_inactive = page.locator('[class*="badge-inactive"],[class*="status-inactive"]')

    # ══════════════════════════════════════════════════════════════════════════
    # NAVIGATION
    # ══════════════════════════════════════════════════════════════════════════

    async def select_first_account(self) -> None:                             # ← async def
        await expect(self.first_account).to_be_visible(timeout=15_000)        # ← await
        await self.first_account.click()                                      # ← await
        logger.info("Selected first account")

    async def select_account_by_name(self, name: str) -> None:               # ← async def
        row = self.account_rows.filter(has_text=name).first
        await expect(row).to_be_visible(timeout=15_000)                       # ← await
        await row.click()                                                     # ← await
        logger.info(f"Selected account: {name}")

    # ══════════════════════════════════════════════════════════════════════════
    # SEARCH
    # ══════════════════════════════════════════════════════════════════════════

    async def search_account(self, query: str) -> None:                       # ← async def
        await self.fill(self.search_input, query)                             # ← await
        logger.info(f"Searched account: '{query}'")

    # ══════════════════════════════════════════════════════════════════════════
    # ADD / EDIT ACCOUNT
    # ══════════════════════════════════════════════════════════════════════════

    async def click_add_account(self) -> None:                                # ← async def
        await self.click(self.add_account_btn)                                # ← await
        logger.info("Clicked Add Account")

    async def fill_account_name(self, name: str) -> None:                    # ← async def
        await self.fill(self.account_name_input, name)                        # ← await

    async def fill_account_code(self, code: str) -> None:                    # ← async def
        await self.fill(self.account_code_input, code)                        # ← await

    async def fill_all_required_fields(self, name: str = None, code: str = None) -> None:  # ← async def
        from src.utils.test_data import random_account_name, random_account_code
        await self.fill_account_name(name or random_account_name())          # ← await
        await self.fill_account_code(code or random_account_code())          # ← await

    async def save_account(self) -> None:                                     # ← async def
        await self.click(self.save_btn)                                       # ← await
        logger.info("Saved account form")

    async def cancel_account_form(self) -> None:                              # ← async def
        await self.click(self.cancel_btn)                                     # ← await
        logger.info("Cancelled account form")

    # cancel_form alias used in some older tests
    async def cancel_form(self) -> None:
        await self.cancel_account_form()                                      # ← await

    # ══════════════════════════════════════════════════════════════════════════
    # ASSERTIONS
    # ══════════════════════════════════════════════════════════════════════════

    async def verify_account_page_visible(self) -> None:                      # ← async def
        await expect(self.page_title).to_be_visible(timeout=10_000)           # ← await
        logger.info("Account page is visible")

    async def verify_account_in_grid(self, name: str) -> None:               # ← async def
        row = self.account_rows.filter(has_text=name).first
        await expect(row).to_be_visible(timeout=10_000)                       # ← await
        logger.info(f"Account '{name}' found in grid")

    def get_account_row(self, name: str) -> Locator:
        return self.account_rows.filter(has_text=name).first

    async def get_all_sub_menu_items(self) -> list[str]:                      # ← async def
        items = await self.sub_menu_items.all_text_contents()                 # ← await
        return [i.strip() for i in items]
