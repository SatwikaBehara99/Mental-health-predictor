"""Persistent user preferences (such as Light/Dark/System theme mode)."""

from __future__ import annotations

import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_PREFS_PATH = BASE_DIR / "data" / "preferences.json"

THEME_OPTIONS = ("System Default", "Light Mode", "Dark Mode")
DEFAULT_THEME = "System Default"


def resolve_prefs_path(prefs_path: Path | None = None) -> Path:
    """Resolve explicit path, EMOTION_PREFS_PATH env override, or default path."""
    if prefs_path is not None:
        return prefs_path
    env_override = os.environ.get("EMOTION_PREFS_PATH")
    return Path(env_override) if env_override else DEFAULT_PREFS_PATH


def normalize_theme_mode(value: str | None) -> str:
    """Return a valid theme mode string or DEFAULT_THEME."""
    if not value:
        return DEFAULT_THEME
    cleaned = value.strip()
    if cleaned in THEME_OPTIONS:
        return cleaned
    lower = cleaned.lower()
    if lower in {"light", "light mode"}:
        return "Light Mode"
    if lower in {"dark", "dark mode"}:
        return "Dark Mode"
    if lower in {"system", "system default"}:
        return "System Default"
    return DEFAULT_THEME


def load_theme_preference(prefs_path: Path | None = None) -> str:
    """Load persisted theme mode from local JSON; defaults to System Default."""
    target = resolve_prefs_path(prefs_path)
    if not target.exists():
        return DEFAULT_THEME
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return normalize_theme_mode(data.get("theme"))
    except (OSError, json.JSONDecodeError):
        pass
    return DEFAULT_THEME


def save_theme_preference(theme_mode: str, prefs_path: Path | None = None) -> bool:
    """Persist selected theme mode safely to local JSON."""
    normalized = normalize_theme_mode(theme_mode)
    target = resolve_prefs_path(prefs_path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        existing: dict = {}
        if target.exists():
            try:
                loaded = json.loads(target.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    existing = loaded
            except (OSError, json.JSONDecodeError):
                existing = {}
        existing["theme"] = normalized
        target.write_text(json.dumps(existing, indent=2), encoding="utf-8")
        return True
    except OSError:
        return False

