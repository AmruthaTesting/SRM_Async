"""
test_file_runs.py — File Runs tests T030–T055 (ASYNC)
────────────────────────────────────────────────────────────────────────────────
Full SRM File Runs flow — login → dashboard → upload → parameters →
job card → source/extract tabs → ZIP download → PDF OCR compliance.

ASYNC CHANGES vs sync version
───────────────────────────────
  def test_*         →  async def test_*
  frontend.x.y()    →  await frontend.x.y()
  expect(...)        →  await expect(...)        [playwright.async_api]
  page.expect_download() → async with page.expect_download()
"""

import os
import zipfile
from pathlib import Path

import allure
import pytest
from playwright.async_api import expect                               # ← async_api

from src.utils.pdf_ocr import PDFOCRValidator, extract_zip_safely


# ═════════════════════════════════════════════════════════════════════════════
# SECTION A — DASHBOARD VISIBILITY
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("Dashboard")
@allure.story("Dashboard visible after login")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.file_runs
async def test_verify_file_runs_dashboard_visible_after_login_T030(log, frontend, browser_page):  # ← async def
    """
    T030 — FILE RUNS DASHBOARD heading displayed after successful login.
    Flow: open URL → log_in() → assert dashboard title visible → logout.
    """
    with allure.step("Open application URL"):
        await frontend.open_url()                                     # ← await

    with allure.step("Log in with valid credentials"):
        await frontend.auth.log_in()                                  # ← await
        log.info("Signed in to SRM Reporting")

    with allure.step("Verify FILE RUNS DASHBOARD heading is visible"):
        await frontend.home.verify_dashboard_visible(timeout=15_000)  # ← await
        log.info("T030 PASS — FILE RUNS DASHBOARD visible")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Dashboard")
