"""
helper.py — UIHelper (async)
────────────────────────────────────────────────────────────────────────────────
General-purpose UI utilities.  All methods that call Playwright APIs are async.
"""

from typing import Optional

from playwright.async_api import Page, Locator, expect                 # ← async_api

from src.config.logger import logger


class UIHelper:
    def __init__(self, page: Page):
        self.page = page

    # ══════════════════════════════════════════════════════════════════════════
    # TABLE HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def get_column_index(
        self, column_name: str, table_locator: Optional[Locator] = None
    ) -> int:                                                                  # ← async def
        scope = table_locator or self.page.locator("//table")
        headers = await scope.locator("//th[@role='columnheader']").all_text_contents()  # ← await
        headers = [h.strip() for h in headers]
        try:
            idx = headers.index(column_name) + 1
            logger.debug(f"Column '{column_name}' at index {idx}")
            return idx
        except ValueError:
            raise AssertionError(f"Column '{column_name}' not found. Headers: {headers}")

    async def assert_cell_value_by_column_name(
        self,
        column_name: str,
        expected_value: str,
        row_index: int = 1,
        table_locator: Optional[Locator] = None,
    ) -> None:                                                                 # ← async def
        scope   = table_locator or self.page.locator("//table")
        col_idx = await self.get_column_index(column_name, scope)             # ← await
        cell    = scope.locator(f"//tbody//tr[{row_index}]//td[{col_idx}]")
        await expect(cell).to_contain_text(expected_value, timeout=10_000)    # ← await
        actual = (await cell.text_content() or "").strip()                    # ← await
        logger.info(f"Cell [{row_index}][{column_name}]: expected='{expected_value}' actual='{actual}' ✅")

    async def get_all_row_values_in_column(
        self, column_name: str, table_locator: Optional[Locator] = None
    ) -> list[str]:                                                            # ← async def
        scope   = table_locator or self.page.locator("//table")
        col_idx = await self.get_column_index(column_name, scope)             # ← await
        cells   = await scope.locator(f"//tbody//tr//td[{col_idx}]").all_text_contents()  # ← await
        return [c.strip() for c in cells]

    async def get_input_value(self, locator: Locator, timeout: int = 15_000) -> str:  # ← async def
        await expect(locator).to_be_visible(timeout=timeout)                  # ← await
        return await locator.input_value()                                    # ← await

    # ══════════════════════════════════════════════════════════════════════════
    # LIST / ITEM SELECTION
    # ══════════════════════════════════════════════════════════════════════════

    async def search_list_by_text(
        self, selector: str, value: str, double: bool = False
    ) -> str:                                                                  # ← async def
        element = self.page.locator(selector, has_text=value)
        await expect(element).to_be_visible()                                 # ← await
        if double:
            await element.dblclick()                                          # ← await
        else:
            await element.click()                                             # ← await
        result = (await element.text_content() or "").strip()                 # ← await
        logger.info(f"Picked list item '{value}'")
        return result

    async def scroll_to_text_value(self, text: str) -> None:                  # ← async def
        el = self.page.locator(f"text={text}")
        await el.scroll_into_view_if_needed()                                 # ← await
        await el.click()                                                      # ← await
        logger.info(f"Scrolled to and clicked '{text}'")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    def get_tab(self, name: str) -> Locator:
        return self.page.locator(f'//*[@role="tablist"]//span[text()="{name}"]')

    async def click_tab(self, name: str) -> None:                             # ← async def
        tab = self.get_tab(name)
        await expect(tab).to_be_visible()                                     # ← await
        await tab.click()                                                     # ← await
        logger.info(f"Clicked tab: '{name}'")

    # ══════════════════════════════════════════════════════════════════════════
    # SCROLL HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def scroll_to_top(self) -> None:                                    # ← async def
        await self.page.evaluate("window.scrollTo(0, 0)")                    # ← await

    async def scroll_to_bottom(self) -> None:                                 # ← async def
        await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")  # ← await

    async def scroll_element_into_view(self, locator: Locator) -> None:       # ← async def
        await locator.scroll_into_view_if_needed()                            # ← await

    # ══════════════════════════════════════════════════════════════════════════
    # DOWNLOAD HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def save_download(self, download, destination: str) -> str:         # ← async def
        import os
        os.makedirs(os.path.dirname(destination) or ".", exist_ok=True)
        await download.save_as(destination)                                   # ← await
        logger.info(f"Download saved: {destination}")
        return destination

    # ══════════════════════════════════════════════════════════════════════════
    # GENERIC ASSERTIONS
    # ══════════════════════════════════════════════════════════════════════════

    async def assert_text_present(self, text: str, timeout: int = 10_000) -> None:  # ← async def
        locator = self.page.get_by_text(text, exact=False)
        await expect(locator).to_be_visible(timeout=timeout)                  # ← await
        logger.info(f"Text present: '{text}'")

    def assert_url_contains(self, fragment: str) -> None:
        assert fragment in self.page.url, (
            f"URL '{self.page.url}' does not contain '{fragment}'"
        )
        logger.info(f"URL contains: '{fragment}'")

    async def count_elements(self, locator: Locator) -> int:                  # ← async def
        count = await locator.count()                                         # ← await
        logger.debug(f"Element count: {count}")
        return count
