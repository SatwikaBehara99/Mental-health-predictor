"""Safe local JSON persistence and filtering for emotion analysis history."""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from ml.predictor import PredictionResult

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_HISTORY_PATH = BASE_DIR / "data" / "history.json"


def resolve_history_path(history_path: Path | None = None) -> Path:
    """Return explicit path, EMOTION_HISTORY_PATH override, or default storage path."""
    if history_path is not None:
        return history_path
    env_override = os.environ.get("EMOTION_HISTORY_PATH")
    return Path(env_override) if env_override else DEFAULT_HISTORY_PATH


def build_history_entry(result: PredictionResult) -> dict:
    """Convert a PredictionResult into a serializable history record."""
    now_local = datetime.now()
    return {
        "id": uuid.uuid4().hex[:8],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "display_time": now_local.strftime("%b %d, %Y · %I:%M %p"),
        "text": result.original_text.strip(),
        "emotion": result.emotion,
        "confidence": round(result.confidence * 100, 1),
        "reliability": result.reliability,
        "is_low_signal": result.is_low_signal,
        "is_ambiguous": result.is_ambiguous,
        "secondary_emotion": result.secondary_emotion,
        "probabilities": {k: round(v * 100, 1) for k, v in result.probabilities.items()},
        "explanation": result.explanation,
    }


def load_history(history_path: Path | None = None) -> list[dict]:
    """Load persisted history entries from disk, returning [] on missing or corrupt files."""
    target = resolve_history_path(history_path)
    if not target.exists():
        return []
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
        return raw if isinstance(raw, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def save_history(entries: list[dict], history_path: Path | None = None) -> bool:
    """Persist history entries to disk safely; returns False if storage is read-only."""
    target = resolve_history_path(history_path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
        return True
    except OSError:
        return False


def append_entry(
    entries: list[dict],
    entry: dict,
    history_path: Path | None = None,
    max_entries: int = 200,
) -> list[dict]:
    """Prepend a new history entry, cap total length, and persist."""
    updated = [entry, *entries][:max_entries]
    save_history(updated, history_path)
    return updated


def delete_entry(
    entries: list[dict],
    entry_id: str,
    history_path: Path | None = None,
) -> list[dict]:
    """Remove a single entry by id and persist."""
    updated = [item for item in entries if item.get("id") != entry_id]
    save_history(updated, history_path)
    return updated


def clear_history_file(history_path: Path | None = None) -> list[dict]:
    """Clear all persisted entries."""
    save_history([], history_path)
    return []


def filter_history(
    entries: list[dict],
    query: str = "",
    emotions: list[str] | None = None,
) -> list[dict]:
    """Filter history entries by keyword search and optional emotion whitelist."""
    q = query.strip().lower()
    allowed = {e.lower() for e in emotions} if emotions else None

    filtered: list[dict] = []
    for item in entries:
        emotion = str(item.get("emotion", "")).lower()
        if allowed is not None and emotion not in allowed:
            continue
        if q:
            haystack = f"{item.get('text', '')} {emotion} {item.get('explanation', '')}".lower()
            if q not in haystack:
                continue
        filtered.append(item)
    return filtered


def history_to_csv_bytes(entries: list[dict]) -> bytes:
    """Export history entries as UTF-8 CSV bytes for download."""
    if not entries:
        return b""
    rows = [
        {
            "Timestamp": item.get("display_time", item.get("timestamp", "")),
            "Emotion": str(item.get("emotion", "")).title(),
            "Confidence (%)": item.get("confidence", 0.0),
            "Reliability": item.get("reliability", ""),
            "Text": item.get("text", ""),
            "Explanation": item.get("explanation", ""),
        }
        for item in entries
    ]
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")

