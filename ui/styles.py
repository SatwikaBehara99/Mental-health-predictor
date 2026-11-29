"""Centralized Light, Dark, and System Default design system for Streamlit."""

from __future__ import annotations

import streamlit as st

LIGHT_TOKENS: dict[str, str] = {
    "--bg-canvas": "#F8FAFC",
    "--bg-sidebar": "#FFFFFF",
    "--bg-surface": "#FFFFFF",
    "--bg-subtle": "#F1F5F9",
    "--header-bg": "rgba(248, 250, 252, 0.88)",
    "--text-primary": "#0F172A",
    "--text-secondary": "#475569",
    "--text-muted": "#64748B",
    "--border-subtle": "#E2E8F0",
    "--border-strong": "#CBD5E1",
    "--accent-primary": "#6366F1",
    "--accent-hover": "#4F46E5",
    "--accent-text": "#4F46E5",
    "--accent-soft": "rgba(99, 102, 241, 0.09)",
    "--accent-border": "rgba(99, 102, 241, 0.28)",
    "--hero-bg": "linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%)",
    "--canvas-glow-1": "rgba(99, 102, 241, 0.04)",
    "--canvas-glow-2": "rgba(15, 23, 42, 0.02)",
    "--badge-bg": "#EEF2FF",
    "--badge-fg": "#4338CA",
    "--badge-border": "#C7D2FE",
    "--disclaimer-bg": "#FFFBEB",
    "--disclaimer-border": "#FDE68A",
    "--disclaimer-accent": "#D97706",
    "--disclaimer-text": "#78350F",
    "--rel-high-fg": "#065F46",
    "--rel-high-bg": "#ECFDF5",
    "--rel-high-border": "#A7F3D0",
    "--rel-mod-fg": "#1E40AF",
    "--rel-mod-bg": "#EFF6FF",
    "--rel-mod-border": "#BFDBFE",
    "--rel-amb-fg": "#92400E",
    "--rel-amb-bg": "#FFFBEB",
    "--rel-amb-border": "#FDE68A",
    "--rel-low-fg": "#475569",
    "--rel-low-bg": "#F1F5F9",
    "--rel-low-border": "#CBD5E1",
    "--toolbar-icon-filter": "brightness(0) invert(0.24)",
    "--toolbar-icon-filter-hover": "brightness(0) invert(0.06)",
    "--card-highlight": "inset 0 1px 0 rgba(255, 255, 255, 0.8)",
    "--shadow-sm": "0 1px 2px rgba(15, 23, 42, 0.04), 0 1px 3px rgba(15, 23, 42, 0.03)",
    "--shadow-md": "0 1px 3px rgba(15, 23, 42, 0.04), 0 8px 24px rgba(15, 23, 42, 0.05)",
    "--color-scheme": "light",
}

DARK_TOKENS: dict[str, str] = {
    "--bg-canvas": "#0B1120",
    "--bg-sidebar": "#111827",
    "--bg-surface": "#172033",
    "--bg-subtle": "#1E293B",
    "--header-bg": "rgba(11, 17, 32, 0.88)",
    "--text-primary": "#F8FAFC",
    "--text-secondary": "#CBD5E1",
    "--text-muted": "#94A3B8",
    "--border-subtle": "#334155",
    "--border-strong": "#475569",
    "--accent-primary": "#818CF8",
    "--accent-hover": "#6366F1",
    "--accent-text": "#A5B4FC",
    "--accent-soft": "rgba(129, 140, 248, 0.15)",
    "--accent-border": "rgba(129, 140, 248, 0.35)",
    "--hero-bg": "linear-gradient(160deg, #172033 0%, #131B2E 60%, #111827 100%)",
    "--canvas-glow-1": "rgba(129, 140, 248, 0.09)",
    "--canvas-glow-2": "rgba(56, 189, 248, 0.05)",
    "--badge-bg": "rgba(129, 140, 248, 0.16)",
    "--badge-fg": "#C7D2FE",
    "--badge-border": "rgba(129, 140, 248, 0.35)",
    "--disclaimer-bg": "rgba(245, 158, 11, 0.12)",
    "--disclaimer-border": "rgba(245, 158, 11, 0.32)",
    "--disclaimer-accent": "#FBBF24",
    "--disclaimer-text": "#FDE68A",
    "--rel-high-fg": "#6EE7B7",
    "--rel-high-bg": "rgba(16, 185, 129, 0.15)",
    "--rel-high-border": "rgba(16, 185, 129, 0.36)",
    "--rel-mod-fg": "#93C5FD",
    "--rel-mod-bg": "rgba(59, 130, 246, 0.15)",
    "--rel-mod-border": "rgba(59, 130, 246, 0.36)",
    "--rel-amb-fg": "#FCD34D",
    "--rel-amb-bg": "rgba(245, 158, 11, 0.15)",
    "--rel-amb-border": "rgba(245, 158, 11, 0.36)",
    "--rel-low-fg": "#CBD5E1",
    "--rel-low-bg": "#1E293B",
    "--rel-low-border": "#475569",
    "--toolbar-icon-filter": "brightness(0) invert(0.9)",
    "--toolbar-icon-filter-hover": "brightness(0) invert(1)",
    "--card-highlight": "inset 0 1px 0 rgba(255, 255, 255, 0.04)",
    "--shadow-sm": "0 1px 2px rgba(0, 0, 0, 0.3)",
    "--shadow-md": "0 10px 28px rgba(0, 0, 0, 0.42)",
    "--color-scheme": "dark",
}

