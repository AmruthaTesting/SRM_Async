"""
home.py — HomeElementsPage (async)
────────────────────────────────────────────────────────────────────────────────
Covers the File Runs Dashboard and complete file-run submission flow.
All actions are async def + await.
"""

import os
from pathlib import Path
from typing import Optional

from playwright.async_api import Locator, expect                       # ← async_api

from src.config.logger import logger
from src.pages.base_page import AsyncBasePage
from src.utils.helper import UIHelper


class HomeElementsPage(AsyncBasePage):
    def __init__(self, page):
        super().__init__(page)
        self.ui = UIHelper(page)
        self.last_uploaded_file_name: Optional[str] = None

        # ── Dashboard ─────────────────────────────────────────────────────────
        self.dashboard_title = page.locator('//span[normalize-space()="FILE RUNS DASHBOARD"]')
        self.start_file_runs_btn = page.locator('//button[contains(@label,"Start File Runs")]')
        self.Stat_file = self.start_file_runs_btn   # alias

        # ── Upload popup ───────────────────────────────────────────────────────
        self.upload_popup          = page.locator('.p-dialog, [role="dialog"]')
        self.upload_input          = page.locator('input[type="file"]')
        self.choose_files_btn      = page.locator('//button[contains(.,"Choose File")]')
        self.run_without_files_btn = page.locator(
            '//button[contains(.,"Run without Files") or contains(.,"Run Without Files")]'
        )
        self.continue_btn    = page.locator('//button[contains(.,"Continue") or normalize-space()="Continue"]')
        self.upload_cancel_btn = page.locator(
            '//button[contains(.,"Cancel") and ancestor::*[contains(@class,"p-dialog")]]'
        )

        # ── Parameters popup ───────────────────────────────────────────────────
        self.params_popup           = page.locator('.p-dialog:visible, [role="dialog"]:visible')
        self.stat_file_process_type = page.locator('div#fileUploadProcess.p-dropdown')
        self.process_type_dropdown  = page.locator(
            '#processType span[role="combobox"], div#fileUploadProcess.p-dropdown'
        )
        self.dropdown_panel  = page.locator('.p-dropdown-panel:visible')
        self.params_save_btn = page.locator('//button[@label="Save" or normalize-space()="Save"]')

        # ── Job Card ───────────────────────────────────────────────────────────
        self.job_card_container = page.locator('.file-run-card, .job-card, [class*="run-card"]')
        self.job_card_status    = page.locator('[class*="status"], [class*="badge"]')
        self.regenerate_btn     = page.locator(
            '//button[contains(.,"Regenerate") or contains(@label,"Regenerate")]'
        )
        self.error_btn = page.locator('//button[contains(.,"Error") or contains(@label,"Error")]')

        # ── Source / Extract tabs ──────────────────────────────────────────────
        self.source_file_tab  = page.locator(
            '//span[normalize-space()="Source File"] | //button[normalize-space()="Source File"]'
        )
        self.extract_file_tab = page.locator(
            '//span[normalize-space()="Extract File"] | //button[normalize-space()="Extract File"]'
        )
        self.download_zip_btn = page.locator(
            '//button[contains(.,"Download") or contains(@label,"Download")]'
        )
        self.file_list_rows = page.locator('[class*="file-row"], tbody tr, [class*="extract-row"]')

        # ── Dashboard filter ───────────────────────────────────────────────────
        self.process_filter_dropdown = page.locator('#processType span[role="combobox"]')

    # ══════════════════════════════════════════════════════════════════════════
    # DASHBOARD
    # ══════════════════════════════════════════════════════════════════════════

    async def verify_dashboard_visible(self, timeout: int = 15_000) -> None:  # ← async def
        await expect(self.dashboard_title).to_be_visible(timeout=timeout)      # ← await
        logger.info("FILE RUNS DASHBOARD is visible")

    # ══════════════════════════════════════════════════════════════════════════
    # UPLOAD POPUP
    # ══════════════════════════════════════════════════════════════════════════

    async def click_start_file_runs(self) -> None:                             # ← async def
        await expect(self.start_file_runs_btn).to_be_visible(timeout=15_000)  # ← await
        await self.start_file_runs_btn.click()                                # ← await
        await expect(self.upload_popup).to_be_visible(timeout=10_000)         # ← await
        logger.info("Clicked Start File Runs — upload popup open")

    async def upload_file(self, file_path: str) -> None:                      # ← async def
        abs_path = os.path.abspath(file_path)
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"Test fixture not found: {abs_path}")
        await self.upload_input.set_input_files(abs_path)                     # ← await
        self.last_uploaded_file_name = Path(abs_path).name
        logger.info(f"Uploaded file: {abs_path}")

    async def click_run_without_files(self) -> None:                          # ← async def
        await expect(self.run_without_files_btn).to_be_visible(timeout=10_000) # ← await
        await self.run_without_files_btn.click()                              # ← await
        await expect(self.continue_btn).to_be_visible(timeout=10_000)         # ← await
        await self.continue_btn.click()                                       # ← await
        logger.info("Clicked Run Without Files → Continue")

    async def cancel_upload(self) -> None:                                    # ← async def
        await self.click(self.upload_cancel_btn)                              # ← await
        await self.wait_for_hidden(self.upload_popup)                         # ← await
        logger.info("Cancelled upload popup")

    # ══════════════════════════════════════════════════════════════════════════
    # PARAMETERS POPUP
    # ══════════════════════════════════════════════════════════════════════════

    async def select_process_type(self, value: str) -> None:                  # ← async def
        await self.select_dropdown_option(                                    # ← await
            trigger_locator=self.stat_file_process_type,
            panel_locator=self.dropdown_panel,
            option_text=value,
        )
        logger.info(f"Selected process type: {value}")

    async def save_parameters(self) -> None:                                  # ← async def
        await expect(self.params_save_btn).to_be_visible(timeout=10_000)      # ← await
        await self.params_save_btn.click()                                    # ← await
        await self.wait_for_hidden(self.params_popup)                         # ← await
        logger.info("Saved parameters — popup closed")

    # ══════════════════════════════════════════════════════════════════════════
    # JOB CARD
    # ══════════════════════════════════════════════════════════════════════════

    def get_job_card(self, card_text: str | None = None) -> Locator:
        if card_text:
            return self.job_card_container.filter(has_text=card_text).first
        return self.job_card_container.first

    async def verify_job_card_exists(self, card_text: str | None = None, timeout: int = 30_000) -> Locator:
        card = self.get_job_card(card_text or self.last_uploaded_file_name)
        await expect(card).to_be_visible(timeout=timeout)
        logger.info(f"Job card present on dashboard: {card_text or self.last_uploaded_file_name or 'first visible card'}")
        return card

    async def wait_for_job_card(self, card_text: str | None = None, timeout: int = 30_000) -> Locator:
        card = self.get_job_card(card_text or self.last_uploaded_file_name)
        await expect(card).to_be_visible(timeout=timeout)
        logger.info(f"Job card visible for: {card_text or self.last_uploaded_file_name or 'first visible card'}")
        return card

    async def open_job_card(self, card_text: str | None = None, timeout: int = 30_000) -> Locator:
        card = await self.wait_for_job_card(card_text=card_text, timeout=timeout)
        await card.click()
        logger.info(f"Opened job card: {card_text or self.last_uploaded_file_name or 'first visible card'}")
        return card

    def get_job_card_button(self, label: str, card_text: str | None = None) -> Locator:
        card = self.get_job_card(card_text or self.last_uploaded_file_name)
        return card.locator("button", has_text=label).first

    async def click_regenerate(self) -> None:                                 # ← async def
        await self.click(self.regenerate_btn)                                 # ← await
        logger.info("Clicked Regenerate")

    async def click_error_button(self) -> None:                               # ← async def
        await self.click(self.error_btn)                                      # ← await
        logger.info("Clicked Error button")

    # ══════════════════════════════════════════════════════════════════════════
    # SOURCE FILE & EXTRACT FILE TABS
    # ══════════════════════════════════════════════════════════════════════════

    async def open_source_file_tab(self) -> None:                             # ← async def
        await expect(self.source_file_tab).to_be_visible(timeout=10_000)      # ← await
        await self.source_file_tab.click()                                    # ← await
        logger.info("Opened Source File tab")

    async def open_extract_file_tab(self) -> None:                            # ← async def
        await expect(self.extract_file_tab).to_be_visible(timeout=10_000)     # ← await
        await self.extract_file_tab.click()                                   # ← await
        logger.info("Opened Extract File tab")

    async def download_zip(self):                                             # ← async def
        """Click Download and return the Playwright Download object."""
        await expect(self.download_zip_btn).to_be_visible(timeout=30_000)
        async with self.page.expect_download() as dl_info:                    # ← async with
            await self.download_zip_btn.click()                               # ← await
        download = await dl_info.value                                        # ← await
        logger.info(f"Downloaded ZIP: {download.suggested_filename}")
        return download

    # ══════════════════════════════════════════════════════════════════════════
    # DASHBOARD FILTER
    # ══════════════════════════════════════════════════════════════════════════

    async def filter_by_process_type(self, value: str) -> None:               # ← async def
        await self.process_filter_dropdown.click()                            # ← await
        await self.page.get_by_role("option", name=value).click()             # ← await
        logger.info(f"Filtered dashboard by process type: {value}")

    def dropdown_option(self, value: str) -> Locator:
        panel = self.page.locator(".p-dropdown-panel:visible")
        return panel.locator('li[role="option"]', has_text=value)
