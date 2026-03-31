# SRM — Async Playwright Automation Framework

**PK1Cloud Reporting | Statistical Report Manager**
**Playwright (async_api) + Python 3.11 + Pytest + pytest-asyncio + Allure**

---

## ⚡ Critical: Async Requirements

| Requirement | Detail |
|---|---|
| `asyncio_mode = auto` | **Must** be in `pytest.ini` — without this all async tests silently fail |
| `pytest-asyncio` | **Must** be in `requirements.txt` |
| `async def test_*` | All test functions must be `async def` |
| `await` on every Playwright call | Missing `await` = coroutine never executes |

---

## Quick Start

```bash
# 1. Clone
git clone https://bitbucket.org/perrknight/statreporterautomation.git
cd statreporterautomation

# 2. Install
pip install pipenv
pipenv install

# 3. Install browsers
pipenv run playwright install chromium

# 4. Set credentials
export SRM_USER=your_email@example.com
export SRM_PASSWORD=your_password
export ENV=qa

# 5. Run smoke tests
pipenv run pytest tests/ -m smoke -v -s --brows chrome --headless

# 6. Run full regression
pipenv run pytest tests/ -v -s --brows chrome --headless

# 7. View Allure report
allure serve reports/allure-results
```

---

## Sync → Async: What Changed

```python
# BEFORE (sync)                        # AFTER (async)
from playwright.sync_api import ...    from playwright.async_api import ...
with sync_playwright() as p:           async with async_playwright() as p:
browser = p.chromium.launch()          browser = await p.chromium.launch()
context = browser.new_context()        context = await browser.new_context()
page = context.new_page()              page = await context.new_page()
page.goto(url)                         await page.goto(url)
locator.click()                        await locator.click()
locator.fill(value)                    await locator.fill(value)
expect(loc).to_be_visible()            await expect(loc).to_be_visible()
page.screenshot(path=p)                await page.screenshot(path=p)
context.close()                        await context.close()
browser.close()                        await browser.close()
def test_something():                  async def test_something():
def fixture():                         async def fixture():
```

---

## Test Coverage

| Suite | Tests | Marker |
|---|---|---|
| Account (T001–T009) | 9 | `account`, `smoke` |
| Account Management (T010–T029) | 20 | `account`, `regression` |
| File Runs (T030–T055) | 26 | `file_runs`, `smoke`, `ocr` |
| **Total** | **55** | |

---

## CLI Reference

```bash
# Run by marker
pytest tests/ -m smoke                    # PR gate (~5 min)
pytest tests/ -m regression               # Full suite (~30 min)
pytest tests/ -m file_runs                # File Runs only
pytest tests/ -m ocr                      # PDF OCR only

# Browser options
pytest tests/ --brows chrome
pytest tests/ --brows firefox
pytest tests/ --brows webkit
pytest tests/ --brows-matrix chrome,firefox -n 2   # Cross-browser parallel

# Debug
PWDEBUG=1 pytest tests/test_file_runs.py::test_T030 -v -s
playwright codegen https://qa-reporting.pk1cloud.com/
```

---

## Architecture

```
conftest.py (async fixtures: browser_page, frontend)
    │
    ├── src/pages/base_page.py    (AsyncBasePage — all async methods)
    ├── src/pages/login.py        (LoginPage    — async def log_in())
    ├── src/pages/home.py         (HomeElementsPage — async)
    ├── src/pages/account.py      (AccountElementsPage — async)
    ├── src/pages/common.py       (CommonElementsPage — async)
    │
    ├── src/config/application.py (Frontend facade — async open_url/reload)
    ├── src/config/env.py         (Environment variables)
    ├── src/config/config_reader.py (YAML config loader)
    ├── src/config/logger.py      (CustomLogger + Allure attach)
    │
    ├── src/utils/helper.py       (UIHelper — all async)
    ├── src/utils/test_data.py    (Data generators — sync, no change)
    └── src/utils/pdf_ocr.py      (PDFOCRValidator — sync, no change)
```

*Prepared by Senior QA Architect | SRM Automation Framework | Async Playwright + Python + pytest-asyncio + Allure*
