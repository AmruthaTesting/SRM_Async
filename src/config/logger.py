"""
logger.py
─────────
Custom logger that:
  • Writes to the console (stdout) in real time
  • Captures per-test output into a StringIO buffer (attached to Allure)
  • Provides convenience methods to attach rich content to Allure reports

Log levels
----------
  5   TEST       — fine-grained step tracing
  15  SUBDEBUG   — verbose debug for complex flows
  10  DEBUG      — standard debug
  20  INFO       — normal progress (default console level)
  30  WARNING    — non-fatal issues
  40  ERROR      — fatal test errors
"""

import json
import logging
import os
import sys
from io import StringIO

import allure

# ── Register custom log levels ────────────────────────────────────────────────
logging.addLevelName(level=15, levelName="SUBDEBUG")
logging.addLevelName(level=5, levelName="TEST")

_LOG_FORMAT = logging.Formatter(
    fmt="%(asctime)s [%(threadName)s] [%(levelname)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

_JSON_OPTS = dict(indent=2, ensure_ascii=False, sort_keys=True)


class CustomLogger(logging.Logger):
    """Extended logger with per-test StringIO capture and Allure attach helpers."""

    # Shared in-memory buffer — reset before each test in conftest hooks
    test_log = StringIO()

    # ── Custom levels ─────────────────────────────────────────────────────────
    def subdebug(self, message, *args, **kwargs):
        if self.isEnabledFor(15):
            self._log(level=15, msg=message, args=args, **kwargs)

    def test_step(self, message, *args, **kwargs):
        if self.isEnabledFor(5):
            self._log(level=5, msg=message, args=args, **kwargs)

    # ── Format helper ─────────────────────────────────────────────────────────
    @staticmethod
    def _fmt(message) -> str:
        if isinstance(message, (dict, list, tuple)):
            return json.dumps(message, **_JSON_OPTS)
        return str(message)

    # ── Allure attach helpers ─────────────────────────────────────────────────
    def attach_debug(self, name: str, message):
        if self.isEnabledFor(10):
            allure.attach(self._fmt(message), name, allure.attachment_type.TEXT)

    def attach_subdebug(self, name: str, message):
        if self.isEnabledFor(15):
            allure.attach(self._fmt(message), name, allure.attachment_type.TEXT)

    def attach_info(self, name: str, message):
        if self.isEnabledFor(20):
            allure.attach(self._fmt(message), name, allure.attachment_type.TEXT)

    def attach_error(self, name: str, message):
        allure.attach(self._fmt(message), name, allure.attachment_type.TEXT)

    def attach_screenshot(self, name: str, png_bytes: bytes):
        allure.attach(png_bytes, name, allure.attachment_type.PNG)

    # ── File handler (optional per-test file logging) ─────────────────────────
    def add_file_handler(self, file_name: str, mode: str = "a"):
        fh = logging.FileHandler(filename=file_name, mode=mode, encoding="utf-8")
        fh.setFormatter(_LOG_FORMAT)
        fh.setLevel(os.getenv("LOGGING_LEVEL", "INFO"))
        self.addHandler(fh)


def setup_logging() -> CustomLogger:
    """Build and return the configured CustomLogger singleton."""
    logging.setLoggerClass(CustomLogger)
    log = logging.getLogger("srm")

    if log.handlers:
        return log  # type: ignore[return-value]

    level = os.getenv("LOGGING_LEVEL_TO_CONSOLE", "INFO")

    # Console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(level)
    ch.setFormatter(_LOG_FORMAT)
    log.addHandler(ch)

    # StringIO handler — captured and attached to Allure after each test
    sh = logging.StreamHandler(CustomLogger.test_log)
    sh.setLevel(os.getenv("LOGGING_LEVEL", "INFO"))
    sh.setFormatter(_LOG_FORMAT)
    log.addHandler(sh)

    log.setLevel(5)  # Accept all levels; handlers filter per their config
    return log  # type: ignore[return-value]


# ── Module-level singleton ────────────────────────────────────────────────────
logger: CustomLogger = setup_logging()  # type: ignore[assignment]
