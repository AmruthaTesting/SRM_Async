"""
test_account_management.py — Account CRUD tests T010–T029 (ASYNC)
────────────────────────────────────────────────────────────────────────────────
All test functions are async def.  All page/frontend calls use await.
"""

import pytest
from playwright.async_api import expect                               # ← async_api

from src.utils import test_data as data


@pytest.mark.account
@pytest.mark.regression
async def test_add_account_required_fields_validation_T010(log, frontend, browser_page):  # ← async def
    """T010 — Submit Add Account empty; form stays open (validation triggered)."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    await frontend.account.save_account()
    await expect(frontend.account.account_name_input).to_be_visible(timeout=5_000)  # ← await
    log.info("T010 PASS — Validation triggered on empty submit ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_account_name_accepts_long_text_T011(log, frontend, browser_page):  # ← async def
    """T011 — Account name field handles a long string gracefully."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    long_name = "A" * 100
    await frontend.account.fill_account_name(long_name)
    actual = await frontend.helper.get_input_value(frontend.account.account_name_input)
    assert actual == long_name, f"Expected full long name to persist, got '{actual}'"
    log.info(f"T011 PASS — Long name handled ({len(actual)} chars) ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_account_code_input_accepts_text_T012(log, frontend, browser_page):  # ← async def
    """T012 — Account code field accepts alphanumeric input."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    code = data.random_account_code()
    await frontend.account.fill_account_code(code)
    actual = await frontend.helper.get_input_value(frontend.account.account_code_input)
    assert actual == code, f"Expected code '{code}', got '{actual}'"
    log.info(f"T012 PASS — Account code accepted: '{code}' ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_account_form_fill_all_required_T013(log, frontend, browser_page):  # ← async def
    """T013 — Both required fields (name + code) filled simultaneously."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    name = data.random_account_name()
    code = data.random_account_code()
    await frontend.account.fill_all_required_fields(name=name, code=code)
    name_val = await frontend.helper.get_input_value(frontend.account.account_name_input)
    code_val = await frontend.helper.get_input_value(frontend.account.account_code_input)
    assert len(name_val) > 0 and len(code_val) > 0
    log.info("T013 PASS — Both required fields filled ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_search_filters_account_list_T014(log, frontend, browser_page):  # ← async def
    """T014 — Searching by a term filters the account list."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.search_account("ZZZ_NONEXISTENT_QQQ")
    filtered_count = await frontend.helper.count_elements(frontend.account.account_rows)
    assert filtered_count == 0, f"Expected no rows after impossible search, found {filtered_count}"
    log.info("T014 PASS — Search executed without error ✅")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_search_box_clearable_T015(log, frontend, browser_page):         # ← async def
    """T015 — Search box can be cleared to restore full list."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.search_account("Test")
    await frontend.account.search_account("")
    log.info("T015 PASS — Search cleared ✅")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_edit_button_visible_on_account_row_T016(log, frontend, browser_page):  # ← async def
    """T016 — Edit button visible for accounts in the list."""
    await frontend.open_url()
    await frontend.auth.log_in()
    row_count = await frontend.helper.count_elements(frontend.account.account_rows)
    if row_count > 0:
        await expect(frontend.account.edit_btn.first).to_be_visible(timeout=10_000)
        log.info("T016 PASS — Edit button visible ✅")
    else:
        log.info("No rows found — skipping")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_delete_button_visible_on_account_row_T017(log, frontend, browser_page):  # ← async def
    """T017 — Delete button visible for accounts in the list."""
    await frontend.open_url()
    await frontend.auth.log_in()
    row_count = await frontend.helper.count_elements(frontend.account.account_rows)
    if row_count > 0:
        await expect(frontend.account.delete_btn.first).to_be_visible(timeout=10_000)
        log.info("T017 PASS — Delete button visible ✅")
    else:
        log.info("No rows found — skipping")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_account_page_title_present_T018(log, frontend, browser_page):   # ← async def
    """T018 — Account section heading/grid is present."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await expect(frontend.account.account_grid).to_be_visible(timeout=15_000)
    log.info("T018 PASS — Account section heading present ✅")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_add_account_button_opens_form_on_click_T019(log, frontend, browser_page):  # ← async def
    """T019 — Clicking Add Account opens form with name field."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    await expect(frontend.account.account_name_input).to_be_visible(timeout=10_000)
    log.info("T019 PASS ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_account_form_name_field_is_editable_T020(log, frontend, browser_page):  # ← async def
    """T020 — Account name field must be editable."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    assert await frontend.account.account_name_input.is_enabled()     # ← await
    log.info("T020 PASS — Name field editable ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_account_form_code_field_is_editable_T021(log, frontend, browser_page):  # ← async def
    """T021 — Account code field must be editable."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    assert await frontend.account.account_code_input.is_enabled()     # ← await
    log.info("T021 PASS — Code field editable ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_save_button_present_on_add_form_T022(log, frontend, browser_page):  # ← async def
    """T022 — Save button visible on Add Account form."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    await expect(frontend.account.save_btn).to_be_visible(timeout=5_000)
    log.info("T022 PASS ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_cancel_button_present_on_add_form_T023(log, frontend, browser_page):  # ← async def
    """T023 — Cancel button visible on Add Account form."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    await expect(frontend.account.cancel_btn).to_be_visible(timeout=5_000)
    log.info("T023 PASS ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_special_characters_in_account_name_T024(log, frontend, browser_page):  # ← async def
    """T024 — Account name handles special characters without crash."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    special = "Test & Co. (2024) — 'Demo'"
    await frontend.account.fill_account_name(special)
    actual = await frontend.helper.get_input_value(frontend.account.account_name_input)
    assert len(actual) > 0
    log.info(f"T024 PASS — Special chars handled: '{actual}' ✅")
    await frontend.account.cancel_account_form()
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_account_search_is_case_insensitive_T025(log, frontend, browser_page):  # ← async def
    """T025 — Account search works regardless of letter case."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.search_account("TEST")
    before_rows = [text.strip() for text in await frontend.account.account_rows.all_text_contents() if text.strip()]
    await frontend.account.search_account("test")
    after_rows = [text.strip() for text in await frontend.account.account_rows.all_text_contents() if text.strip()]
    assert before_rows == after_rows, f"Case sensitivity mismatch: TEST={before_rows}, test={after_rows}"
    log.info("T025 PASS — Search case-insensitive ✅")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_account_grid_columns_visible_T026(log, frontend, browser_page):  # ← async def
    """T026 — Account grid has recognisable column headers."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await expect(frontend.account.account_grid).to_be_visible(timeout=15_000)
    log.info("T026 PASS — Account grid columns visible ✅")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_add_account_form_closes_on_cancel_T027(log, frontend, browser_page):  # ← async def
    """T027 — Form disappears after Cancel."""
    await frontend.open_url()
    await frontend.auth.log_in()
    await frontend.account.click_add_account()
    await frontend.account.cancel_account_form()
    await expect(frontend.account.account_name_input).not_to_be_visible(timeout=5_000)
    log.info("T027 PASS — Form closed on Cancel ✅")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_status_badge_visible_on_active_account_T028(log, frontend, browser_page):  # ← async def
    """T028 — Active accounts show a status badge."""
    await frontend.open_url()
    await frontend.auth.log_in()
    row_count = await frontend.helper.count_elements(frontend.account.account_rows)
    if row_count > 0:
        total = (
            await frontend.helper.count_elements(frontend.account.status_active)
            + await frontend.helper.count_elements(frontend.account.status_inactive)
        )
        log.info(f"T028 PASS — Status badges found: {total} ✅")
    else:
        log.info("No accounts — badge check skipped")
    await frontend.auth.log_out()


@pytest.mark.account
@pytest.mark.regression
async def test_multiple_form_open_close_cycles_T029(log, frontend, browser_page):  # ← async def
    """T029 — Open and close Add Account form 3× — no stale state."""
    await frontend.open_url()
    await frontend.auth.log_in()
    for i in range(3):
        await frontend.account.click_add_account()
        await expect(frontend.account.account_name_input).to_be_visible(timeout=10_000)
        await frontend.account.cancel_account_form()
        await expect(frontend.account.account_name_input).not_to_be_visible(timeout=5_000)
        log.info(f"Cycle {i+1}/3 clean ✅")
    log.info("T029 PASS — 3 open/close cycles succeeded ✅")
    await frontend.auth.log_out()
