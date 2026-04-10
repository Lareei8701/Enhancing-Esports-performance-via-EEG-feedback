from __future__ import annotations

import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from player_analysis import analyze_player, get_available_players, load_focus_artifact, load_focus_dataframe


RESULTS_JSON_PATH = Path("model_output_comparison/model_comparison.json")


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
