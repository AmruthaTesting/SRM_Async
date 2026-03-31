"""
test_data.py
────────────
Random / synthetic data generators for SRM tests.

All generators are pure functions — no state, no side effects.
Import and call directly:

    from src.utils import test_data as data
    name = data.random_account_name()
    csv_path = data.create_sample_csv("tests/fixtures")
"""

import csv
import os
import random
import string
import uuid
from datetime import datetime, timedelta
from pathlib import Path


# ── String generators ─────────────────────────────────────────────────────────

def random_string(length: int = 8, prefix: str = "") -> str:
    chars = string.ascii_letters + string.digits
    return prefix + "".join(random.choices(chars, k=length))


def random_account_name() -> str:
    words = ["Acme", "Global", "United", "Premier", "National", "Pacific", "Metro"]
    suffixes = ["Insurance", "Holdings", "Corp", "Group", "Partners", "LLC"]
    return f"{random.choice(words)} {random.choice(suffixes)} {random_string(4)}"


def random_account_code() -> str:
    return "ACC-" + "".join(random.choices(string.digits, k=6))


def random_email() -> str:
    domains = ["testmail.com", "qa-auto.net", "example.org"]
    return f"test.{random_string(6)}@{random.choice(domains)}"


def random_fein() -> str:
    """Generate a fake Federal Employer ID Number (XX-XXXXXXX)."""
    return f"{random.randint(10, 99)}-{random.randint(1000000, 9999999)}"


def random_policy_number() -> str:
    return f"POL-{random_string(8).upper()}"


# ── Date generators ───────────────────────────────────────────────────────────

def today_str(fmt: str = "%Y-%m-%d") -> str:
    return datetime.today().strftime(fmt)


def future_date(days: int = 30, fmt: str = "%Y-%m-%d") -> str:
    return (datetime.today() + timedelta(days=days)).strftime(fmt)


def past_date(days: int = 30, fmt: str = "%Y-%m-%d") -> str:
    return (datetime.today() - timedelta(days=days)).strftime(fmt)


# ── File generators ───────────────────────────────────────────────────────────

def _ensure_dir(path: str) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def create_sample_txt(directory: str = "tests/fixtures", filename: str = "sample.txt") -> str:
    """Create a minimal WCPOLS .txt upload fixture and return its path."""
    _ensure_dir(directory)
    path = os.path.join(directory, filename)
    content = (
        "WCPOLS01\n"
        f"FEIN:{random_fein()}\n"
        f"POLICY:{random_policy_number()}\n"
        f"DATE:{today_str()}\n"
        "CARRIER:TEST INSURANCE CO\n"
        "STATE:MI\n"
        "END\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def create_sample_csv(directory: str = "tests/fixtures", filename: str = "sample.csv") -> str:
    """Create a minimal WCPOLS .csv upload fixture and return its path."""
    _ensure_dir(directory)
    path = os.path.join(directory, filename)
    rows = [
        ["FEIN", "PolicyNumber", "Carrier", "State", "EffectiveDate", "ExpirationDate"],
        [random_fein(), random_policy_number(), "TEST INSURANCE CO", "MI", today_str(), future_date(365)],
        [random_fein(), random_policy_number(), "DEMO CARRIER LLC",  "MI", today_str(), future_date(365)],
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)
    return path


def create_sample_xml(directory: str = "tests/fixtures", filename: str = "sample.xml") -> str:
    """Create a minimal WCPOLS .xml upload fixture and return its path."""
    _ensure_dir(directory)
    path = os.path.join(directory, filename)
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<WCPOLS>\n"
        "  <Policy>\n"
        f"    <FEIN>{random_fein()}</FEIN>\n"
        f"    <PolicyNumber>{random_policy_number()}</PolicyNumber>\n"
        "    <Carrier>TEST INSURANCE CO</Carrier>\n"
        "    <State>MI</State>\n"
        f"    <EffectiveDate>{today_str()}</EffectiveDate>\n"
        f"    <ExpirationDate>{future_date(365)}</ExpirationDate>\n"
        "  </Policy>\n"
        "</WCPOLS>\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def ensure_all_fixtures(directory: str = "tests/fixtures") -> dict:
    """
    Create all three upload fixture files if they don't already exist.
    Returns a dict with keys 'txt', 'csv', 'xml' mapping to their paths.
    Called once from conftest.py session fixture.
    """
    run_id = uuid.uuid4().hex[:8]
    return {
        "txt": create_sample_txt(directory, filename=f"sample_{run_id}.txt"),
        "csv": create_sample_csv(directory, filename=f"sample_{run_id}.csv"),
        "xml": create_sample_xml(directory, filename=f"sample_{run_id}.xml"),
    }
