"""
config_reader.py
────────────────
Loads the YAML configuration file for the active environment.

Usage
-----
    from src.config.config_reader import CONFIG
    url = CONFIG["url"]

Environment selection
---------------------
    Set the ENV environment variable before running:
        Windows : set ENV=qa
        Linux   : export ENV=qa
    Defaults to "qa" if ENV is not set.
"""

import os
from pathlib import Path

import yaml


def load_config(env: str = None) -> dict:
    """Load and return the YAML config for the given environment name."""
    env = env or os.getenv("ENV", "qa")
    config_path = Path(__file__).resolve().parents[2] / "config" / f"{env}.yml"

    if not config_path.exists():
        raise FileNotFoundError(
            f"Config file not found: {config_path}\n"
            f"Available environments: dev, qa, prod"
        )

    with open(config_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict):
        raise ValueError(f"Config file is not a valid YAML mapping: {config_path}")

    return data


# ── Module-level singleton — loaded once at import time ───────────────────────
CONFIG: dict = load_config()
