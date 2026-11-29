"""Theme-adaptive reusable UI components for the Mental Health Emotion Detector."""

from __future__ import annotations

import html

import streamlit as st

from ml.predictor import EMOTION_METADATA, PredictionResult

RELIABILITY_CLASSES: dict[str, str] = {
    "High": "rel-high",
    "Moderate": "rel-moderate",
    "Ambiguous": "rel-ambiguous",
    "Insufficient Signal": "rel-insufficient",
}

# Theme-safe translucent RGBA accents that maintain contrast on both light and dark cards
EMOTION_TINTS: dict[str, tuple[str, str]] = {
    "happy": ("rgba(16, 185, 129, 0.13)", "rgba(16, 185, 129, 0.34)"),
    "love": ("rgba(236, 72, 153, 0.13)", "rgba(236, 72, 153, 0.34)"),
    "sad": ("rgba(59, 130, 246, 0.13)", "rgba(59, 130, 246, 0.34)"),
    "anxious": ("rgba(245, 158, 11, 0.14)", "rgba(245, 158, 11, 0.36)"),
    "angry": ("rgba(239, 68, 68, 0.13)", "rgba(239, 68, 68, 0.34)"),
    "depressed": ("rgba(99, 102, 241, 0.14)", "rgba(99, 102, 241, 0.36)"),
    "neutral": ("var(--bg-subtle)", "var(--border-strong)"),
}


def get_emotion_badge_style(emotion: str) -> tuple[str, str, str]:
    """Return (text_color, tint_bg, tint_border) compatible with Light and Dark themes."""
    meta = EMOTION_METADATA.get(emotion, EMOTION_METADATA["neutral"])
    fg = "var(--text-secondary)" if emotion == "neutral" else meta["color"]
    bg, border = EMOTION_TINTS.get(emotion, EMOTION_TINTS["neutral"])
    return fg, bg, border


