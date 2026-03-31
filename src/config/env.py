"""
env.py
──────
Centralises all runtime-configuration values consumed by the framework.

Priority order for URL / credentials
-------------------------------------
1. CLI option (--url passed to pytest)          → highest priority
2. Environment variable (SRM_USER, SRM_PASSWORD, URL)
3. YAML config file (config/qa.yml etc.)        → lowest priority

Setting credentials locally
----------------------------
Windows (Command Prompt):
    set SRM_USER=your_email@example.com
    set SRM_PASSWORD=your_password

Linux / macOS:
    export SRM_USER=your_email@example.com
    export SRM_PASSWORD=your_password

PyCharm:
    Run → Edit Configurations → Environment Variables → add both
"""

import os
import sys
from pathlib import Path

from src.config.config_reader import CONFIG

# ── Credentials ───────────────────────────────────────────────────────────────
# Try AWS Secrets Manager first (CI), fall back to env vars (local)
try:
    from src.config.credentials import USER, PASSWORD  # type: ignore
except Exception:
    USER = os.getenv("SRM_USER", "")
    PASSWORD = os.getenv("SRM_PASSWORD", "")

# ── Application URL ───────────────────────────────────────────────────────────
# env var overrides YAML; CLI --url overrides both (handled in conftest.py)
URL: str = os.getenv("URL", CONFIG.get("url", "https://qa-reporting.pk1cloud.com/"))

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT: Path = Path(__file__).resolve().parents[2]
DOWNLOADS_DIR: Path = ROOT / CONFIG.get("downloads_dir", "downloads-folder")
CACHE_FOLDER: Path = ROOT / ".pytest_cache"

# ── Browser / display settings ────────────────────────────────────────────────
RESOLUTION: str = os.getenv("RESOLUTION", CONFIG.get("resolution", "1460"))
TIMEOUT: int = int(CONFIG.get("timeout", 15_000))
SLOW_MO: int = int(CONFIG.get("slow_mo", 0))
HEADLESS: bool = CONFIG.get("headless", False)

# ── Reporting ─────────────────────────────────────────────────────────────────
GENERATE_REPORT: bool = os.getenv("GENERATE_REPORT", str(CONFIG.get("generate_report", True))).lower() in (
    "true", "1", "yes"
)

# ── Parallel detection ────────────────────────────────────────────────────────
IS_PARALLEL: bool = "-n" in " ".join(sys.argv)
