"""Shared repository paths for builds and tests."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRANSLATIONS = ROOT / "translations"
CONFIG = ROOT / "config"