def render_hero() -> None:
    """Render the landing hero banner."""
    st.markdown(
        """
        <div class="hero-wrapper">
            <div class="hero-badge">AI-Powered Self-Reflection · Local Scikit-Learn NLP</div>
            <h1 class="hero-title">
                Understand emotional tone in your writing with
                <span class="hero-gradient-text">clarity and nuance</span>.
            </h1>
            <p class="hero-subtitle">
                Share a thought, journal snippet, or daily reflection. Our hybrid word-and-character
                NLP model detects emotional patterns, calibrates confidence, and surfaces the exact
                expressions driving each prediction—100% locally without external APIs.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_disclaimer_banner(compact: bool = False) -> None:
    """Render an ethical & non-diagnostic disclaimer."""
    extra = (
        ""
        if compact
        else " If you are experiencing severe distress or thoughts of self-harm, please reach out to a qualified healthcare professional or local crisis support service."
    )
    st.markdown(
        f"""
        <div class="disclaimer-box">
            <strong>Experimental Reflection Tool — Not Medical Advice:</strong>
            This application uses a statistical text classifier for personal reflection and educational
            purposes only. It cannot diagnose mental health conditions or replace professional care.{extra}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_emotion_overview_grid() -> None:
    """Display the 7 supported emotion categories in a responsive card grid."""
    items = list(EMOTION_METADATA.items())
    cols = st.columns(3)
    for idx, (key, meta) in enumerate(items):
        fg, bg, border = get_emotion_badge_style(key)
        with cols[idx % 3]:
            st.markdown(
                f"""
                <div class="saas-card-compact" style="border-top: 3px solid {meta['color']}; margin-bottom: 0.9rem;">
                    <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:0.5rem;">
                        <span style="font-weight:700; font-size:1rem; color:var(--text-primary);">
                            {meta['emoji']} {meta['label']}
                        </span>
                        <span class="pill" style="background:{bg}; color:{fg}; border:1px solid {border};">
                            {key}
                        </span>
                    </div>
                    <p style="font-size:0.87rem; color:var(--text-secondary); margin:0; line-height:1.55;">
                        {html.escape(meta['description'])}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_result_card(result: PredictionResult) -> None:
    """Render the primary emotion detection card with reliability & explainability."""
    meta = EMOTION_METADATA.get(result.emotion, EMOTION_METADATA["neutral"])
    fg, tint_bg, tint_border = get_emotion_badge_style(result.emotion)
    rel_cls = RELIABILITY_CLASSES.get(result.reliability, "rel-moderate")

    confidence_display = (
        "Low / Uncalibrated" if result.is_low_signal else f"{result.confidence * 100:.1f}%"
    )

    secondary_html = ""
    if result.secondary_emotion and result.secondary_confidence is not None:
        sec_meta = EMOTION_METADATA.get(result.secondary_emotion, EMOTION_METADATA["neutral"])
        sec_fg, sec_bg, sec_border = get_emotion_badge_style(result.secondary_emotion)
        secondary_html = (
            f'<span class="pill" style="background:{sec_bg}; color:{sec_fg}; '
            f'border:1px solid {sec_border}; margin-left:0.4rem; margin-top:0.25rem;">'
            f'Secondary: {sec_meta["emoji"]} {sec_meta["label"]} ({result.secondary_confidence * 100:.1f}%)'
            f"</span>"
        )

    st.markdown(
        f"""
        <div class="saas-card" style="border-top: 4px solid {meta['color']};">
            <div style="display:flex; flex-wrap:wrap; align-items:flex-start; justify-content:space-between; gap:0.75rem; margin-bottom:1.05rem;">
                <div>
                    <div style="font-size:0.76rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--text-muted); font-weight:700;">
                        Primary Emotional Signal
                    </div>
                    <div style="font-size:1.9rem; font-weight:800; color:var(--text-primary); margin-top:0.15rem; line-height:1.2;">
                        {meta['emoji']} {meta['label']}
                    </div>
                </div>
                <div style="display:flex; flex-wrap:wrap; justify-content:flex-end; align-items:center;">
                    <span class="pill {rel_cls}">
                        Signal Reliability: {html.escape(result.reliability)}
                    </span>
                    {secondary_html}
                </div>
            </div>
            <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap:0.85rem; margin-bottom:1rem;">
                <div class="stat-tile">
                    <div class="stat-tile-label">Model Confidence</div>
                    <div class="stat-tile-value" style="color:{fg};">
                        {confidence_display}
                    </div>
                </div>
                <div class="stat-tile">
                    <div class="stat-tile-label">Matched Domain Cues</div>
                    <div class="stat-tile-value">
                        {result.matched_word_count} term{"s" if result.matched_word_count != 1 else ""}
                    </div>
                </div>
            </div>
            <div style="background:{tint_bg}; border:1px solid {tint_border}; border-radius:12px; padding:0.85rem 1rem; margin-bottom:0.85rem;">
                <div style="font-size:0.89rem; color:var(--text-primary); line-height:1.58;">
                    <strong>Why this result:</strong> {html.escape(result.explanation)}
                </div>
            </div>
            <div style="font-size:0.92rem; color:var(--text-secondary); font-style:italic; line-height:1.58;">
                “{html.escape(meta['reflection'])}”
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if result.top_signals or result.corrections or result.negation_detected:
        chips_html = ""
        if result.top_signals:
            chips_html += (
                '<div style="font-size:0.82rem; font-weight:700; color:var(--text-primary); margin-bottom:0.4rem;">'
                "Top Contributing Expressions</div>"
            )
            for sig in result.top_signals:
                chips_html += (
                    f'<span class="signal-chip">{html.escape(sig.term)} '
                    f'<span style="color:{fg}; font-weight:700;">+{sig.impact:.2f}</span></span>'
                )
        if result.corrections:
            corr_str = ", ".join(
                f"{html.escape(src)} → {html.escape(dst)}" for src, dst in result.corrections
            )
            chips_html += (
                f'<div style="font-size:0.82rem; color:var(--text-secondary); margin-top:0.65rem;">'
                f"<strong>Spelling normalized:</strong> {corr_str}</div>"
            )
        if result.negation_detected:
            chips_html += (
                '<div style="font-size:0.82rem; color:var(--text-secondary); margin-top:0.35rem;">'
                "<strong>Negation handling:</strong> Negated phrasing was preserved during feature extraction."
                "</div>"
            )
        st.markdown(f'<div class="saas-card">{chips_html}</div>', unsafe_allow_html=True)


def render_probability_bars(result: PredictionResult) -> None:
    """Render calibrated probability distribution bars across all 7 emotions."""
    if result.is_low_signal:
        st.info(
            "Probability breakdown is hidden because no meaningful emotion-domain vocabulary was matched. "
            "Showing uninformative prior probabilities would be misleading."
        )
        return

    ranked = sorted(result.probabilities.items(), key=lambda kv: kv[1], reverse=True)
    rows_html = ""
    for emotion, prob in ranked:
        meta = EMOTION_METADATA.get(emotion, EMOTION_METADATA["neutral"])
        pct = prob * 100
        rows_html += (
            f'<div class="prob-row">'
            f'  <div class="prob-label">{meta["emoji"]} {meta["label"]}</div>'
            f'  <div class="prob-track">'
            f'    <div class="prob-fill" style="width:{pct:.1f}%; background:{meta["color"]};"></div>'
            f'  </div>'
            f'  <div class="prob-value">{pct:.1f}%</div>'
            f'</div>'
        )

    st.markdown(
        f"""
        <div class="saas-card">
            <div style="font-size:1.02rem; font-weight:700; color:var(--text-primary); margin-bottom:0.2rem;">
                Emotion Probability Distribution
            </div>
            <div style="font-size:0.83rem; color:var(--text-muted); margin-bottom:1.05rem;">
                Relative likelihood assigned by the classifier across all 7 categories
            </div>
            {rows_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_history() -> None:
    """Render a clean empty state when no history entries match or exist."""
    st.markdown(
        """
        <div class="empty-state">
            <div style="font-size:2.1rem; margin-bottom:0.45rem;">📝</div>
            <div style="font-size:1.08rem; font-weight:700; color:var(--text-primary); margin-bottom:0.35rem;">
                No Emotion Analyses Recorded Yet
            </div>
            <div style="font-size:0.92rem; color:var(--text-secondary); max-width:440px; margin:0 auto; line-height:1.55;">
                Head over to the Emotion Analyzer to evaluate a thought or journal entry.
                Your results and emotional distribution trends will appear here.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