SHARED_COMPONENT_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root, .stApp {
    color-scheme: var(--color-scheme);
    --background-color: var(--bg-canvas);
    --secondary-background-color: var(--bg-sidebar);
    --text-color: var(--text-primary);
    --primary-color: var(--accent-primary);
}

/* Application Canvas */
.stApp,
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at 14% 4%, var(--canvas-glow-1) 0%, transparent 40%),
        radial-gradient(circle at 86% 10%, var(--canvas-glow-2) 0%, transparent 36%),
        var(--bg-canvas);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--text-primary);
}

/* Top Header & Streamlit Toolbar (Share, GitHub, Deploy, Main Menu, Sidebar Expand) */
header[data-testid="stHeader"] {
    background: var(--header-bg);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border-subtle);
    color: var(--text-primary);
}

[data-testid="stToolbar"],
[data-testid="stToolbarActions"] {
    color: var(--text-secondary);
}

header[data-testid="stHeader"] button,
[data-testid="stToolbar"] button,
[data-testid="stBaseButton-header"],
[data-testid="stBaseButton-headerNoPadding"],
[data-testid="stMainMenuButton"],
[data-testid="stExpandSidebarButton"] {
    color: var(--text-secondary);
    background-color: transparent;
    border-radius: 8px;
    transition: background-color 0.15s ease, color 0.15s ease;
}

header[data-testid="stHeader"] button:hover,
[data-testid="stToolbar"] button:hover,
[data-testid="stBaseButton-header"]:hover,
[data-testid="stBaseButton-headerNoPadding"]:hover,
[data-testid="stMainMenuButton"]:hover,
[data-testid="stExpandSidebarButton"]:hover {
    background-color: var(--bg-subtle);
    color: var(--text-primary);
}

header[data-testid="stHeader"] button span,
[data-testid="stToolbarActionButtonLabel"],
[data-testid="stAppDeployButton"] span {
    color: inherit;
    font-weight: 600;
}

header[data-testid="stHeader"] svg,
[data-testid="stToolbar"] svg,
[data-testid="stMainMenuButton"] svg,
[data-testid="stExpandSidebarButton"] svg {
    color: inherit;
}

header[data-testid="stHeader"] svg:not([fill="none"]),
[data-testid="stToolbar"] svg:not([fill="none"]),
[data-testid="stMainMenuButton"] svg:not([fill="none"]),
[data-testid="stExpandSidebarButton"] svg:not([fill="none"]) {
    fill: currentColor;
}

/* Streamlit Cloud / Host Toolbar Image Icons (div with background: url(...)) */
[data-testid="stToolbarActionButtonIcon"] {
    filter: var(--toolbar-icon-filter);
    transition: filter 0.15s ease;
}

[data-testid="stToolbarActionButton"] button:hover [data-testid="stToolbarActionButtonIcon"] {
    filter: var(--toolbar-icon-filter-hover);
}

/* Streamlit Main Menu Popover */
[data-testid="stMainMenuPopover"],
[data-testid="stMainMenuList"] {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    color: var(--text-primary);
    box-shadow: var(--shadow-md);
}

[data-testid="stMainMenuItemLabel"] {
    color: var(--text-primary);
}

[data-testid="stMainMenuDivider"] {
    border-color: var(--border-subtle);
}

.block-container {
    max-width: 1120px;
    padding-top: 3.75rem;
    padding-bottom: 3.5rem;
}

/* Typography Hierarchy */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3,
.stMarkdown h4,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
.hero-title {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--text-primary);
    letter-spacing: -0.025em;
}

.stApp h1, .stMarkdown h1, [data-testid="stMarkdownContainer"] h1 {
    font-size: 2.2rem;
    font-weight: 800;
    line-height: 1.18;
    margin-bottom: 0.6rem;
}

