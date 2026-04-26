"""
config_loader.py
Loads country-specific configuration files.
This is how UNMAPPED stays country-agnostic — swap the config, everything adapts.
"""

import json
import os

BASE_DIR = os.path.dirname(__file__)
CONFIGS_DIR = os.path.join(BASE_DIR, "configs")

AVAILABLE_COUNTRIES = {
    "ghana": "ghana.json",
    "bangladesh": "bangladesh.json",
}


def load_country_config(country_key: str) -> dict:
    """
    Load config for a given country key.
    Falls back to Ghana if country not found.
    """
    country_key = country_key.lower().strip()
    filename = AVAILABLE_COUNTRIES.get(country_key, "ghana.json")
    path = os.path.join(CONFIGS_DIR, filename)

    with open(path, "r") as f:
        return json.load(f)


def list_available_countries() -> list:
    return [
        {"key": k, "label": v.replace(".json", "").capitalize()}
        for k, v in AVAILABLE_COUNTRIES.items()
    ]