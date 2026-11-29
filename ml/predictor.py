"""Emotion prediction, confidence calibration, OOV guardrails, and explainability."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import numpy as np

from .preprocess import FILLER_WORDS, PreprocessingResult, preprocess_text

BASE_DIR = Path(__file__).resolve().parent.parent

EMOTION_METADATA: dict[str, dict[str, str]] = {
    "happy": {
        "label": "Happy",
        "emoji": "😊",
        "color": "#10B981",
        "bg": "#ECFDF5",
        "border": "#A7F3D0",
        "description": "Positive energy, joy, optimism, gratitude, or excitement.",
        "reflection": "Happiness often reflects moments of alignment, connection, or relief—worth savoring intentionally.",
    },
    "love": {
        "label": "Love",
        "emoji": "❤️",
        "color": "#EC4899",
        "bg": "#FDF2F8",
        "border": "#FBCFE8",
        "description": "Affection, deep care, warmth, appreciation, and emotional closeness.",
        "reflection": "Feeling connected and caring deeply for others or yourself is a grounding emotional anchor.",
    },
    "sad": {
        "label": "Sad",
        "emoji": "😢",
        "color": "#3B82F6",
        "bg": "#EFF6FF",
        "border": "#BFDBFE",
        "description": "Sorrow, loneliness, hurt, grief, or feeling emotionally let down.",
        "reflection": "Sadness is a natural signal that something matters to you. Gentle rest or talking with someone you trust can help.",
    },
    "anxious": {
        "label": "Anxious",
        "emoji": "😰",
        "color": "#F59E0B",
        "bg": "#FFFBEB",
        "border": "#FDE68A",
        "description": "Worry, restlessness, racing thoughts, stress, or unease about what might happen.",
        "reflection": "When thoughts race ahead, grounding your breathing or focusing on one small immediate step can ease tension.",
    },
    "angry": {
        "label": "Angry",
        "emoji": "😠",
        "color": "#EF4444",
        "bg": "#FEF2F2",
        "border": "#FECACA",
        "description": "Frustration, irritation, resentment, or feeling treated unfairly.",
        "reflection": "Anger often points to a crossed boundary or unmet need. Stepping back briefly can give space for clarity.",
    },
    "depressed": {
        "label": "Depressed",
        "emoji": "😔",
        "color": "#6366F1",
        "bg": "#EEF2FF",
        "border": "#C7D2FE",
        "description": "Persistent emptiness, emotional numbness, exhaustion, or loss of motivation and joy.",
        "reflection": "Carrying heaviness or numbness alone is exhausting. Reaching out to a trusted person or professional can lighten that weight.",
    },
    "neutral": {
        "label": "Neutral",
        "emoji": "😐",
        "color": "#64748B",
        "bg": "#F8FAFC",
        "border": "#CBD5E1",
        "description": "Calm, balanced, ordinary, or factual expression without strong emotional spikes.",
        "reflection": "A steady or ordinary state offers quiet breathing room and mental clarity.",
    },
}


@dataclass
class SignalTerm:
    """A word or phrase that influenced the predicted emotion."""

    term: str
    impact: float


@dataclass
class PredictionResult:
    """Complete, transparent result returned by EmotionPredictor."""

    original_text: str
    cleaned_text: str
    emotion: str
    confidence: float  # 0.0 to 1.0
    probabilities: dict[str, float]
    reliability: str  # "High", "Moderate", "Ambiguous", "Insufficient Signal"
    is_low_signal: bool
    is_ambiguous: bool
    secondary_emotion: str | None
    secondary_confidence: float | None
    explanation: str
    top_signals: list[SignalTerm] = field(default_factory=list)
    corrections: list[tuple[str, str]] = field(default_factory=list)
    negation_detected: bool = False
    matched_word_count: int = 0


def validate_input(text: str) -> tuple[bool, str | None]:
    """Validate user input before running inference."""
    if not isinstance(text, str) or not text.strip():
        return False, "Please enter a sentence or thought describing how you feel."

    stripped = text.strip()
    if len(stripped) > 2500:
        return (
            False,
            "Your entry is longer than 2,500 characters. Please shorten it to a few sentences or a paragraph.",
        )

    alpha_chars = re.findall(r"[a-zA-Z]", stripped)
    if len(alpha_chars) < 2:
        return (
            False,
            "Please enter meaningful words (not only numbers or punctuation) so the model can analyze your text.",
        )

    return True, None


def _format_signal_term(raw_term: str) -> str:
    """Format internal negation tokens like 'not_happy' or 'not not_happy' cleanly."""
    parts = raw_term.split()
    if len(parts) == 2 and parts[0] == "not" and parts[1].startswith("not_"):
        return f"not {parts[1][4:]} (negated)"
    if len(parts) == 2 and parts[0] in {"no", "never", "cannot"} and parts[1].startswith("not_"):
        return f"{parts[0]} {parts[1][4:]} (negated)"
    formatted = []
    for p in parts:
        if p.startswith("not_"):
            formatted.append(f"not {p[4:]} (negated)")
        else:
            formatted.append(p)
    return " ".join(formatted)


class EmotionPredictor:
    """Loads trained scikit-learn artifacts and produces calibrated, explainable predictions."""

    def __init__(self, base_dir: Path = BASE_DIR) -> None:
        self.base_dir = Path(base_dir)
        self.model = joblib.load(self.base_dir / "model.pk1")
        self.vectorizer = joblib.load(self.base_dir / "vectorizer.pk1")
        self.label_encoder = joblib.load(self.base_dir / "label_encoder.pk1")
        self.classes: list[str] = self.label_encoder.classes_.tolist()

        # Support both FeatureUnion(word, char) and legacy single TfidfVectorizer
        if hasattr(self.vectorizer, "transformer_list"):
            self._word_vectorizer = self.vectorizer.transformer_list[0][1]
        else:
            self._word_vectorizer = self.vectorizer

        self._word_features = self._word_vectorizer.get_feature_names_out()
        self._word_vocab = frozenset(
            tok for tok in self._word_vectorizer.vocabulary_.keys() if " " not in tok and not tok.startswith("not_")
        )

    def predict(self, text: str) -> PredictionResult:
        """Analyze input text and return predicted emotion, probabilities, and explanation."""
        prep: PreprocessingResult = preprocess_text(text, extra_vocab=self._word_vocab)
        if not prep.model_text:
            neutral_probs = {cls: (1.0 if cls == "neutral" else 0.0) for cls in self.classes}
            return PredictionResult(
                original_text=text,
                cleaned_text="",
                emotion="neutral",
                confidence=0.0,
                probabilities=neutral_probs,
                reliability="Insufficient Signal",
                is_low_signal=True,
                is_ambiguous=False,
                secondary_emotion=None,
                secondary_confidence=None,
                explanation="No analyzable words remained after cleaning. Please enter a clearer description.",
                corrections=prep.corrections,
                negation_detected=prep.negation_detected,
                matched_word_count=0,
            )

        X_full = self.vectorizer.transform([prep.model_text])
        X_word = self._word_vectorizer.transform([prep.model_text])
        matched_indices = X_word.nonzero()[1]
        matched_terms = [str(self._word_features[idx]) for idx in matched_indices]

        # Count meaningful (non-filler) matched vocabulary terms
        meaningful_matches = [
            term
            for term in matched_terms
            if any(part not in FILLER_WORDS for part in term.split())
        ]

        raw_probs = self.model.predict_proba(X_full)[0]
        prob_map = {cls: float(prob) for cls, prob in zip(self.classes, raw_probs)}
        ranked = sorted(prob_map.items(), key=lambda kv: kv[1], reverse=True)

        top1_emotion, top1_prob = ranked[0]
        top2_emotion, top2_prob = ranked[1] if len(ranked) > 1 else (None, 0.0)
        margin = top1_prob - top2_prob

        # OOV / Insufficient Signal Guardrail:
        # Prevent reporting misleading confidence when text shares no meaningful vocabulary with the model.
        if len(meaningful_matches) == 0:
            explanation = (
                "Your input did not contain recognizable emotional cues from the model's trained vocabulary. "
                "Instead of guessing an arbitrary emotion, it is marked as Neutral / Insufficient Signal."
            )
            return PredictionResult(
                original_text=text,
                cleaned_text=prep.cleaned_text,
                emotion="neutral",
                confidence=prob_map.get("neutral", top1_prob),
                probabilities=prob_map,
                reliability="Insufficient Signal",
                is_low_signal=True,
                is_ambiguous=False,
                secondary_emotion=None,
                secondary_confidence=None,
                explanation=explanation,
                top_signals=[],
                corrections=prep.corrections,
                negation_detected=prep.negation_detected,
                matched_word_count=0,
            )

        # Reliability and ambiguity assessment
        is_ambiguous = False
        if top1_prob >= 0.45 and margin >= 0.12:
            reliability = "High"
        elif top1_prob >= 0.30 and margin >= 0.05:
            reliability = "Moderate"
        else:
            reliability = "Ambiguous"
            is_ambiguous = True

        # Extract word-level feature contributions for explainability
        top1_idx = self.classes.index(top1_emotion)
        n_word = len(self._word_features)
        coefs = self.model.coef_[top1_idx, :n_word]
        signal_map: dict[str, float] = {}
        for idx in matched_indices:
            raw_term = str(self._word_features[idx])
            if raw_term in FILLER_WORDS:
                continue
            weight = float(X_word[0, idx] * coefs[idx])
            if weight > 0.01:
                display_term = _format_signal_term(raw_term)
                if display_term not in signal_map or weight > signal_map[display_term]:
                    signal_map[display_term] = weight
        signals = [
            SignalTerm(term=t, impact=round(w, 4))
            for t, w in sorted(signal_map.items(), key=lambda kv: kv[1], reverse=True)[:5]
        ]

        # Build human-readable explanation
        signal_names = ", ".join(f'"{s.term}"' for s in signals[:3])
        if is_ambiguous and top2_emotion:
            explanation = (
                f"Mixed or subtle emotional cues detected between {top1_emotion.title()} ({top1_prob:.1%}) "
                f"and {top2_emotion.title()} ({top2_prob:.1%})."
            )
        elif signal_names:
            explanation = f"Predicted {top1_emotion.title()} primarily driven by recognized expressions: {signal_names}."
        else:
            explanation = f"Predicted {top1_emotion.title()} based on overall character and phrasing patterns."

        if prep.negation_detected:
            explanation += " Negation phrasing was detected and factored into scoring."

        return PredictionResult(
            original_text=text,
            cleaned_text=prep.cleaned_text,
            emotion=top1_emotion,
            confidence=top1_prob,
            probabilities=prob_map,
            reliability=reliability,
            is_low_signal=False,
            is_ambiguous=is_ambiguous,
            secondary_emotion=top2_emotion if is_ambiguous or top2_prob >= 0.18 else None,
            secondary_confidence=top2_prob if is_ambiguous or top2_prob >= 0.18 else None,
            explanation=explanation,
            top_signals=signals,
            corrections=prep.corrections,
            negation_detected=prep.negation_detected,
            matched_word_count=len(meaningful_matches),
        )


def load_model_metrics(base_dir: Path = BASE_DIR) -> dict | None:
    """Load saved cross-validation metrics if available."""
    metrics_path = Path(base_dir) / "model_metrics.json"
    if not metrics_path.exists():
        return None
    try:
        return json.loads(metrics_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

