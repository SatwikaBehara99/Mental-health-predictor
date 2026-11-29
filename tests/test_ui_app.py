"""Streamlit AppTest UI integration tests (requires loopback sockets outside Windows sandbox)."""

from __future__ import annotations

import faulthandler
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "app.py"


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    """Redirect history and preferences persistence to temporary files."""
    test_history = tmp_path / "ui_history.json"
    test_prefs = tmp_path / "ui_prefs.json"
    monkeypatch.setenv("EMOTION_HISTORY_PATH", str(test_history))
    monkeypatch.setenv("EMOTION_PREFS_PATH", str(test_prefs))
    yield test_history, test_prefs


def test_full_streamlit_user_flows_and_theme_persistence():
    """Verify pages, ML prediction, history, and Light/Dark/System theme persistence."""
    faulthandler.dump_traceback_later(35, exit=True)
    try:
        at = AppTest.from_file(APP_PATH, default_timeout=15)
        at.run()
        assert not at.exception

        # Theme defaults to System Default with prefers-color-scheme media query
        assert at.sidebar.radio[1].value == "System Default"
        assert "@media (prefers-color-scheme: dark)" in at.markdown[0].value

        # Switch to Dark Mode and verify dark tokens + persistence across fresh AppTest session
        at.sidebar.radio[1].set_value("Dark Mode").run()
        assert not at.exception
        assert "#0B1120" in at.markdown[0].value

        # Simulate brand-new browser session (rerunning app from scratch)
        at_reloaded = AppTest.from_file(APP_PATH, default_timeout=15)
        at_reloaded.run()
        assert not at_reloaded.exception
        assert at_reloaded.sidebar.radio[1].value == "Dark Mode"
        assert "#0B1120" in at_reloaded.markdown[0].value

        # Switch to Light Mode and verify light tokens
        at_reloaded.sidebar.radio[1].set_value("Light Mode").run()
        assert not at_reloaded.exception
        assert "#F8FAFC" in at_reloaded.markdown[0].value
        assert "@media (prefers-color-scheme: dark)" not in at_reloaded.markdown[0].value

        # 1. Home page CTA navigates to Emotion Analyzer
        cta = [b for b in at_reloaded.button if "Start Analyzing Text" in b.label][0]
        cta.click().run()
        assert not at_reloaded.exception
        assert at_reloaded.sidebar.radio[0].value == "Emotion Analyzer"

        # 2. Empty input validation warning
        analyze_btn = [b for b in at_reloaded.button if "Analyze Emotion" in b.label][0]
        analyze_btn.click().run()
        assert not at_reloaded.exception
        assert len(at_reloaded.warning) >= 1

        # 3. Sample prompt + real prediction
        anxious_sample = [b for b in at_reloaded.button if "Anxious" in b.label][0]
        anxious_sample.click().run()
        assert not at_reloaded.exception
        assert "overthinking" in at_reloaded.text_area[0].value.lower()

        analyze_btn = [b for b in at_reloaded.button if "Analyze Emotion" in b.label][0]
        analyze_btn.click().run()
        assert not at_reloaded.exception
        rendered_html = "\n".join(m.value for m in at_reloaded.markdown)
        assert "Anxious" in rendered_html

        # 4. Clear Text clears input without erasing history
        clear_btn = [b for b in at_reloaded.button if "Clear Text" in b.label][0]
        clear_btn.click().run()
        assert not at_reloaded.exception
        assert at_reloaded.text_area[0].value == ""

        # 5. History & Insights renders KPI metrics, Altair chart, and Clear History
        at_reloaded.sidebar.radio[0].set_value("History & Insights").run()
        assert not at_reloaded.exception
        assert any(m.label == "Total Analyses" and m.value == "1" for m in at_reloaded.metric)

        clear_hist_btn = [b for b in at_reloaded.button if "Clear History" in b.label][0]
        clear_hist_btn.click().run()
        confirm_btn = [b for b in at_reloaded.button if b.label == "Confirm"][0]
        confirm_btn.click().run()
        assert not at_reloaded.exception
        empty_html = "\n".join(m.value for m in at_reloaded.markdown)
        assert "No Emotion Analyses Recorded Yet" in empty_html

        # 6. About & Ethics renders metrics table and disclaimer
        at_reloaded.sidebar.radio[0].set_value("About & Ethics").run()
        assert not at_reloaded.exception
        about_html = "\n".join(m.value for m in at_reloaded.markdown)
        assert "Not Medical Advice" in about_html
        assert "metrics-table" in about_html and "F1 Score" in about_html
    finally:
        faulthandler.cancel_dump_traceback_later()