.stApp h2, .stMarkdown h2, [data-testid="stMarkdownContainer"] h2 {
    font-size: 1.65rem;
    font-weight: 700;
    line-height: 1.25;
    margin-bottom: 0.45rem;
}

.stApp h3, .stMarkdown h3, [data-testid="stMarkdownContainer"] h3 {
    font-size: 1.2rem;
    font-weight: 700;
    line-height: 1.32;
    margin-top: 1.25rem;
    margin-bottom: 0.55rem;
}

.stApp h4, .stMarkdown h4, [data-testid="stMarkdownContainer"] h4 {
    font-size: 1.04rem;
    font-weight: 700;
    line-height: 1.35;
}

.stMarkdown p,
.stMarkdown li,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stText"] {
    color: var(--text-secondary);
    font-size: 0.96rem;
    line-height: 1.62;
}

.stMarkdown strong,
.stMarkdown b,
[data-testid="stMarkdownContainer"] strong {
    color: var(--text-primary);
    font-weight: 600;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p,
.stCaption {
    color: var(--text-muted);
    font-size: 0.84rem;
    line-height: 1.45;
}

label[data-testid="stWidgetLabel"],
label[data-testid="stWidgetLabel"] p {
    color: var(--text-primary);
    font-weight: 600;
    font-size: 0.9rem;
}

hr,
[data-testid="stDivider"] {
    border-color: var(--border-subtle);
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar);
    border-right: 1px solid var(--border-subtle);
    color: var(--text-primary);
}

section[data-testid="stSidebar"] > div:first-child {
    background-color: var(--bg-sidebar);
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] h4,
section[data-testid="stSidebar"] h5 {
    color: var(--text-primary);
    font-weight: 700;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: var(--text-secondary);
}

[data-testid="stSidebarCollapseButton"] button,
[data-testid="collapsedControl"] button {
    color: var(--text-secondary);
    border-radius: 8px;
}

[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="collapsedControl"] button:hover {
    background-color: var(--bg-subtle);
    color: var(--text-primary);
}

[data-testid="stSidebarCollapseButton"] svg,
[data-testid="collapsedControl"] svg,
section[data-testid="stSidebar"] svg {
    color: var(--text-secondary);
}

[data-testid="stSidebarCollapseButton"] svg:not([fill="none"]),
[data-testid="collapsedControl"] svg:not([fill="none"]),
section[data-testid="stSidebar"] svg:not([fill="none"]) {
    fill: currentColor;
}

section[data-testid="stSidebar"] .stRadio [role="radiogroup"] {
    gap: 0.3rem;
}

section[data-testid="stSidebar"] .stRadio [role="radiogroup"] label {
    display: flex;
    align-items: center;
    padding: 0.56rem 0.85rem;
    border-radius: 10px;
    border: 1px solid transparent;
    background: transparent;
    cursor: pointer;
    transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease;
}

section[data-testid="stSidebar"] .stRadio [role="radiogroup"] label p {
    color: var(--text-secondary);
    font-weight: 600;
    font-size: 0.91rem;
    margin: 0;
}

