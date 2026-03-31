"""
conftest.py  (root)
────────────────────────────────────────────────────────────────────────────────
Global pytest fixtures and hooks — ASYNC PLAYWRIGHT edition.

Key differences from sync version
───────────────────────────────────
  • sync_playwright()  →  async_playwright()
  • with ...           →  async with ...
  • browser/context/page operations → await
  • fixture functions  →  async def   (asyncio_mode = auto in pytest.ini)
  • Screenshot hook    →  asyncio.get_event_loop().run_until_complete(...)

Fixtures
─────────
  browser_page  — async: launches browser, zoom, yields Page
  frontend      — async: creates Frontend facade (all page objects)
  log           — session: shared CustomLogger
  my_drive      — session: downloads directory path
  fixture_files — session: ensures upload test fixtures exist

Hooks
──────
  pytest_configure        — clean allure-results before run
  pytest_unconfigure      — generate allure HTML report after run
  pytest_addoption        — CLI flags (--brows, --headless, --url, ...)
  pytest_generate_tests   — cross-browser matrix parametrize
  pytest_runtest_setup    — reset per-test log buffer
  pytest_runtest_makereport — screenshot + log on failure (via event loop)
"""

import os
import shutil
import subprocess
import threading

import allure
import pytest
from playwright.async_api import async_playwright          # ← async_api

from src.config.application import Frontend
from src.config import env
from src.config.logger import logger, CustomLogger
from src.utils.test_data import ensure_all_fixtures


# ═════════════════════════════════════════════════════════════════════════════
# BROWSER CONSTANTS
# ═════════════════════════════════════════════════════════════════════════════

_CHANNELS = {
    "chrome", "chrome-beta", "chrome-dev", "chrome-canary",
    "msedge", "msedge-beta", "msedge-dev", "msedge-canary",
}
_ENGINES = {"chromium", "firefox", "webkit"}


# ═════════════════════════════════════════════════════════════════════════════
# PYTEST CONFIG HOOKS
# ═════════════════════════════════════════════════════════════════════════════

def pytest_configure(config):
    # Use ASCII-only separators to avoid Windows console UnicodeEncodeError.
    logger.info("-" * 60)
    logger.info("SRM Automation Framework - Async Playwright - pytest configuring")
    logger.info(f"ENV: {os.getenv('ENV', 'qa')}  |  URL: {env.URL}")
    logger.info("-" * 60)

    if env.GENERATE_REPORT:
        reports_dir = "reports/allure-results"
        try:
            shutil.rmtree(reports_dir)
        except FileNotFoundError:
            pass
        os.makedirs(reports_dir, exist_ok=True)
        logger.info("Fresh allure-results dir created")


def pytest_unconfigure(config):
    if env.GENERATE_REPORT:
        logger.info("Generating Allure HTML report …")
        try:
            subprocess.check_call([
                "allure",
                "generate",
                "-c",
                "reports/allure-results",
                "-o",
                "reports/allure-report",
            ])
            logger.info("Allure report → reports/allure-report/index.html")
        except subprocess.CalledProcessError:
            logger.warning("Allure report generation skipped (allure CLI not installed or empty results)")
        except FileNotFoundError:
            logger.warning("Allure report generation skipped (allure CLI not installed)")


# ═════════════════════════════════════════════════════════════════════════════
# CLI OPTIONS
# ═════════════════════════════════════════════════════════════════════════════

def pytest_addoption(parser):
    parser.addoption("--brows",        default="chrome",
                     help="Browser: chrome | msedge | firefox | chromium | webkit")
    parser.addoption("--brows-matrix", default=None,
                     help="CSV list for cross-browser: 'chrome,firefox,webkit'")
    parser.addoption("--headless",     action="store_true",
                     help="Run headless (default: headed)")
    parser.addoption("--url",          default=None,
                     help="Override application URL")
    parser.addoption("--channel",      default=None,
                     help="Force Chromium channel (e.g. chrome-beta)")
    parser.addoption("--slow-mo",      default=None, type=int,
                     help="Milliseconds between Playwright actions")
    parser.addoption("--cdp",          default=None,
                     help="CDP endpoint e.g. http://localhost:9222")


def pytest_generate_tests(metafunc):
    """Parametrize `brows` fixture when --brows-matrix is supplied."""
    if "brows" in metafunc.fixturenames:
        matrix = metafunc.config.getoption("--brows-matrix")
        if matrix:
            items = [b.strip() for b in matrix.split(",") if b.strip()]
            assert items, "Empty --brows-matrix value"
            metafunc.parametrize("brows", items, indirect=True)


