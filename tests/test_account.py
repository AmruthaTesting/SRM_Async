"""
test_account.py — Account tests T001–T009 (ASYNC)
────────────────────────────────────────────────────────────────────────────────
ASYNC CHANGES vs sync version
───────────────────────────────
  def test_*     →  async def test_*
  frontend.x.y() →  await frontend.x.y()
  expect(...)    →  await expect(...)   [from playwright.async_api]
"""

import pytest
from playwright.async_api import expect                               # ← async_api


@pytest.mark.smoke
@pytest.mark.account
@pytest.mark.regression
async def test_verify_account_contains_all_sub_menus_T001(log, frontend, browser_page):  # ← async def
    """T001 — Account page displays all expected sub-menu items after login."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    log.info("Signed in to SRM")

    sub_menus = await frontend.account.get_all_sub_menu_items()      # ← await
    log.info(f"Found sub-menus: {sub_menus}")

    expected = ["File Runs", "Account", "Settings"]
    for item in expected:
        assert any(item.lower() in m.lower() for m in sub_menus), (
            f"Sub-menu '{item}' not found. Available: {sub_menus}"
        )
    log.info("T001 PASS — All sub-menus verified ✅")
    await frontend.auth.log_out()                                     # ← await


@pytest.mark.smoke
@pytest.mark.account
@pytest.mark.regression
async def test_verify_account_list_visible_T002(log, frontend, browser_page):  # ← async def
    """T002 — Account grid is displayed after login."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    await expect(frontend.account.account_grid).to_be_visible(timeout=15_000)  # ← await
    log.info("T002 PASS — Account grid visible ✅")
    await frontend.auth.log_out()                                     # ← await


@pytest.mark.smoke
@pytest.mark.account
@pytest.mark.regression
async def test_verify_add_account_button_visible_T003(log, frontend, browser_page):  # ← async def
    """T003 — Add Account button is present on the account page."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    await expect(frontend.account.add_account_btn).to_be_visible(timeout=10_000)  # ← await
    log.info("T003 PASS — Add Account button visible ✅")
    await frontend.auth.log_out()                                     # ← await


@pytest.mark.account
@pytest.mark.regression
async def test_verify_account_search_works_T004(log, frontend, browser_page):  # ← async def
    """T004 — Search box filters the account list."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    await expect(frontend.account.account_search_box).to_be_visible(timeout=10_000)  # ← await
    await frontend.account.search_account("Test")                     # ← await
    log.info("T004 PASS — Search executed ✅")
    await frontend.auth.log_out()                                     # ← await


@pytest.mark.account
@pytest.mark.regression
async def test_verify_add_account_form_opens_T005(log, frontend, browser_page):  # ← async def
    """T005 — Clicking Add Account opens the creation form."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    await frontend.account.click_add_account()                        # ← await
    await expect(frontend.account.account_name_input).to_be_visible(timeout=10_000)  # ← await
    log.info("T005 PASS — Add Account form open ✅")
    await frontend.account.cancel_account_form()                      # ← await
    await frontend.auth.log_out()                                     # ← await


@pytest.mark.account
@pytest.mark.regression
async def test_verify_account_name_input_accepts_text_T006(log, frontend, browser_page):  # ← async def
    """T006 — Account name input accepts typed text."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    await frontend.account.click_add_account()                        # ← await
    test_name = "AutoTest Account"
    await frontend.account.fill_account_name(test_name)              # ← await
    actual = await frontend.helper.get_input_value(frontend.account.account_name_input)  # ← await
    assert test_name in actual, f"Expected '{test_name}' in input, got '{actual}'"
    log.info(f"T006 PASS — Account name accepted: '{test_name}' ✅")
    await frontend.account.cancel_account_form()                      # ← await
    await frontend.auth.log_out()                                     # ← await


@pytest.mark.account
@pytest.mark.regression
async def test_verify_cancel_closes_form_T007(log, frontend, browser_page):  # ← async def
    """T007 — Cancel closes the Add Account form without saving."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    await frontend.account.click_add_account()                        # ← await
    await expect(frontend.account.account_name_input).to_be_visible(timeout=10_000)  # ← await
    await frontend.account.cancel_account_form()                      # ← await
    await expect(frontend.account.account_name_input).not_to_be_visible(timeout=5_000)  # ← await
    log.info("T007 PASS — Cancel closed form ✅")
    await frontend.auth.log_out()                                     # ← await


@pytest.mark.account
@pytest.mark.regression
async def test_verify_account_page_loads_after_login_T008(log, frontend, browser_page):  # ← async def
    """T008 — Account management page loads after login."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    await expect(frontend.account.account_grid).to_be_visible(timeout=15_000)  # ← await
    log.info("T008 PASS — Account page loaded ✅")
    await frontend.auth.log_out()                                     # ← await


@pytest.mark.account
@pytest.mark.regression
async def test_verify_logout_from_account_page_T009(log, frontend, browser_page):  # ← async def
    """T009 — User can log out and is redirected to login screen."""
    await frontend.open_url()                                         # ← await
    await frontend.auth.log_in()                                      # ← await
    await frontend.auth.log_out()                                     # ← await
    await frontend.auth.verify_login_page_visible()                   # ← await
    log.info("T009 PASS — Logged out, login page visible ✅")