section[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:hover {
    background-color: var(--bg-subtle);
}

section[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:hover p {
    color: var(--text-primary);
}

section[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:has(input:checked) {
    background-color: var(--accent-soft);
    border-color: var(--accent-border);
}

section[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:has(input:checked) p {
    color: var(--accent-text);
    font-weight: 700;
}

/* Inputs & Selects */
.stTextArea textarea,
.stTextInput input {
    background-color: var(--bg-surface);
    color: var(--text-primary);
    border: 1.5px solid var(--border-strong);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    font-size: 0.96rem;
    line-height: 1.55;
    box-shadow: var(--shadow-sm);
    caret-color: var(--accent-primary);
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}

.stTextArea textarea::placeholder,
.stTextInput input::placeholder {
    color: var(--text-muted);
    opacity: 1;
}

.stTextArea textarea:focus,
.stTextInput input:focus {
    border-color: var(--accent-primary);
    box-shadow: 0 0 0 3px var(--accent-soft);
    outline: none;
}

[data-baseweb="base-input"],
[data-baseweb="select"] > div {
    background-color: var(--bg-surface);
    border-color: var(--border-strong);
    color: var(--text-primary);
    border-radius: 10px;
}

[data-baseweb="select"] input,
[data-baseweb="select"] span,
[data-baseweb="select"] svg {
    color: var(--text-primary);
}

[data-baseweb="tag"] {
    background-color: var(--accent-soft);
    color: var(--accent-text);
    border: 1px solid var(--accent-border);
}

[data-baseweb="popover"],
[role="listbox"] {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    color: var(--text-primary);
    box-shadow: var(--shadow-md);
}

[role="option"] {
    color: var(--text-primary);
}

[role="option"]:hover {
    background-color: var(--bg-subtle);
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.9rem;
    padding: 0.55rem 1.05rem;
    min-height: 2.5rem;
    transition: transform 0.14s ease, box-shadow 0.14s ease, background-color 0.14s ease, border-color 0.14s ease;
}

.stButton > button p,
.stDownloadButton > button p {
    color: inherit;
    font-weight: 600;
    margin: 0;
}

.stButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"] {
    background-color: #6366F1;
    border: 1px solid #4F46E5;
    color: #FFFFFF;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.12), 0 4px 12px rgba(99, 102, 241, 0.24);
}

.stButton > button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover {
    background-color: #4F46E5;
    border-color: #4338CA;
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(99, 102, 241, 0.32);
    color: #FFFFFF;
}

.stButton > button[kind="secondary"],
button[data-testid="stBaseButton-secondary"],
.stDownloadButton > button {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-strong);
    color: var(--text-primary);
    box-shadow: var(--shadow-sm);
}

.stButton > button[kind="secondary"]:hover,
button[data-testid="stBaseButton-secondary"]:hover,
.stDownloadButton > button:hover {
    background-color: var(--bg-subtle);
    border-color: var(--accent-primary);
    color: var(--text-primary);
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 0.9rem 1.05rem;
    box-shadow: var(--shadow-sm), var(--card-highlight);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: var(--text-muted);
    font-weight: 600;
    font-size: 0.8rem;
}

[data-testid="stMetricValue"] {
    color: var(--text-primary);
    font-weight: 700;
}

/* Alerts & Spinners */
[data-testid="stAlert"] > div {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-strong);
    border-radius: 12px;
    color: var(--text-primary);
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] svg,
[data-testid="stSpinner"] p {
    color: var(--text-primary);
}

/* Theme-adaptive Metrics Table */
.metrics-table-wrap {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    overflow-x: auto;
    box-shadow: var(--shadow-sm), var(--card-highlight);
    margin-top: 0.75rem;
}

.metrics-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.9rem;
}

.metrics-table th {
    background: var(--bg-subtle);
    color: var(--text-primary);
    font-weight: 700;
    text-align: left;
    padding: 0.78rem 1rem;
    border-bottom: 1px solid var(--border-subtle);
}

.metrics-table td {
    color: var(--text-secondary);
    padding: 0.72rem 1rem;
    border-bottom: 1px solid var(--border-subtle);
    font-variant-numeric: tabular-nums;
}

.metrics-table tr:last-child td {
    border-bottom: none;
}

/* Custom SaaS Cards */
.saas-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 1.4rem 1.5rem;
    box-shadow: var(--shadow-md), var(--card-highlight);
    margin-bottom: 1rem;
    animation: fadeSlideUp 0.24s ease-out;
}

.saas-card-compact {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1.15rem 1.25rem;
    box-shadow: var(--shadow-sm), var(--card-highlight);
    height: 100%;
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}

.saas-card-compact:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-md), var(--card-highlight);
    border-color: var(--border-strong);
}

.stat-tile {
    background: var(--bg-subtle);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.85rem 1rem;
}

.stat-tile-label {
    font-size: 0.76rem;
    font-weight: 600;
    color: var(--text-muted);
}

.stat-tile-value {
    font-size: 1.28rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-top: 0.18rem;
}

/* Hero Section */
.hero-wrapper {
    background: var(--hero-bg);
    border: 1px solid var(--border-subtle);
    border-radius: 18px;
    padding: 2.35rem 2.25rem;
    box-shadow: var(--shadow-md), var(--card-highlight);
    margin-bottom: 1.5rem;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: var(--badge-bg);
    color: var(--badge-fg);
    border: 1px solid var(--badge-border);
    padding: 0.28rem 0.8rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-bottom: 0.95rem;
}

.hero-title {
    font-size: 2.35rem;
    font-weight: 800;
    line-height: 1.16;
    color: var(--text-primary);
    margin: 0 0 0.85rem 0;
}

.hero-gradient-text {
    color: var(--accent-text);
}

.hero-subtitle {
    font-size: 1.03rem;
    line-height: 1.62;
    color: var(--text-secondary);
    max-width: 680px;
    margin: 0;
}

/* Pills & Chips */
.pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.28rem 0.72rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    line-height: 1.2;
}