# ═════════════════════════════════════════════════════════════════════════════
# PRIMITIVE FIXTURES (sync — no browser I/O needed)
# ═════════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="function")
def brows(request):
    return getattr(request, "param", None) or request.config.getoption("--brows")


@pytest.fixture(scope="function")
def headless(request):
    return bool(request.config.getoption("--headless")) or env.HEADLESS


@pytest.fixture(scope="function")
def url(request):
    return request.config.getoption("--url") or env.URL


@pytest.fixture(scope="session")
def log():
    return logger


@pytest.fixture(scope="session")
def my_drive():
    return str(env.DOWNLOADS_DIR)


@pytest.fixture(scope="session", autouse=True)
def fixture_files():
    """Create upload test fixtures once per session."""
    files = ensure_all_fixtures("tests/fixtures")
    logger.info(f"Fixture files ready: {list(files.values())}")
    return files


# ═════════════════════════════════════════════════════════════════════════════
# ZOOM HELPERS
# ═════════════════════════════════════════════════════════════════════════════

async def _install_zoom_script(context, browser_id: str, scale: float = 0.5):
    """Install 0.5× zoom init-script that persists across navigations."""
    b = (browser_id or "").lower()
    if b in _CHANNELS | {"chromium", "chrome", "msedge"}:
        await context.add_init_script(f"""              # ← await
            (() => {{
                const apply = () => {{
                    try {{ document.documentElement.style.zoom = "{scale}"; }} catch(e) {{}}
                }};
                apply();
                document.addEventListener("DOMContentLoaded", apply);
            }})();
        """)
    elif b == "firefox":
        await context.add_init_script(f"""             # ← await
            (() => {{
                const ID = "__srm_zoom__";
                const apply = () => {{
                    try {{
                        if (document.getElementById(ID)) return;
                        const s = document.createElement("style");
                        s.id = ID;
                        s.textContent = `html {{ transform: scale({scale}); transform-origin: 0 0; }}`;
                        (document.head || document.documentElement).appendChild(s);
                    }} catch(e) {{}}
                }};
                apply();
                document.addEventListener("DOMContentLoaded", apply);
            }})();
        """)
    else:
        await context.add_init_script(f"""             # ← await
            (() => {{
                const apply = () => {{
                    try {{ document.documentElement.style.zoom = "{scale}"; }} catch(e) {{}}
                }};
                apply();
                document.addEventListener("DOMContentLoaded", apply);
            }})();
        """)


