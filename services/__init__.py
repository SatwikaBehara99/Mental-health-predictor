"""Application services for persistence and data management."""

from .history_store import (
    DEFAULT_HISTORY_PATH,
    append_entry,
    build_history_entry,
    clear_history_file,
    delete_entry,
    filter_history,
    history_to_csv_bytes,
    load_history,
    save_history,
)
from .preferences_store import (
    DEFAULT_THEME,
    THEME_OPTIONS,
    load_theme_preference,
    normalize_theme_mode,
    save_theme_preference,
)

__all__ = [
    "DEFAULT_HISTORY_PATH",
    "DEFAULT_THEME",
    "THEME_OPTIONS",
    "append_entry",
    "build_history_entry",
    "clear_history_file",
    "delete_entry",
    "filter_history",
    "history_to_csv_bytes",
    "load_history",
    "load_theme_preference",
    "normalize_theme_mode",
    "save_history",
    "save_theme_preference",
]