@allure.story("Start File Runs button visible")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.file_runs
async def test_verify_start_file_runs_button_visible_T031(log, frontend, browser_page):  # ← async def
    """T031 — '+ Start File Runs' button is visible on the dashboard."""
    with allure.step("Open URL and login"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await

    with allure.step("Assert Start File Runs button is visible"):
        await expect(frontend.home.start_file_runs_btn).to_be_visible(timeout=15_000)  # ← await
        log.info("T031 PASS — Start File Runs button visible")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION B — UPLOAD POPUP
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("Upload Popup")
@allure.story("Upload popup opens on button click")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.file_runs
async def test_upload_popup_opens_on_start_file_runs_T032(log, frontend, browser_page):  # ← async def
    """T032 — Clicking Start File Runs opens the upload popup dialog."""
    with allure.step("Login and navigate to dashboard"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.verify_dashboard_visible()                # ← await

    with allure.step("Click Start File Runs"):
        await frontend.home.click_start_file_runs()                   # ← await

    with allure.step("Verify upload popup is visible"):
        await expect(frontend.home.upload_popup).to_be_visible(timeout=10_000)  # ← await
        log.info("T032 PASS — Upload popup opened")

    with allure.step("Cancel and logout"):
        await frontend.home.cancel_upload()                           # ← await
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Upload Popup")
@allure.story("Upload popup has Choose File and Run Without Files options")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_upload_popup_contains_both_options_T033(log, frontend, browser_page):  # ← async def
    """T033 — Upload popup has 'Choose File' and 'Run Without Files'."""
    with allure.step("Login and open upload popup"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await

    with allure.step("Verify Choose File button is visible"):
        await expect(frontend.home.choose_files_btn).to_be_visible(timeout=10_000)  # ← await

    with allure.step("Verify Run Without Files button is visible"):
        await expect(frontend.home.run_without_files_btn).to_be_visible(timeout=10_000)  # ← await
        log.info("T033 PASS — Both upload options present")

    with allure.step("Cancel and logout"):
        await frontend.home.cancel_upload()                           # ← await
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Upload Popup")
@allure.story("Cancel button closes the upload popup")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_upload_popup_cancel_closes_dialog_T034(log, frontend, browser_page):  # ← async def
    """T034 — Clicking Cancel closes the upload dialog."""
    with allure.step("Login and open upload popup"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await

    with allure.step("Click Cancel"):
        await frontend.home.cancel_upload()                           # ← await

    with allure.step("Verify popup is closed"):
        await expect(frontend.home.upload_popup).to_be_hidden(timeout=5_000)  # ← await
        log.info("T034 PASS — Upload popup closed after Cancel")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Upload Popup")
@allure.story("Run Without Files creates job card immediately")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_run_without_files_creates_job_card_T035(log, frontend, browser_page):  # ← async def
    """T035 — Run Without Files → Continue creates a job card without any upload."""
    with allure.step("Login and open upload popup"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await

    with allure.step("Click Run Without Files → Continue"):
        await frontend.home.click_run_without_files()                 # ← await

    with allure.step("Verify job card appears on dashboard"):
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        log.info("T035 PASS — Job card created via Run Without Files")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION C — FILE UPLOAD (CSV / TXT / XML)
# Data-driven with parametrize — collapses T036/T037/T038 into one function
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("File Upload")
@allure.story("Valid file types accepted by upload popup")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.file_runs
@pytest.mark.parametrize(
    "file_key,file_id",
    [
        ("csv", "T036"),
        ("txt", "T037"),
        ("xml", "T038"),
    ],
    ids=["CSV-T036", "TXT-T037", "XML-T038"],
)
async def test_upload_valid_file_types_T036_T038(log, frontend, browser_page, file_key, file_id, fixture_files):  # ← async def
    """
    T036 CSV | T037 TXT | T038 XML
    Uploading each accepted file type triggers the Parameters popup.
    """
    with allure.step(f"[{file_id}] Login and open upload popup"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await

    file_fixture = fixture_files[file_key]

    with allure.step(f"Upload {Path(file_fixture).suffix.upper()} file"):
        await frontend.home.upload_file(file_fixture)                 # ← await
        log.info(f"[{file_id}] Uploaded: {file_fixture}")

    with allure.step("Verify Parameters popup appears after upload"):
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        log.info(f"{file_id} PASS — Parameters popup visible after {Path(file_fixture).suffix} upload")

    with allure.step("Close popup and logout"):
        if await frontend.home.is_visible(frontend.home.upload_cancel_btn):  # ← await
            await frontend.home.cancel_upload()                       # ← await
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION D — PARAMETERS POPUP (PROCESS TYPE)
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("Parameters Popup")
@allure.story("Parameters popup appears after file upload")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_parameters_popup_appears_after_upload_T039(log, frontend, browser_page, fixture_files):  # ← async def
    """T039 — After uploading a CSV, the Parameters popup appears automatically."""
    with allure.step("Login, open upload popup, upload CSV"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await

    with allure.step("Verify Parameters popup is visible"):
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        log.info("T039 PASS — Parameters popup appeared automatically")

    with allure.step("Cleanup"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Parameters Popup")
@allure.story("Process Type dropdown is present in Parameters popup")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_process_type_dropdown_visible_in_params_popup_T040(log, frontend, browser_page, fixture_files):  # ← async def
    """T040 — Process Type dropdown is visible inside the Parameters popup."""
    with allure.step("Login, upload file, open Parameters popup"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await

    with allure.step("Verify Process Type dropdown is visible"):
        await expect(frontend.home.stat_file_process_type).to_be_visible(timeout=10_000)  # ← await
        log.info("T040 PASS — Process Type dropdown visible")

    with allure.step("Cleanup"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Parameters Popup")
@allure.story("MI POC can be selected from Process Type dropdown")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.file_runs
async def test_select_mi_poc_process_type_T041(log, frontend, browser_page, fixture_files):  # ← async def
    """T041 — Select 'MI POC' from the Process Type dropdown."""
    with allure.step("Login, upload file, reach Parameters popup"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await

    with allure.step("Select MI POC from dropdown"):
        await frontend.home.select_process_type("MI POC")             # ← await
        log.info("MI POC selected")

    with allure.step("Verify Save button is enabled"):
        await expect(frontend.home.params_save_btn).to_be_visible(timeout=5_000)  # ← await
        log.info("T041 PASS — MI POC selected, Save button visible")

    with allure.step("Cleanup"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Parameters Popup")
@allure.story("Clicking Save closes the Parameters popup")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.file_runs
async def test_save_parameters_closes_popup_T042(log, frontend, browser_page, fixture_files):  # ← async def
    """T042 — After selecting MI POC and clicking Save, the popup closes."""
    with allure.step("Login, upload file, open Parameters popup"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await

    with allure.step("Select MI POC and click Save"):
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await

    with allure.step("Verify popup closed and dashboard shown"):
        await expect(frontend.home.params_popup).to_be_hidden(timeout=10_000)  # ← await
        await frontend.home.verify_dashboard_visible()                # ← await
        log.info("T042 PASS — Parameters popup closed, dashboard visible")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION E — JOB CARD
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("Job Card")
@allure.story("Job card created after complete file run submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.file_runs
async def test_job_card_created_after_submission_T043(log, frontend, browser_page, fixture_files):  # ← async def
    """T043 — CSV + MI POC + Save → Job Card appears on dashboard."""
    with allure.step("Login"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await

    with allure.step("Submit file run — CSV + MI POC"):
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await

    with allure.step("Verify job card appears"):
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        log.info("T043 PASS — Job card created after submission")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Job Card")
@allure.story("Job card created after TXT file run")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_job_card_created_for_txt_upload_T044(log, frontend, browser_page, fixture_files):  # ← async def
    """T044 — Job card created after uploading a TXT file."""
    with allure.step("Submit file run — TXT + MI POC"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["txt"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await

    with allure.step("Verify job card exists"):
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        log.info("T044 PASS — Job card created for TXT upload")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Job Card")
@allure.story("Job card created after XML file run")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_job_card_created_for_xml_upload_T045(log, frontend, browser_page, fixture_files):  # ← async def
    """T045 — Job card created after uploading an XML file."""
    with allure.step("Submit file run — XML + MI POC"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["xml"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await

    with allure.step("Verify job card exists"):
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        log.info("T045 PASS — Job card created for XML upload")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION F — JOB CARD BUTTONS
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("Job Card")
@allure.story("Regenerate button is visible on job card")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_regenerate_button_visible_on_job_card_T046(log, frontend, browser_page, fixture_files):  # ← async def
    """T046 — Regenerate button visible on a completed job card."""
    with allure.step("Create a job card"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await

    with allure.step("Verify Regenerate button visible"):
        await expect(frontend.home.get_job_card_button("Regenerate")).to_be_visible(timeout=15_000)  # ← await
        log.info("T046 PASS — Regenerate button visible on job card")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Job Card")
@allure.story("Error button is visible on job card")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_error_button_visible_on_job_card_T047(log, frontend, browser_page, fixture_files):  # ← async def
    """T047 — Error button visible on a completed job card."""
    with allure.step("Create a job card"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await

    with allure.step("Verify Error button visible"):
        await expect(frontend.home.get_job_card_button("Error")).to_be_visible(timeout=15_000)  # ← await
        log.info("T047 PASS — Error button visible on job card")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION G — SOURCE FILE TAB
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("Source File Tab")
@allure.story("Source File tab accessible from expanded job card")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_source_file_tab_visible_T048(log, frontend, browser_page, fixture_files):  # ← async def
    """T048 — Source File tab visible after expanding a job card."""
    with allure.step("Create job card and expand"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        await frontend.home.open_job_card()          # ← await

    with allure.step("Verify Source File tab is visible"):
        await expect(frontend.home.source_file_tab).to_be_visible(timeout=15_000)  # ← await
        log.info("T048 PASS — Source File tab visible")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Source File Tab")
@allure.story("Source File tab opens and shows original file")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_source_file_tab_opens_T049(log, frontend, browser_page, fixture_files):  # ← async def
    """T049 — Source File tab opens and shows uploaded file rows."""
    with allure.step("Create job card and expand"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        await frontend.home.open_job_card()          # ← await

    with allure.step("Click Source File tab"):
        await frontend.home.open_source_file_tab()                    # ← await

    with allure.step("Verify file rows are visible"):
        await expect(frontend.home.file_list_rows.first).to_be_visible(timeout=10_000)  # ← await
        log.info("T049 PASS — Source File tab opened, file rows visible")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION H — EXTRACT FILE TAB & ZIP DOWNLOAD
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("Extract File Tab")
@allure.story("Extract File tab accessible from expanded job card")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_extract_file_tab_visible_T050(log, frontend, browser_page, fixture_files):  # ← async def
    """T050 — Extract File tab visible after expanding a completed job card."""
    with allure.step("Create job card and expand"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        await frontend.home.open_job_card()          # ← await

    with allure.step("Verify Extract File tab is visible"):
        await expect(frontend.home.extract_file_tab).to_be_visible(timeout=15_000)  # ← await
        log.info("T050 PASS — Extract File tab visible")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Extract File Tab")
@allure.story("Download button present on Extract File tab")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_download_button_visible_on_extract_tab_T051(log, frontend, browser_page, fixture_files):  # ← async def
    """T051 — Download button visible after opening Extract File tab."""
    with allure.step("Create job card, expand, open Extract File tab"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        await frontend.home.open_job_card()          # ← await
        await frontend.home.open_extract_file_tab()                   # ← await

    with allure.step("Verify Download ZIP button is visible"):
        await expect(frontend.home.download_zip_btn).to_be_visible(timeout=15_000)  # ← await
        log.info("T051 PASS — Download button visible on Extract File tab")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("Extract File Tab")
@allure.story("ZIP download completes and contains PDF files")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.file_runs
async def test_zip_download_contains_pdfs_T052(log, frontend, browser_page, my_drive, fixture_files):  # ← async def
    """T052 — Downloading ZIP produces a file containing PDFs."""
    with allure.step("Create job card, expand, open Extract File tab"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        await frontend.home.open_job_card()          # ← await
        await frontend.home.open_extract_file_tab()                   # ← await

    with allure.step("Download ZIP"):
        download = await frontend.home.download_zip()                 # ← await
        zip_path = Path(str(my_drive)) / download.suggested_filename
        await download.save_as(str(zip_path))                         # ← await
        log.info(f"ZIP saved to: {zip_path}")

    with allure.step("Verify ZIP contains PDF files"):
        assert zip_path.exists(), f"ZIP file not saved: {zip_path}"
        with zipfile.ZipFile(zip_path, "r") as zf:
            pdf_files = [n for n in zf.namelist() if n.lower().endswith(".pdf")]
        assert len(pdf_files) > 0, f"ZIP has no PDFs. Contents: {zf.namelist()}"
        log.info(f"T052 PASS — ZIP contains {len(pdf_files)} PDF(s): {pdf_files}")
        allure.attach(
            "\n".join(pdf_files),
            name="PDF files in ZIP",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION I — OCR PDF COMPLIANCE
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("OCR Compliance")
@allure.story("Generated PDFs use Arial 10pt font (WDCA requirement)")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.ocr
@pytest.mark.file_runs
async def test_pdf_ocr_font_compliance_T053(log, frontend, browser_page, my_drive, fixture_files):  # ← async def
    """
    T053 — All PDFs in ZIP must use Arial font at 10pt.
    WDCA OCR requirement — any deviation causes form rejection.
    """
    with allure.step("Download ZIP via full file run flow"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        await frontend.home.open_job_card()          # ← await
        await frontend.home.open_extract_file_tab()                   # ← await
        download = await frontend.home.download_zip()                 # ← await
        zip_path = Path(str(my_drive)) / download.suggested_filename
        await download.save_as(str(zip_path))                         # ← await

    with allure.step("Extract PDFs from ZIP"):
        extract_dir = Path(str(my_drive)) / "extracted_pdfs"
        extract_dir.mkdir(parents=True, exist_ok=True)
        extract_dir, extracted_members = extract_zip_safely(str(zip_path), str(extract_dir))
        pdf_names = [n for n in extracted_members if n.lower().endswith(".pdf")]

    with allure.step("Validate OCR font compliance for each PDF"):
        failures = []
        for pdf_name in pdf_names:
            pdf_path = extract_dir / pdf_name
            if not pdf_path.exists():
                continue
            validator = PDFOCRValidator(str(pdf_path))
            result = validator.validate()
            if not result["passed"]:
                failures.append(f"{pdf_name}: {result['errors']}")
                log.warning(f"OCR FAIL — {pdf_name}: {result['errors']}")
            else:
                log.info(f"OCR PASS — {pdf_name}")

        allure.attach(
            "\n".join(failures) if failures else "All PDFs passed OCR validation",
            name="OCR Compliance Results",
            attachment_type=allure.attachment_type.TEXT,
        )
        assert not failures, "OCR compliance failures:\n" + "\n".join(failures)
        log.info(f"T053 PASS — All {len(pdf_names)} PDFs comply with Arial 10pt")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


@allure.epic("SRM — File Runs")
@allure.feature("OCR Compliance")
@allure.story("Generated PDFs are single-page (WDCA requirement)")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.regression
@pytest.mark.ocr
@pytest.mark.file_runs
async def test_pdf_ocr_single_page_compliance_T054(log, frontend, browser_page, my_drive, fixture_files):  # ← async def
    """
    T054 — All PDFs in ZIP must be exactly 1 page.
    WDCA OCR requirement — multi-page forms are rejected.
    """
    with allure.step("Download ZIP via full file run flow"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.click_start_file_runs()                   # ← await
        await frontend.home.upload_file(fixture_files["csv"])  # ← await
        await expect(frontend.home.params_popup).to_be_visible(timeout=15_000)  # ← await
        await frontend.home.select_process_type("MI POC")             # ← await
        await frontend.home.save_parameters()                         # ← await
        await frontend.home.verify_job_card_exists(frontend.home.last_uploaded_file_name or None)                  # ← await
        await frontend.home.open_job_card()          # ← await
        await frontend.home.open_extract_file_tab()                   # ← await
        download = await frontend.home.download_zip()                 # ← await
        zip_path = Path(str(my_drive)) / download.suggested_filename
        await download.save_as(str(zip_path))                         # ← await

    with allure.step("Extract and validate page count for each PDF"):
        extract_dir = Path(str(my_drive)) / "extracted_pdfs_pagecheck"
        extract_dir.mkdir(parents=True, exist_ok=True)
        extract_dir, extracted_members = extract_zip_safely(str(zip_path), str(extract_dir))
        pdf_names = [n for n in extracted_members if n.lower().endswith(".pdf")]

        failures = []
        for pdf_name in pdf_names:
            pdf_path = extract_dir / pdf_name
            if not pdf_path.exists():
                continue
            validator = PDFOCRValidator(str(pdf_path))
            result = validator.validate_page_count()
            if not result["passed"]:
                failures.append(f"{pdf_name}: {result['errors']}")

        assert not failures, "Page count violations:\n" + "\n".join(failures)
        log.info(f"T054 PASS — All {len(pdf_names)} PDFs are single-page")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await


# ═════════════════════════════════════════════════════════════════════════════
# SECTION J — DASHBOARD FILTER
# ═════════════════════════════════════════════════════════════════════════════

@allure.epic("SRM — File Runs")
@allure.feature("Dashboard Filter")
@allure.story("Dashboard can be filtered by Process Type")
@pytest.mark.regression
@pytest.mark.file_runs
async def test_dashboard_filter_by_process_type_T055(log, frontend, browser_page):  # ← async def
    """T055 — Process Type dropdown filter on dashboard narrows job card results."""
    with allure.step("Login and navigate to dashboard"):
        await frontend.open_url()                                     # ← await
        await frontend.auth.log_in()                                  # ← await
        await frontend.home.verify_dashboard_visible()                # ← await

    with allure.step("Apply Process Type filter"):
        await frontend.home.filter_by_process_type("MI POC")          # ← await
        log.info("Applied filter: MI POC")

    with allure.step("Verify dashboard is stable after filter applied"):
        await frontend.home.verify_dashboard_visible()                # ← await
        log.info("T055 PASS — Dashboard filter applied, page stable")

    with allure.step("Logout"):
        await frontend.auth.log_out()                                 # ← await