# ═════════════════════════════════════════════════════════════════════════════
# ASYNC BROWSER FIXTURE — core change from sync version
# ═════════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="function")
async def browser_page(brows, headless, url, request):     # ← async def
    """
    Launch an async Playwright browser, install zoom, navigate to app URL.

    ASYNC CHANGES vs sync version:
      sync_playwright()    →  async_playwright()
      with p:              →  async with p:
      browser.launch()     →  await p.*.launch()
      browser.new_context()→  await browser.new_context()
      context.new_page()   →  await context.new_page()
      page.goto()          →  await page.goto()
      page.screenshot()    →  await page.screenshot()
      context.close()      →  await context.close()
      browser.close()      →  await browser.close()
    """
    slow_mo_cli = request.config.getoption("--slow-mo")
    slow_mo     = int(slow_mo_cli) if slow_mo_cli is not None else env.SLOW_MO
    cdp_url     = request.config.getoption("--cdp") or None
    channel_opt = request.config.getoption("--channel") or None

    launch_args       = ["--start-maximized"] if not headless else []
    headless_viewport = {"width": 1920, "height": 1080}

    b = (brows or "chrome").strip().lower()

    async with async_playwright() as p:                    # ← async with
        browser = None
        context = None
        page    = None

        try:
            # ── CDP attach ─────────────────────────────────────────────────────
            if cdp_url:
                browser = await p.chromium.connect_over_cdp(cdp_url)  # ← await
                context = browser.contexts[0]

            # ── Chrome / Edge channel ──────────────────────────────────────────
            elif b in _CHANNELS or b in {"chrome", "msedge"}:
                browser = await p.chromium.launch(                      # ← await
                    channel  = "msedge" if b in {"msedge", "edge"} else b,
                    headless = headless,
                    args     = launch_args,
                    slow_mo  = slow_mo,
                )
                context = await browser.new_context(                    # ← await
                    accept_downloads = True,
                    viewport = headless_viewport if headless else None,
                )

            # ── Chromium engine ────────────────────────────────────────────────
            elif b == "chromium":
                browser = await p.chromium.launch(                      # ← await
                    headless = headless,
                    args     = launch_args,
                    slow_mo  = slow_mo,
                    channel  = channel_opt,
                )
                context = await browser.new_context(                    # ← await
                    accept_downloads = True,
                    viewport = headless_viewport if headless else None,
                )

            # ── Firefox ────────────────────────────────────────────────────────
            elif b == "firefox":
                browser = await p.firefox.launch(headless=headless, slow_mo=slow_mo)  # ← await
                context = await browser.new_context(                    # ← await
                    accept_downloads = True,
                    viewport = {"width": 1920, "height": 1080},
                )

            # ── WebKit ─────────────────────────────────────────────────────────
            elif b == "webkit":
                browser = await p.webkit.launch(headless=headless, slow_mo=slow_mo)   # ← await
                context = await browser.new_context(                    # ← await
                    accept_downloads = True,
                    viewport = {"width": 1920, "height": 1080},
                )

            else:
                raise ValueError(
                    f"Unsupported --brows value: '{brows}'. "
                    "Use: chrome | msedge | chromium | firefox | webkit"
                )

            # ── Install zoom init-script (persists across navigations) ─────────
            try:
                await _install_zoom_script(context, b, scale=0.5)      # ← await
            except Exception:
                pass

            page = await context.new_page()                             # ← await
            page.set_default_timeout(env.TIMEOUT)

            # ── Navigate to application ────────────────────────────────────────
            await page.goto(url or env.URL)                             # ← await
            # 'body' may be present but temporarily hidden behind loaders; 'attached'
            # avoids flaky timeouts during initial navigation.
            await page.wait_for_selector("body", state="attached")    # ← await

            logger.info(
                f"Async browser ready: [{b}] "
                f"{'headless' if headless else 'headed'} → {url or env.URL}"
            )

            yield page

        finally:
            # ── Teardown: save final screenshot ───────────────────────────────
            if page:
                try:
                    os.makedirs("reports/screenshots", exist_ok=True)
                    await page.screenshot(                               # ← await
                        path="reports/screenshots/last_screenshot.png"
                    )
                except Exception:
                    pass

            rep_call = getattr(request.node, "rep_call", None)
            if page and rep_call and rep_call.failed:
                try:
                    png = await page.screenshot(full_page=True)
                    allure.attach(
                        png,
                        name="Failure Screenshot",
                        attachment_type=allure.attachment_type.PNG,
                    )
                    logger.warning(f"Test FAILED — screenshot captured: {request.node.name}")
                except Exception as e:
                    logger.warning(f"Could not capture failure screenshot: {e}")

            if context:
                try:
                    await context.close()                               # ← await
                except Exception:
                    pass

            if browser:
                try:
                    await browser.close()                               # ← await
                except Exception:
                    pass


# ═════════════════════════════════════════════════════════════════════════════
# ASYNC APPLICATION FIXTURES
# ═════════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="function")
async def frontend(browser_page):                          # ← async def
    """
    Returns the async Frontend facade — single access point to all page objects.

    Usage in tests (all calls must be awaited):
        await frontend.auth.log_in()
        await frontend.home.click_start_file_runs()
        await frontend.account.select_first_account()
        await frontend.helper.assert_cell_value_by_column_name("Status", "Active")
    """
    return Frontend(browser_page)


# ═════════════════════════════════════════════════════════════════════════════
# SESSION-SCOPED ASYNC LOGIN FIXTURE (optional — saves ~10s per test)
# ═════════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="session")
async def logged_in_page():                                # ← async def + session scope
    """
    Single browser session shared across all tests.
    Use only when tests don't mutate shared state.

    Usage:
        async def test_something(logged_in_page):
            page = logged_in_page
            await page.goto(env.URL)
            ...
    """
    from src.pages.login import LoginPage
    async with async_playwright() as p:                    # ← async with
        browser = await p.chromium.launch(headless=True)   # ← await
        context = await browser.new_context(accept_downloads=True)  # ← await
        page    = await context.new_page()                 # ← await
        await page.goto(env.URL)                           # ← await
        login_page = LoginPage(page)
        await login_page.log_in()                          # ← await
        yield page
        await context.close()                              # ← await
        await browser.close()                              # ← await


# ═════════════════════════════════════════════════════════════════════════════
# HOOKS — LOGGING, SCREENSHOT ON FAILURE
# ═════════════════════════════════════════════════════════════════════════════

def pytest_runtest_setup(item):
    """Reset per-test log buffer and label the thread."""
    threading.current_thread().__name__ = item.name
    CustomLogger.test_log.truncate(0)
    CustomLogger.test_log.seek(0)
    logger.info(f"> START: {item.name}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach per-test logs and persist reports for async fixtures to inspect."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)

    if report.when == "call":
        log_content = CustomLogger.test_log.getvalue()
        if log_content:
            logger.attach_debug("test_log", log_content)