.rel-high { color: var(--rel-high-fg); background: var(--rel-high-bg); border: 1px solid var(--rel-high-border); }
.rel-moderate { color: var(--rel-mod-fg); background: var(--rel-mod-bg); border: 1px solid var(--rel-mod-border); }
.rel-ambiguous { color: var(--rel-amb-fg); background: var(--rel-amb-bg); border: 1px solid var(--rel-amb-border); }
.rel-insufficient { color: var(--rel-low-fg); background: var(--rel-low-bg); border: 1px solid var(--rel-low-border); }

.signal-chip {
    display: inline-block;
    background: var(--bg-subtle);
    color: var(--text-primary);
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    padding: 0.26rem 0.64rem;
    font-size: 0.82rem;
    font-weight: 600;
    margin: 0.2rem 0.32rem 0.2rem 0;
}

/* Probability Progress Bars */
.prob-row {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.65rem;
}

.prob-label {
    width: 118px;
    font-size: 0.86rem;
    font-weight: 600;
    color: var(--text-secondary);
    flex-shrink: 0;
}

.prob-track {
    flex: 1;
    height: 10px;
    background: var(--bg-subtle);
    border-radius: 999px;
    overflow: hidden;
}

.prob-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.35s ease;
}

.prob-value {
    width: 54px;
    text-align: right;
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--text-primary);
    font-variant-numeric: tabular-nums;
}

/* Disclaimer Box */
.disclaimer-box {
    background: var(--disclaimer-bg);
    border: 1px solid var(--disclaimer-border);
    border-left: 4px solid var(--disclaimer-accent);
    border-radius: 12px;
    padding: 0.95rem 1.15rem;
    color: var(--disclaimer-text);
    font-size: 0.88rem;
    line-height: 1.55;
}

.disclaimer-box strong {
    color: var(--disclaimer-text);
    font-weight: 700;
}

/* Empty State */
.empty-state {
    background: var(--bg-surface);
    border: 1.5px dashed var(--border-strong);
    border-radius: 16px;
    padding: 2.6rem 1.5rem;
    text-align: center;
    color: var(--text-muted);
}

/* Sidebar Brand */
.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 0.72rem;
    padding: 0.35rem 0.2rem 1rem 0.2rem;
    border-bottom: 1px solid var(--border-subtle);
    margin-bottom: 0.9rem;
}

.sidebar-logo {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: #6366F1;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.28);
}

.sidebar-brand-title {
    font-size: 1.02rem;
    font-weight: 800;
    color: var(--text-primary);
    margin: 0;
    line-height: 1.2;
}

.sidebar-brand-sub {
    font-size: 0.76rem;
    font-weight: 500;
    color: var(--text-muted);
    margin: 0.18rem 0 0 0;
}

@keyframes fadeSlideUp {
    from {
        opacity: 0;
        transform: translateY(6px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Tablet & Mobile Responsiveness */
@media (max-width: 768px) {
    .block-container {
        padding-top: 3.4rem;
        padding-left: 0.95rem;
        padding-right: 0.95rem;
    }
    .hero-wrapper {
        padding: 1.5rem 1.25rem;
    }
    .hero-title {
        font-size: 1.7rem;
    }
    .prob-label {
        width: 96px;
        font-size: 0.8rem;
    }
}
"""


def _format_token_block(tokens: dict[str, str]) -> str:
    """Serialize a dictionary of CSS custom properties."""
    lines = [f"    {key}: {val};" for key, val in tokens.items()]
    return "\n".join(lines)


def build_theme_css(theme_mode: str = "System Default") -> str:
    """Build complete CSS for Light Mode, Dark Mode, or System Default."""
    if theme_mode == "Light Mode":
        token_css = f":root, .stApp {{\n{_format_token_block(LIGHT_TOKENS)}\n}}"
    elif theme_mode == "Dark Mode":
        token_css = f":root, .stApp {{\n{_format_token_block(DARK_TOKENS)}\n}}"
    else:
        token_css = (
            f":root, .stApp {{\n{_format_token_block(LIGHT_TOKENS)}\n    --color-scheme: light dark;\n}}\n"
            f"@media (prefers-color-scheme: dark) {{\n"
            f"  :root, .stApp {{\n{_format_token_block(DARK_TOKENS)}\n  }}\n"
            f"}}"
        )
    return f"<style>\n{token_css}\n{SHARED_COMPONENT_CSS}\n</style>"


def inject_global_styles(theme_mode: str = "System Default") -> None:
    """Inject the centralized theme CSS into the Streamlit page."""
    st.markdown(build_theme_css(theme_mode), unsafe_allow_html=True)
