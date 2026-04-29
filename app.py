from __future__ import annotations

import base64
import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from player_analysis import analyze_player, get_available_players, load_focus_artifact, load_focus_dataframe


RESULTS_JSON_PATH = Path("model_output_comparison/model_comparison.json")

# Logo embedded as base64
LOGO_B64: str = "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"


st.set_page_config(
    page_title="Player Focus Dashboard",
    page_icon=":bar_chart:",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg-main: #07111f;
            --bg-panel: rgba(9, 18, 34, 0.84);
            --bg-card: rgba(12, 22, 40, 0.92);
            --bg-card-soft: rgba(15, 28, 48, 0.70);
            --border: rgba(148, 163, 184, 0.14);
            --border-strong: rgba(148, 163, 184, 0.20);
            --text-main: #f8fafc;
            --text-soft: #cbd5e1;
            --text-muted: #8da2bf;
            --accent: #5ab2ff;
            --accent-soft: rgba(90, 178, 255, 0.16);
            --accent-2: #7c9cff;
            --success: #36c98d;
            --warning: #f5bf5a;
            --danger: #eb6b73;
            --shadow: 0 24px 60px rgba(0, 0, 0, 0.28);
            --radius-xl: 26px;
            --radius-lg: 20px;
            --radius-md: 16px;
            --radius-sm: 12px;
        }
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(90, 178, 255, 0.10), transparent 28%),
                radial-gradient(circle at top right, rgba(124, 156, 255, 0.08), transparent 26%),
                linear-gradient(180deg, #07111f 0%, #0a1425 46%, #08101d 100%);
            color: var(--text-main);
        }
        .block-container {
            max-width: 1320px;
            padding-top: 1.9rem;
            padding-bottom: 2.8rem;
        }
        .app-shell {
            display: flex;
            flex-direction: column;
            gap: 1.85rem;
        }
        .first-screen {
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #081120 0%, #0a1423 100%);
            border-right: 1px solid var(--border);
        }
        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1.35rem;
        }
        [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
            color: var(--text-main);
            letter-spacing: 0.01em;
        }
        [data-testid="stSidebar"] .stSelectbox label,
        [data-testid="stSidebar"] .stButton label {
            color: var(--text-soft);
        }
        [data-testid="stSidebar"] .stSelectbox > div > div {
            background: rgba(11, 20, 37, 0.92);
            border: 1px solid var(--border-strong);
            border-radius: 14px;
        }
        [data-testid="stSidebar"] .stButton > button {
            background: linear-gradient(135deg, #54aaf6 0%, #6f8ef7 100%);
            color: white;
            border: none;
            border-radius: 14px;
            font-weight: 700;
            min-height: 2.9rem;
            box-shadow: 0 12px 28px rgba(90, 178, 255, 0.22);
        }
        [data-testid="stSidebar"] .stButton > button:hover {
            filter: brightness(1.04);
        }
        .dashboard-hero {
            position: relative;
            overflow: hidden;
            padding: 2.15rem 2.3rem 2rem 2.3rem;
            border-radius: var(--radius-xl);
            background:
                linear-gradient(135deg, rgba(18, 35, 64, 0.94), rgba(10, 19, 34, 0.92)),
                linear-gradient(135deg, rgba(90,178,255,0.18), rgba(124,156,255,0.08));
            border: 1px solid var(--border-strong);
            box-shadow: 0 14px 30px rgba(0, 0, 0, 0.16);
        }
        .hero-center {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
        }
        .dashboard-hero::after {
            content: "";
            position: absolute;
            top: -80px;
            right: -40px;
            width: 240px;
            height: 240px;
            border-radius: 999px;
            background: radial-gradient(circle, rgba(90,178,255,0.20), transparent 68%);
            pointer-events: none;
        }
        .hero-eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.8rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #cde6ff;
            background: rgba(90, 178, 255, 0.10);
            border: 1px solid rgba(90, 178, 255, 0.18);
            padding: 0.45rem 0.75rem;
            border-radius: 999px;
            margin-bottom: 0.95rem;
            width: fit-content;
        }
        .hero-title {
            font-size: 2.55rem;
            line-height: 1.1;
            font-weight: 800;
            color: var(--text-main);
            margin-bottom: 0.75rem;
            letter-spacing: -0.03em;
            max-width: 900px;
        }
        .hero-main-subtitle {
            font-size: 1rem;
            line-height: 1.55;
            color: #d4e4f7;
            margin-bottom: 1rem;
            max-width: 720px;
        }
        .hero-subtitle {
            font-size: 0.96rem;
            line-height: 1.65;
            color: #d8e5f5;
            max-width: 760px;
        }
        .hero-chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.6rem;
            margin-top: 1.15rem;
            justify-content: center;
        }
        .hero-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.56rem 0.8rem;
            border-radius: 14px;
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(148,163,184,0.14);
            color: var(--text-soft);
            font-size: 0.86rem;
        }
        .layout-section {
            background: linear-gradient(180deg, rgba(12, 21, 39, 0.88), rgba(9, 17, 31, 0.82));
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 1.3rem 1.35rem;
            box-shadow: 0 10px 22px rgba(0, 0, 0, 0.11);
        }
        .dashboard-card {
            background: linear-gradient(180deg, rgba(14, 25, 44, 0.96), rgba(10, 18, 34, 0.92));
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 1.25rem 1.25rem 1.2rem 1.25rem;
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.10);
            min-height: 142px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .metric-label {
            color: var(--text-muted);
            font-size: 0.84rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 0.55rem;
        }
        .metric-value {
            color: var(--text-main);
            font-size: 2rem;
            font-weight: 800;
            line-height: 1.03;
            letter-spacing: -0.03em;
        }
        .metric-sub {
            color: var(--text-soft);
            font-size: 0.88rem;
            margin-top: 0.6rem;
            line-height: 1.45;
        }
        .section-card {
            background: linear-gradient(180deg, rgba(12, 21, 39, 0.92), rgba(9, 17, 31, 0.84));
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 1.35rem 1.35rem 1.2rem 1.35rem;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.14);
        }
        .section-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--text-main);
            margin-bottom: 0.25rem;
            letter-spacing: -0.01em;
        }
        .section-caption {
            font-size: 0.93rem;
            color: var(--text-soft);
            line-height: 1.55;
        }
        .status-box {
            position: relative;
            overflow: hidden;
            border-radius: 24px;
            padding: 1.55rem 1.6rem;
            border: 1px solid rgba(255,255,255,0.10);
            min-height: 198px;
            box-shadow: 0 14px 32px rgba(0, 0, 0, 0.16);
        }
        .status-focused {
            background: linear-gradient(135deg, rgba(12, 60, 49, 0.95), rgba(7, 42, 34, 0.88));
        }
        .status-moderate {
            background: linear-gradient(135deg, rgba(72, 49, 10, 0.94), rgba(49, 34, 8, 0.88));
        }
        .status-not-focused {
            background: linear-gradient(135deg, rgba(70, 23, 29, 0.94), rgba(48, 16, 22, 0.88));
        }
        .status-focused::after,
        .status-moderate::after,
        .status-not-focused::after {
            content: "";
            position: absolute;
            right: -26px;
            top: -26px;
            width: 130px;
            height: 130px;
            border-radius: 999px;
            opacity: 0.35;
        }
        .status-focused::after {
            background: radial-gradient(circle, rgba(54,201,141,0.55), transparent 68%);
        }
        .status-moderate::after {
            background: radial-gradient(circle, rgba(245,191,90,0.55), transparent 68%);
        }
        .status-not-focused::after {
            background: radial-gradient(circle, rgba(235,107,115,0.50), transparent 68%);
        }
        .status-title {
            font-size: 0.82rem;
            color: rgba(226, 232, 240, 0.88);
            text-transform: uppercase;
            letter-spacing: 0.12em;
            margin-bottom: 0.55rem;
        }
        .status-value {
            font-size: 2.2rem;
            font-weight: 800;
            color: white;
            margin-bottom: 0.35rem;
            letter-spacing: -0.03em;
        }
        .status-sub {
            color: #e2e8f0;
            font-size: 1rem;
            line-height: 1.55;
            max-width: 560px;
        }
        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.5rem 0.78rem;
            border-radius: 999px;
            background: rgba(255,255,255,0.08);
            color: white;
            font-size: 0.88rem;
            margin-top: 0.95rem;
            border: 1px solid rgba(255,255,255,0.08);
        }
        .insight-box {
            background: linear-gradient(180deg, rgba(14, 23, 40, 0.96), rgba(11, 19, 34, 0.92));
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 1.3rem 1.3rem 1.15rem 1.3rem;
            min-height: 198px;
            box-shadow: 0 12px 24px rgba(0, 0, 0, 0.12);
            margin-bottom: 1rem;
        }
        .insight-label {
            color: var(--text-muted);
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            margin-bottom: 0.6rem;
        }
        .insight-value {
            color: var(--text-main);
            font-size: 2.2rem;
            font-weight: 800;
            letter-spacing: -0.04em;
            margin-bottom: 0.45rem;
        }
        .insight-copy {
            color: var(--text-soft);
            font-size: 0.94rem;
            line-height: 1.55;
        }
        .recommendation-item {
            background: linear-gradient(180deg, rgba(16, 29, 48, 0.92), rgba(11, 21, 37, 0.88));
            border: 1px solid rgba(148,163,184,0.14);
            border-radius: 15px;
            padding: 1rem 1.05rem;
            margin-bottom: 0.9rem;
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.02);
        }
        .recommendation-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--text-main);
            margin-bottom: 0.8rem;
        }
        .control-card {
            min-height: 164px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .status-grid-card {
            min-height: 100%;
        }
        .stack-gap {
            display: flex;
            flex-direction: column;
            gap: 0.95rem;
        }
        .row-spacer {
            height: 0.45rem;
        }
        .metrics-row {
            display: flex;
            flex-direction: column;
            gap: 0.9rem;
        }
        .top-row-gap {
            margin-top: 0.25rem;
        }
        .sidebar-card {
            background: rgba(255,255,255,0.03);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 1rem 1rem 0.9rem 1rem;
            margin-bottom: 1rem;
        }
        .sidebar-eyebrow {
            color: #9fcfff;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            font-size: 0.78rem;
            font-weight: 700;
            margin-bottom: 0.45rem;
        }
        .sidebar-copy {
            color: var(--text-soft);
            font-size: 0.92rem;
            line-height: 1.55;
        }
        div[data-testid="stDataFrame"] {
            background: rgba(9, 17, 31, 0.72);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 0.45rem;
        }
        div[data-testid="stProgressBar"] > div > div {
            background: linear-gradient(90deg, #5ab2ff 0%, #7c9cff 100%);
        }
        div[data-testid="column"] > div {
            height: 100%;
        }
        div[data-testid="stMetric"] {
            background: transparent;
            border: none;
            padding: 0;
        }
        div[data-testid="stMetricValue"] {
            color: var(--text-main);
        }
        div[data-testid="stMetricLabel"] {
            color: var(--text-soft);
        }
        [data-testid="stMarkdownContainer"] p {
            color: inherit;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource
def get_model_artifact() -> dict:
    return load_focus_artifact()


@st.cache_data(show_spinner=False)
def get_focus_dataframe() -> pd.DataFrame:
    return load_focus_dataframe(get_model_artifact())


@st.cache_data(show_spinner=False)
def get_model_context() -> dict:
    if not RESULTS_JSON_PATH.exists():
        return {}
    with open(RESULTS_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def render_metric_card(label: str, value: str, subtext: str) -> None:
    st.markdown(
        f"""
        <div class="dashboard-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, caption: str) -> None:
    st.markdown(
        f"""
        <div style="margin-bottom: 0.9rem;">
            <div class="section-title">{title}</div>
            <div class="section-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_panel(status: str, readiness_label: str, focus_ratio: float) -> None:
    status_class = {
        "Focused": "status-focused",
        "Moderate": "status-moderate",
        "Not Focused": "status-not-focused",
    }[status]

    st.markdown(
        f"""
        <div class="status-box {status_class}">
            <div class="status-title">Final Player Status</div>
            <div class="status-value">{status}</div>
            <div class="status-sub">{readiness_label} based on a focus ratio of {focus_ratio:.1%}</div>
            <div class="status-pill">Decision signal derived from model predictions</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_recommendations(recommendations: list[str]) -> None:
    st.markdown('<div class="recommendation-title">Coach Insights</div>', unsafe_allow_html=True)
    for recommendation in recommendations:
        st.markdown(
            f'<div class="recommendation-item">{recommendation}</div>',
            unsafe_allow_html=True,
        )


def render_overview_header(model_context: dict) -> None:
    preferred_model = (
        model_context.get("Focus", {}).get("preferred_deployment_model", "XGBoost")
        if model_context
        else "XGBoost"
    )
    st.markdown(
        f"""
        <div class="dashboard-hero">
            <div class="hero-center">
                <div class="hero-eyebrow">
                    EEG Performance Intelligence
                </div>
                <div class="hero-title">
                    Enhancing Esports Performance via EEG Feedback
                </div>
                <div class="hero-main-subtitle">
                    EEG-based player focus analysis and decision support
                </div>
                <div class="hero-subtitle">
                    Analyze a single player using the saved focus model, view real prediction outcomes,
                    and translate them into practical coaching guidance for training and competitive readiness.
                </div>
                <div class="hero-chip-row">
                    <div class="hero-chip">Saved deployment model: <strong>{preferred_model}</strong></div>
                    <div class="hero-chip">Real EEG dataset</div>
                    <div class="hero-chip">Coaching-oriented output</div>
                </div>
                <div style="margin-top: 1.4rem;">
                    <img src="data:image/jpeg;base64,{LOGO_B64}" style="height: 240px; width: auto; mix-blend-mode: lighten;" alt="EEG Esports Logo"/>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_control_panel(selected_player: str, preferred_model: str) -> None:
    st.markdown(
        f"""
        <div class="layout-section control-card">
            <div>
                <div class="section-title">Current Selection</div>
                <div class="section-caption">
                    Player <strong>{selected_player}</strong> is ready for analysis with the saved
                    deployment artifact. The dashboard remains inference-only and preserves the existing ML workflow.
                </div>
            </div>
            <div class="hero-chip-row" style="margin-top: 1rem;">
                <div class="hero-chip">Preferred model: <strong>{preferred_model}</strong></div>
                <div class="hero-chip">Dataset-driven player list</div>
                <div class="hero-chip">Real-time UI summary</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_logic_panel() -> None:
    st.markdown(
        """
        <div class="layout-section control-card">
            <div>
                <div class="section-title">Status Logic</div>
                <div class="section-caption">
                    Final player status is computed from the ratio of focused predictions generated by the saved model.
                </div>
            </div>
            <div class="stack-gap">
                <div class="hero-chip">Focused: 60%+</div>
                <div class="hero-chip">Moderate: 45%-59%</div>
                <div class="hero-chip">Not Focused: below 45%</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_top_gap(height_px: int = 28) -> None:
    st.markdown(f'<div style="margin-top: {height_px}px;"></div>', unsafe_allow_html=True)


def render_row_gap() -> None:
    st.markdown('<div style="margin-top: 30px;"></div>', unsafe_allow_html=True)


def render_empty_state() -> None:
    st.markdown(
        """
        <div class="section-card">
            <div class="section-title">Run Player Analysis</div>
            <p style="color: #cbd5e1; margin-bottom: 0.55rem;">
                Select a player and click <strong>Analyze Player</strong> to load the real EEG samples,
                run the saved focus model, and generate an interpretable status with supporting charts.
            </p>
            <p style="color: #8da2bf; margin-bottom: 0;">
                The layout is ready for analysis and will populate with player-level KPIs, trend visuals,
                and coach insights after you run a prediction.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _build_counts_chart(prediction_counts: pd.DataFrame) -> alt.Chart:
    chart_df = prediction_counts.reset_index().rename(columns={"index": "Prediction"})
    chart_df["color"] = ["#36c98d", "#eb6b73"]
    return (
        alt.Chart(chart_df)
        .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, size=70)
        .encode(
            x=alt.X("Prediction:N", axis=alt.Axis(labelColor="#cbd5e1", title=None)),
            y=alt.Y("Count:Q", axis=alt.Axis(gridColor="rgba(148,163,184,0.12)", labelColor="#cbd5e1", title=None)),
            color=alt.Color("color:N", scale=None, legend=None),
            tooltip=["Prediction", "Count"],
        )
        .properties(height=280)
        .configure_view(strokeOpacity=0)
        .configure(background="transparent")
    )


def _build_trace_chart(prediction_trace: pd.DataFrame) -> alt.Chart:
    if "focus_probability" in prediction_trace.columns:
        y_field = "focus_probability"
        y_title = "Focus probability"
        color = "#5ab2ff"
    else:
        y_field = "predicted_label"
        y_title = "Predicted label"
        color = "#7c9cff"

    return (
        alt.Chart(prediction_trace)
        .mark_line(color=color, interpolate="monotone", strokeWidth=2.4)
        .encode(
            x=alt.X("sample_index:Q", axis=alt.Axis(labelColor="#cbd5e1", title="Sample index")),
            y=alt.Y(
                f"{y_field}:Q",
                axis=alt.Axis(gridColor="rgba(148,163,184,0.12)", labelColor="#cbd5e1", title=y_title),
                scale=alt.Scale(domain=[0, 1]),
            ),
            tooltip=["session_id", "sample_index", alt.Tooltip(f"{y_field}:Q", format=".3f")],
        )
        .properties(height=280)
        .configure_view(strokeOpacity=0)
        .configure(background="transparent")
    )


def _render_sidebar(player_ids: list[str]) -> tuple[str, bool]:
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-card">
                <div class="sidebar-eyebrow">Controls</div>
                <div class="sidebar-copy">
                    Select a player from the real dataset, then run the saved focus model to generate a
                    decision-ready analysis.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        selected_player = st.selectbox("Player", options=player_ids, index=0)
        analyze_clicked = st.button("Analyze Player", type="primary", use_container_width=True)
        st.markdown(
            """
            <div class="sidebar-card">
                <div class="sidebar-eyebrow">Status thresholds</div>
                <div class="sidebar-copy">
                    Focused: 60%+ predicted focused samples<br/>
                    Moderate: 45%-59%<br/>
                    Not Focused: below 45%
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return selected_player, analyze_clicked


def main() -> None:
    inject_styles()
    st.markdown('<div class="app-shell">', unsafe_allow_html=True)

    model_context = get_model_context()
    st.markdown('<div class="first-screen">', unsafe_allow_html=True)
    render_overview_header(model_context)

    try:
        artifact = get_model_artifact()
        focus_df = get_focus_dataframe()
    except Exception as exc:  # pragma: no cover - dashboard runtime path
        st.error(f"Failed to load model or dataset: {exc}")
        st.stop()

    player_ids = get_available_players(focus_df)
    if not player_ids:
        st.error("No players were found in the processed EEG dataset.")
        st.stop()

    selected_player, analyze_clicked = _render_sidebar(player_ids)

    preferred_model = model_context.get("Focus", {}).get("preferred_deployment_model", "XGBoost")

    render_top_gap(28)
    top_left, top_right = st.columns(2, gap="large")
    with top_left:
        render_control_panel(selected_player, preferred_model)
    with top_right:
        render_logic_panel()

    if analyze_clicked:
        st.session_state["analysis"] = analyze_player(
            player_id=selected_player,
            df=focus_df,
            artifact=artifact,
        )
        st.session_state["selected_player"] = selected_player

    if "analysis" not in st.session_state:
        render_empty_state()
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        return

    analysis = st.session_state["analysis"]

    render_top_gap(30)
    metric_cols = st.columns(5, gap="medium")
    with metric_cols[0]:
        render_metric_card("Player ID", analysis.player_id, f"{analysis.n_sessions} session(s)")
    with metric_cols[1]:
        render_metric_card("Samples", f"{analysis.n_samples:,}", "EEG windows analyzed")
    with metric_cols[2]:
        accuracy_text = f"{analysis.accuracy:.1%}" if analysis.accuracy is not None else "N/A"
        render_metric_card("Accuracy", accuracy_text, "Compared against thresholded focus labels")
    with metric_cols[3]:
        render_metric_card("Focus Ratio", f"{analysis.focus_ratio:.1%}", "Predicted focused samples")
    with metric_cols[4]:
        confidence_text = (
            f"{analysis.mean_confidence:.1%}" if analysis.mean_confidence is not None else "N/A"
        )
        render_metric_card("Mean Confidence", confidence_text, "Average confidence of predictions")
    st.markdown("</div>", unsafe_allow_html=True)

    render_row_gap()
    status_col, ratio_col = st.columns(2, gap="large")
    with status_col:
        st.markdown('<div class="layout-section status-grid-card">', unsafe_allow_html=True)
        render_status_panel(analysis.final_status, analysis.readiness_label, analysis.focus_ratio)
        st.markdown("</div>", unsafe_allow_html=True)
    with ratio_col:
        st.markdown('<div class="layout-section status-grid-card">', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="insight-box">
                <div class="insight-label">Focus ratio</div>
                <div class="insight-value">{analysis.focus_ratio:.1%}</div>
                <div class="insight-copy">
                    A higher ratio means more of this player's EEG samples were classified as focused
                    by the saved deployment model.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(int(round(analysis.focus_ratio * 100)))
        count_cols = st.columns(2, gap="medium")
        with count_cols[0]:
            render_metric_card("Focused", f"{analysis.focused_count:,}", "Predicted focused samples")
        with count_cols[1]:
            render_metric_card("Not Focused", f"{analysis.not_focused_count:,}", "Predicted not-focused samples")
        st.markdown("</div>", unsafe_allow_html=True)

    render_row_gap()
    charts_left, charts_right = st.columns(2, gap="large")
    with charts_left:
        st.markdown('<div class="layout-section">', unsafe_allow_html=True)
        render_section_header(
            "Prediction Breakdown",
            "Distribution of focused vs not-focused predictions for the selected player.",
        )
        st.altair_chart(_build_counts_chart(analysis.prediction_counts), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with charts_right:
        st.markdown('<div class="layout-section">', unsafe_allow_html=True)
        render_section_header(
            "Prediction Trace",
            "Sample-by-sample view of the model output across the player's EEG windows.",
        )
        st.altair_chart(_build_trace_chart(analysis.prediction_trace), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    render_row_gap()
    coach_col, table_col = st.columns(2, gap="large")
    with coach_col:
        st.markdown('<div class="layout-section">', unsafe_allow_html=True)
        render_recommendations(analysis.recommendations)
        st.markdown("</div>", unsafe_allow_html=True)

    with table_col:
        st.markdown('<div class="layout-section">', unsafe_allow_html=True)
        render_section_header(
            "Session-Level Breakdown",
            "Performance summary by session for the selected player.",
        )
        st.dataframe(
            analysis.session_breakdown.style.format(
                {
                    "focus_ratio": "{:.1%}",
                    "mean_focus_probability": "{:.3f}",
                    "mean_confidence": "{:.3f}",
                    "accuracy": "{:.1%}",
                },
                na_rep="N/A",
            ),
            use_container_width=True,
            hide_index=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    render_row_gap()
    footer_left, footer_right = st.columns(2, gap="large")
    with footer_left:
        st.markdown(
            """
            <div class="layout-section">
                <div class="section-title">Decision Context</div>
                <div class="section-caption">
                    This dashboard translates EEG focus classification into a practical coaching signal.
                    It is intended for performance monitoring and should not be interpreted as a medical diagnosis.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with footer_right:
        mean_prob_text = (
            f"{analysis.mean_focus_probability:.3f}"
            if analysis.mean_focus_probability is not None
            else "N/A"
        )
        st.markdown(
            f"""
            <div class="layout-section">
                <div class="section-title">Model Signal Summary</div>
                <div class="section-caption">
                    Mean predicted focus probability: <strong>{mean_prob_text}</strong><br/>
                    Status thresholds are applied on the focused prediction ratio, preserving the current ML logic.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()