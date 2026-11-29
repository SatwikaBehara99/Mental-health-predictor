"""Mental Health Emotion Detector — Modern AI SaaS Reflection & Analysis App."""

from __future__ import annotations

import html
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from ml.predictor import (
    EMOTION_METADATA,
    EmotionPredictor,
    PredictionResult,
    load_model_metrics,
    validate_input,
)
from services.history_store import (
    append_entry,
    build_history_entry,
    clear_history_file,
    delete_entry,
    filter_history,
    history_to_csv_bytes,
    load_history,
)
from services.preferences_store import (
    THEME_OPTIONS,
    load_theme_preference,
    normalize_theme_mode,
    save_theme_preference,
)
from ui.components import (
    get_emotion_badge_style,
    render_disclaimer_banner,
    render_emotion_overview_grid,
    render_empty_history,
    render_hero,
    render_probability_bars,
    render_result_card,
)
from ui.styles import inject_global_styles

BASE_DIR = Path(__file__).resolve().parent

SAMPLE_PROMPTS: dict[str, str] = {
    "😊 Happy": "I woke up feeling refreshed and excited about how well things are going today!",
    "😰 Anxious": "I keep overthinking tomorrow's presentation and my heart won't slow down.",
    "😢 Sad": "I feel lonely tonight and there is a heavy weight on my heart.",
    "😠 Angry": "I'm losing my temper because nobody is listening or respecting my boundaries.",
    "😔 Depressed": "Even small tasks feel overwhelming and I feel emotionally numb lately.",
    "❤️ Love": "I'm so grateful to have people who care about me and make me feel safe.",
    "💔 Negation": "I am not happy at all today and nothing feels exciting.",
    "✍️ Typo": "Im feelng anxius and cant stop worying about what might go wrong.",
    "😐 Neutral": "Today was pretty ordinary, just finished routine chores and made tea.",
}

NAV_PAGES = ["Home", "Emotion Analyzer", "History & Insights", "About & Ethics"]
NAV_DISPLAY: dict[str, str] = {
    "Home": "🏠  Home",
    "Emotion Analyzer": "🔍  Emotion Analyzer",
    "History & Insights": "📊  History & Insights",
    "About & Ethics": "📘  About & Ethics",
}
THEME_DISPLAY: dict[str, str] = {
    "Light Mode": "☀️  Light Mode",
    "Dark Mode": "🌙  Dark Mode",
    "System Default": "💻  System Default",
}


