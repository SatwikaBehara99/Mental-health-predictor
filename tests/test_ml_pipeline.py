"""Unit and integration tests for preprocessing, training, and prediction."""

from __future__ import annotations

import pytest

from ml.predictor import EmotionPredictor, load_model_metrics, validate_input
from ml.preprocess import preprocess_text
from services.history_store import (
    append_entry,
    build_history_entry,
    clear_history_file,
    delete_entry,
    filter_history,
    history_to_csv_bytes,
    load_history,
)


@pytest.fixture(scope="module")
def predictor() -> EmotionPredictor:
    return EmotionPredictor()


def test_input_validation_rejects_empty_and_non_lexical():
    ok, msg = validate_input("")
    assert not ok and msg
    ok, msg = validate_input("   \n\t ")
    assert not ok and msg
    ok, msg = validate_input("123456 !!!")
    assert not ok and msg
    ok, msg = validate_input("a" * 2501)
    assert not ok and msg
    ok, _ = validate_input("I feel calm today.")
    assert ok


def test_preprocessing_handles_contractions_typos_and_negation():
    prep = preprocess_text("I'm so anxius and can't stop worying")
    assert ("anxius", "anxious") in prep.corrections
    assert ("worying", "worrying") in prep.corrections
    assert prep.negation_detected

    neg_prep = preprocess_text("I am not happy today")
    assert "not_happy" in neg_prep.model_text


def test_predictions_on_clear_emotions(predictor: EmotionPredictor):
    cases = [
        ("I feel so happy and excited today!", "happy"),
        ("I can't stop crying and everything feels so heavy.", "sad"),
        ("I am furious and losing my temper easily.", "angry"),
        ("I keep overthinking everything and my heart is racing.", "anxious"),
        ("I feel emotionally numb and have no energy for anything.", "depressed"),
        ("My heart is full of love and I cherish you deeply.", "love"),
        ("Today was fine, just a plain and ordinary day.", "neutral"),
    ]
    for text, expected in cases:
        res = predictor.predict(text)
        assert res.emotion == expected, f"Expected {expected} for '{text}', got {res.emotion} ({res.probabilities})"
        assert not res.is_low_signal
        assert 0.0 < res.confidence <= 1.0
        assert pytest.approx(sum(res.probabilities.values()), abs=1e-3) == 1.0


def test_negation_does_not_predict_happy(predictor: EmotionPredictor):
    res = predictor.predict("I am not happy at all.")
    assert res.emotion != "happy"
    assert res.negation_detected


def test_spelling_mistakes_still_predict_accurately(predictor: EmotionPredictor):
    res = predictor.predict("I am feelng anxius and cant stop worying about tomorrow.")
    assert res.emotion == "anxious"
    assert len(res.corrections) >= 1


def test_oov_gibberish_triggers_insufficient_signal(predictor: EmotionPredictor):
    res = predictor.predict("qwertyuiop zxcvbnm blargle")
    assert res.is_low_signal
    assert res.reliability == "Insufficient Signal"
    assert res.emotion == "neutral"


def test_history_store_crud_and_filtering(tmp_path, predictor: EmotionPredictor):
    history_path = tmp_path / "history.json"
    res1 = predictor.predict("I feel happy and energized today!")
    res2 = predictor.predict("I am scared about tomorrow.")
    e1 = build_history_entry(res1)
    e2 = build_history_entry(res2)

    entries = append_entry([], e1, history_path=history_path)
    entries = append_entry(entries, e2, history_path=history_path)
    assert len(entries) == 2

    loaded = load_history(history_path=history_path)
    assert len(loaded) == 2

    filtered = filter_history(loaded, query="energized")
    assert len(filtered) == 1 and filtered[0]["emotion"] == "happy"

    filtered_emo = filter_history(loaded, emotions=["anxious"])
    assert len(filtered_emo) == 1 and filtered_emo[0]["id"] == e2["id"]

    csv_bytes = history_to_csv_bytes(loaded)
    assert b"Emotion" in csv_bytes and b"Confidence" in csv_bytes

    after_del = delete_entry(loaded, e1["id"], history_path=history_path)
    assert len(after_del) == 1
    cleared = clear_history_file(history_path=history_path)
    assert cleared == []



def test_model_metrics_and_explainability(predictor: EmotionPredictor):
    metrics = load_model_metrics()
    assert metrics is not None
    assert metrics["dataset_samples"] >= 400
    assert metrics["cv_accuracy"] > 0.75

    res = predictor.predict("I am furious and losing my temper easily.")
    assert res.emotion == "angry"
    assert len(res.top_signals) >= 1


def test_theme_preferences_persistence_and_css(tmp_path):
    from services.preferences_store import (
        DEFAULT_THEME,
        load_theme_preference,
        normalize_theme_mode,
        save_theme_preference,
    )
    from ui.styles import build_theme_css

    prefs_path = tmp_path / "preferences.json"
    assert load_theme_preference(prefs_path) == DEFAULT_THEME
    assert normalize_theme_mode("dark") == "Dark Mode"
    assert normalize_theme_mode("light") == "Light Mode"
    assert normalize_theme_mode("unknown") == DEFAULT_THEME

    assert save_theme_preference("Dark Mode", prefs_path)
    assert load_theme_preference(prefs_path) == "Dark Mode"

    light_css = build_theme_css("Light Mode")
    dark_css = build_theme_css("Dark Mode")
    sys_css = build_theme_css("System Default")
    assert "#F8FAFC" in light_css and "#0F172A" in light_css
    assert "#0B1120" in dark_css and "#F8FAFC" in dark_css
    assert "@media (prefers-color-scheme: dark)" in sys_css
    for css in (light_css, dark_css, sys_css):
        assert "stToolbarActionButtonIcon" in css
        assert "stMainMenuButton" in css
        assert "--toolbar-icon-filter" in css