st.set_page_config(
    page_title="Mental Health Emotion Detector",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def get_predictor() -> EmotionPredictor:
    """Load and cache the trained ML predictor across reruns."""
    return EmotionPredictor(base_dir=BASE_DIR)


def _resolve_initial_theme() -> str:
    """Resolve theme from URL query params first, then persistent local storage."""
    qp_theme = st.query_params.get("theme")
    if isinstance(qp_theme, list):
        qp_theme = qp_theme[0] if qp_theme else None
    if qp_theme:
        resolved = normalize_theme_mode(qp_theme)
        save_theme_preference(resolved)
        return resolved
    return load_theme_preference()


def init_session_state() -> None:
    """Initialize required session state keys safely."""
    if "nav_page" not in st.session_state:
        st.session_state.nav_page = "Home"
    if "analysis_input" not in st.session_state:
        st.session_state.analysis_input = ""
    if "latest_result" not in st.session_state:
        st.session_state.latest_result = None
    if "history" not in st.session_state:
        st.session_state.history = load_history()
    if "confirm_clear_history" not in st.session_state:
        st.session_state.confirm_clear_history = False
    if "theme_mode" not in st.session_state:
        st.session_state.theme_mode = _resolve_initial_theme()
    if "theme_selector" not in st.session_state:
        st.session_state.theme_selector = st.session_state.theme_mode


def on_theme_change() -> None:
    """Persist selected theme across reruns and browser sessions."""
    chosen = normalize_theme_mode(st.session_state.theme_selector)
    st.session_state.theme_mode = chosen
    save_theme_preference(chosen)
    st.query_params["theme"] = chosen


def navigate_to(page: str) -> None:
    """Switch active page via callback."""
    st.session_state.nav_page = page


def set_sample_prompt(text: str) -> None:
    """Populate the text area with a sample prompt."""
    st.session_state.analysis_input = text


def clear_input_text() -> None:
    """Clear only the current text area and active result without wiping history."""
    st.session_state.analysis_input = ""
    st.session_state.latest_result = None


def _is_effective_dark_mode(theme_mode: str) -> bool:
    """Determine effective light/dark mode for canvas charts."""
    if theme_mode == "Dark Mode":
        return True
    if theme_mode == "Light Mode":
        return False
    ctx_theme = getattr(getattr(st.context, "theme", None), "type", None)
    return ctx_theme == "dark"


def render_sidebar(metrics: dict | None) -> str:
    """Render sidebar branding, navigation, appearance selector, and model summary."""
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-logo">🧠</div>
                <div>
                    <p class="sidebar-brand-title">Emotion Detector</p>
                    <p class="sidebar-brand-sub">Mindful AI Reflection</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; '
            'letter-spacing:0.08em; color:var(--text-muted); margin-bottom:0.35rem;">Workspace</div>',
            unsafe_allow_html=True,
        )
        selected = st.radio(
            "Navigation",
            NAV_PAGES,
            key="nav_page",
            format_func=lambda p: NAV_DISPLAY.get(p, p),
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown(
            '<div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; '
            'letter-spacing:0.08em; color:var(--text-muted); margin-bottom:0.35rem;">Appearance</div>',
            unsafe_allow_html=True,
        )
        st.radio(
            "Theme",
            list(THEME_OPTIONS),
            key="theme_selector",
            on_change=on_theme_change,
            format_func=lambda t: THEME_DISPLAY.get(t, t),
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown(
            '<div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; '
            'letter-spacing:0.08em; color:var(--text-muted); margin-bottom:0.45rem;">Session Overview</div>',
            unsafe_allow_html=True,
        )
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Saved Logs", len(st.session_state.history))
        with col2:
            acc = f"{metrics['cv_accuracy'] * 100:.0f}%" if metrics else "—"
            st.metric("CV Accuracy", acc)

        st.caption(
            "Runs 100% locally with scikit-learn TF-IDF + Logistic Regression. "
            "Not a medical or diagnostic tool."
        )
    return selected


def render_home_page() -> None:
    """Render landing overview page."""
    render_hero()

    cta_col1, cta_col2, _ = st.columns([1.25, 1.25, 2.5])
    with cta_col1:
        st.button(
            "Start Analyzing Text →",
            type="primary",
            width="stretch",
            on_click=navigate_to,
            args=("Emotion Analyzer",),
        )
    with cta_col2:
        st.button(
            "About & Methodology",
            type="secondary",
            width="stretch",
            on_click=navigate_to,
            args=("About & Ethics",),
        )

    st.markdown("### How It Works")
    step_cols = st.columns(3)
    steps = [
        (
            "1. Smart Text Cleaning",
            "Normalizes contractions, smart quotes, elongated words, common typos, and clause-bounded negations (e.g., 'not happy').",
        ),
        (
            "2. Hybrid ML Scoring",
            "Combines word 1–2 grams and character 3–5 grams with a cross-validated Logistic Regression classifier trained on 7 emotion states.",
        ),
        (
            "3. Honest Calibration",
            "Reports full 7-class probabilities, flags mixed or ambiguous signals, and withholds guesses on unrelated gibberish text.",
        ),
    ]
    for col, (title, body) in zip(step_cols, steps):
        with col:
            st.markdown(
                f"""
                <div class="saas-card-compact">
                    <div style="font-weight:700; font-size:0.98rem; color:var(--text-primary); margin-bottom:0.45rem;">
                        {html.escape(title)}
                    </div>
                    <p style="font-size:0.88rem; color:var(--text-secondary); margin:0; line-height:1.58;">
                        {html.escape(body)}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("### Supported Emotion Categories")
    render_emotion_overview_grid()
    render_disclaimer_banner()


def render_analyzer_page(predictor: EmotionPredictor) -> None:
    """Render the interactive Emotion Analysis Dashboard."""
    st.markdown("## Emotion Analysis Dashboard")
    st.caption(
        "Write freely about how you're feeling, or pick a quick example below to test phrasing, negation, and typos."
    )

    st.markdown("**Try an example:**")
    sample_items = list(SAMPLE_PROMPTS.items())
    row1 = st.columns(5)
    for idx, (label, prompt) in enumerate(sample_items[:5]):
        with row1[idx]:
            st.button(
                label,
                key=f"sample_1_{idx}",
                width="stretch",
                on_click=set_sample_prompt,
                args=(prompt,),
            )
    row2 = st.columns(4)
    for idx, (label, prompt) in enumerate(sample_items[5:]):
        with row2[idx]:
            st.button(
                label,
                key=f"sample_2_{idx}",
                width="stretch",
                on_click=set_sample_prompt,
                args=(prompt,),
            )

    user_text = st.text_area(
        "How are you feeling right now?",
        key="analysis_input",
        height=140,
        max_chars=2500,
        placeholder="Example: I've been feeling restless about tomorrow's deadline, even though things are mostly fine...",
    )

    char_count = len(user_text.strip())
    word_count = len(user_text.split()) if user_text.strip() else 0
    st.caption(f"{word_count} words · {char_count} / 2,500 characters")

    btn_col1, btn_col2, _ = st.columns([1.3, 1.0, 2.7])
    with btn_col1:
        analyze_clicked = st.button("🔍 Analyze Emotion", type="primary", width="stretch")
    with btn_col2:
        st.button(
            "🧹 Clear Text",
            type="secondary",
            width="stretch",
            on_click=clear_input_text,
        )

    if analyze_clicked:
        is_valid, error_msg = validate_input(user_text)
        if not is_valid:
            st.warning(error_msg)
        else:
            with st.spinner("Analyzing emotional patterns..."):
                result: PredictionResult = predictor.predict(user_text)
            st.session_state.latest_result = result
            entry = build_history_entry(result)
            st.session_state.history = append_entry(st.session_state.history, entry)

    latest: PredictionResult | None = st.session_state.latest_result
    if latest is not None:
        st.divider()
        left_col, right_col = st.columns([1.2, 1.0], gap="large")
        with left_col:
            render_result_card(latest)
        with right_col:
            render_probability_bars(latest)
        render_disclaimer_banner(compact=True)
    else:
        st.info("Enter your thoughts above and click **Analyze Emotion** to view your emotion breakdown and explanation.")


def render_history_page() -> None:
    """Render persistent Emotion History, search, filter, and trend insights."""
    st.markdown("## Emotion History & Insights")
    entries = st.session_state.history

    if not entries:
        render_empty_history()
        st.markdown("")
        st.button(
            "Analyze Your First Entry →",
            type="primary",
            on_click=navigate_to,
            args=("Emotion Analyzer",),
        )
        return

    df_all = pd.DataFrame(entries)
    top_emotion = df_all["emotion"].mode().iloc[0]
    top_meta = EMOTION_METADATA.get(top_emotion, EMOTION_METADATA["neutral"])
    low_sig_series = (
        df_all["is_low_signal"].fillna(False).astype(bool)
        if "is_low_signal" in df_all.columns
        else pd.Series(False, index=df_all.index)
    )
    valid_conf = df_all[~low_sig_series]["confidence"]
    avg_conf = f"{valid_conf.mean():.1f}%" if len(valid_conf) > 0 else "—"

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Analyses", len(entries))
    m2.metric("Most Frequent Emotion", f"{top_meta['emoji']} {top_meta['label']}")
    m3.metric("Average Confidence", avg_conf)

    st.divider()

    f_col1, f_col2, f_col3 = st.columns([2.0, 2.0, 1.2])
    with f_col1:
        search_query = st.text_input(
            "Search reflections",
            placeholder="Filter by keyword or phrase...",
        )
    with f_col2:
        selected_emotions = st.multiselect(
            "Filter by emotion",
            options=list(EMOTION_METADATA.keys()),
            format_func=lambda k: f"{EMOTION_METADATA[k]['emoji']} {EMOTION_METADATA[k]['label']}",
        )
    with f_col3:
        st.markdown("<div style='height:1.7rem;'></div>", unsafe_allow_html=True)
        st.download_button(
            "⬇ Export CSV",
            data=history_to_csv_bytes(entries),
            file_name="emotion_history.csv",
            mime="text/csv",
            width="stretch",
        )

    filtered = filter_history(entries, query=search_query, emotions=selected_emotions or None)

    c_col1, c_col2 = st.columns([3, 1.2])
    with c_col1:
        st.caption(f"Showing {len(filtered)} of {len(entries)} recorded entries")
    with c_col2:
        if not st.session_state.confirm_clear_history:
            if st.button("🗑 Clear History", width="stretch"):
                st.session_state.confirm_clear_history = True
                st.rerun()
        else:
            sub1, sub2 = st.columns(2)
            with sub1:
                if st.button("Confirm", type="primary", width="stretch"):
                    st.session_state.history = clear_history_file()
                    st.session_state.confirm_clear_history = False
                    st.rerun()
            with sub2:
                if st.button("Cancel", width="stretch"):
                    st.session_state.confirm_clear_history = False
                    st.rerun()

    if not filtered:
        st.info("No entries match your current search or emotion filter.")
        return

    counts_df = pd.DataFrame(filtered)["emotion"].value_counts().reset_index()
    counts_df.columns = ["emotion", "count"]
    counts_df["label"] = counts_df["emotion"].map(
        lambda e: f"{EMOTION_METADATA.get(e, EMOTION_METADATA['neutral'])['emoji']} {e.title()}"
    )
    counts_df["color"] = counts_df["emotion"].map(
        lambda e: EMOTION_METADATA.get(e, EMOTION_METADATA["neutral"])["color"]
    )

    is_dark = _is_effective_dark_mode(st.session_state.theme_mode)
    axis_label_color = "#CBD5E1" if is_dark else "#475569"
    axis_grid_color = "#334155" if is_dark else "#E2E8F0"

    chart = (
        alt.Chart(counts_df)
        .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
        .encode(
            x=alt.X("count:Q", title="Number of Analyses", axis=alt.Axis(tickMinStep=1)),
            y=alt.Y("label:N", sort="-x", title=""),
            color=alt.Color("color:N", scale=None, legend=None),
            tooltip=["label", "count"],
        )
        .properties(height=max(180, len(counts_df) * 38), background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=axis_label_color,
            titleColor=axis_label_color,
            gridColor=axis_grid_color,
            domainColor=axis_grid_color,
            labelFontSize=12,
            titleFontSize=12,
        )
    )
    st.markdown("### Emotion Distribution")
    st.altair_chart(chart, width="stretch")

    st.markdown("### Recorded Entries")
    for item in filtered:
        emo = item.get("emotion", "neutral")
        meta = EMOTION_METADATA.get(emo, EMOTION_METADATA["neutral"])
        fg, _, _ = get_emotion_badge_style(emo)
        conf_txt = (
            "Insufficient Signal"
            if item.get("is_low_signal")
            else f"{item.get('confidence', 0):.1f}% ({item.get('reliability', 'Moderate')})"
        )
        with st.container():
            row_left, row_right = st.columns([6, 1])
            with row_left:
                st.markdown(
                    f"""
                    <div class="saas-card" style="border-left: 4px solid {meta['color']}; padding: 1.05rem 1.25rem;">
                        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:0.5rem; margin-bottom:0.45rem;">
                            <span style="font-weight:700; color:var(--text-primary);">
                                {meta['emoji']} {meta['label']} · <span style="color:{fg};">{html.escape(conf_txt)}</span>
                            </span>
                            <span style="font-size:0.78rem; color:var(--text-muted);">{html.escape(str(item.get('display_time', '')))}</span>
                        </div>
                        <p style="margin:0 0 0.45rem 0; color:var(--text-primary); font-size:0.95rem; line-height:1.55;">
                            “{html.escape(str(item.get('text', '')))}”
                        </p>
                        <div style="font-size:0.83rem; color:var(--text-secondary);">
                            {html.escape(str(item.get('explanation', '')))}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with row_right:
                st.markdown("<div style='height:1.2rem;'></div>", unsafe_allow_html=True)
                if st.button("Delete", key=f"del_{item['id']}", width="stretch"):
                    st.session_state.history = delete_entry(st.session_state.history, item["id"])
                    st.rerun()


def render_about_page(metrics: dict | None) -> None:
    """Render methodology, model performance metrics, limitations, and medical disclaimer."""
    st.markdown("## About, Methodology & Ethics")

    render_disclaimer_banner()
    st.markdown("")

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown(
            """
            <div class="saas-card">
                <h4 style="margin-top:0; color:var(--text-primary);">Purpose & Architecture</h4>
                <p style="font-size:0.92rem; color:var(--text-secondary); line-height:1.6;">
                    The <strong>Mental Health Emotion Detector</strong> helps users pause and reflect on the
                    emotional tone of their written thoughts. Rather than using opaque third-party APIs,
                    all analysis runs locally on a transparent scikit-learn NLP pipeline:
                </p>
                <ul style="font-size:0.9rem; color:var(--text-secondary); line-height:1.65; padding-left:1.15rem;">
                    <li><strong>Text Normalization:</strong> Expands contractions, normalizes smart quotes and elongated words, corrects common spelling errors, and tags clause-bounded negations.</li>
                    <li><strong>Hybrid Vectorization:</strong> Combines word 1–2 grams and character 3–5 grams to handle both phrasing and minor spelling variations.</li>
                    <li><strong>Calibrated Classification:</strong> Class-balanced Logistic Regression produces 7-class probability estimates and feature-level explanations.</li>
                    <li><strong>OOV Guardrail:</strong> Inputs with zero recognized emotional vocabulary are flagged as <em>Insufficient Signal</em> rather than guessed randomly.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="saas-card">
                <h4 style="margin-top:0; color:var(--text-primary);">Known Limitations & Privacy</h4>
                <ul style="font-size:0.9rem; color:var(--text-secondary); line-height:1.65; padding-left:1.15rem;">
                    <li><strong>Local-First Privacy:</strong> All NLP inference and optional session logs remain on your machine without external API transmission.</li>
                    <li><strong>No Deep Context or Sarcasm:</strong> Bag-of-n-grams models cannot reliably detect sarcasm, irony, or complex multi-paragraph narratives.</li>
                    <li><strong>Small Curated Dataset:</strong> The classifier is trained on a compact curated dataset of short English emotional statements, not clinical transcripts.</li>
                    <li><strong>Not Diagnostic:</strong> Labels like <em>Depressed</em> or <em>Anxious</em> refer only to surface linguistic patterns—never a clinical diagnosis.</li>
                </ul>
                <div class="stat-tile">
                    <div style="font-size:0.86rem; color:var(--text-secondary); line-height:1.55;">
                        <strong style="color:var(--text-primary);">Support Note:</strong> If you or someone you know is struggling emotionally, please consider reaching out to a trusted friend, healthcare professional, or local support helpline (such as 988 in the US/Canada or your local emergency/crisis line).
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if metrics:
        st.markdown("### Model Evaluation (Stratified Cross-Validation)")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Unique Training Samples", metrics["dataset_samples"])
        k2.metric(f"{metrics['cv_folds']}-Fold CV Accuracy", f"{metrics['cv_accuracy'] * 100:.1f}%")
        k3.metric("Macro F1 Score", f"{metrics['cv_macro_f1'] * 100:.1f}%")
        k4.metric("TF-IDF Features", f"{metrics['feature_count']:,}")

        per_class = metrics.get("per_class_metrics", {})
        if per_class:
            body_rows = ""
            for cls, vals in per_class.items():
                meta = EMOTION_METADATA.get(cls, EMOTION_METADATA["neutral"])
                body_rows += (
                    "<tr>"
                    f'<td style="font-weight:700; color:var(--text-primary);">{meta["emoji"]} {html.escape(cls.title())}</td>'
                    f'<td>{vals["precision"] * 100:.1f}%</td>'
                    f'<td>{vals["recall"] * 100:.1f}%</td>'
                    f'<td style="font-weight:700; color:var(--text-primary);">{vals["f1"] * 100:.1f}%</td>'
                    f'<td>{vals["support"]}</td>'
                    "</tr>"
                )
            st.markdown(
                f"""
                <div class="metrics-table-wrap">
                    <table class="metrics-table">
                        <thead>
                            <tr>
                                <th>Emotion</th>
                                <th>Precision</th>
                                <th>Recall</th>
                                <th>F1 Score</th>
                                <th>Samples</th>
                            </tr>
                        </thead>
                        <tbody>
                            {body_rows}
                        </tbody>
                    </table>
                </div>
                """,
                unsafe_allow_html=True,
            )


def main() -> None:
    """Application entrypoint."""
    init_session_state()
    inject_global_styles(st.session_state.theme_mode)

    try:
        predictor = get_predictor()
    except FileNotFoundError:
        st.error(
            "Model artifacts (`model.pk1`, `vectorizer.pk1`, `label_encoder.pk1`) were not found. "
            "Please run `python train_model.py` first."
        )
        st.stop()

    metrics = load_model_metrics(BASE_DIR)
    active_page = render_sidebar(metrics)

    if active_page == "Home":
        render_home_page()
    elif active_page == "Emotion Analyzer":
        render_analyzer_page(predictor)
    elif active_page == "History & Insights":
        render_history_page()
    else:
        render_about_page(metrics)


if __name__ == "__main__":
    main()
