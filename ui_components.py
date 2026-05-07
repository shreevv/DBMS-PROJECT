import plotly.io as pio
import streamlit as st


def configure_plotly_theme():
    pio.templates["flexflow_dark"] = pio.templates["plotly_dark"]
    pio.templates["flexflow_dark"].layout.update(
        paper_bgcolor="#0E1117",
        plot_bgcolor="#111827",
        font={"color": "#F9FAFB", "family": "Inter, Segoe UI, sans-serif"},
        title={"font": {"color": "#F9FAFB"}},
        colorway=["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4"],
        legend={"font": {"color": "#D1D5DB"}},
        xaxis={
            "gridcolor": "#273244",
            "linecolor": "#4B5563",
            "tickfont": {"color": "#D1D5DB"},
            "title": {"font": {"color": "#F9FAFB"}},
        },
        yaxis={
            "gridcolor": "#273244",
            "linecolor": "#4B5563",
            "tickfont": {"color": "#D1D5DB"},
            "title": {"font": {"color": "#F9FAFB"}},
        },
    )
    pio.templates.default = "flexflow_dark"


def apply_custom_css():
    configure_plotly_theme()
    st.markdown(
        """
        <style>
        :root {
            --ff-bg: #0E1117;
            --ff-sidebar: #111827;
            --ff-surface: #1F2937;
            --ff-surface-2: #172033;
            --ff-surface-3: #263244;
            --ff-border: #374151;
            --ff-border-strong: #4B5563;
            --ff-ink: #F9FAFB;
            --ff-muted: #D1D5DB;
            --ff-subtle: #9CA3AF;
            --ff-accent: #3B82F6;
            --ff-accent-hover: #2563EB;
            --ff-success: #10B981;
            --ff-warning: #F59E0B;
            --ff-danger: #EF4444;
            color-scheme: dark;
        }

        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"] {
            background: var(--ff-bg) !important;
            color: var(--ff-ink) !important;
        }

        [data-testid="stMain"],
        .main,
        .block-container {
            background: transparent !important;
            color: var(--ff-ink) !important;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"] > div {
            background: var(--ff-sidebar) !important;
            border-right: 1px solid var(--ff-border);
        }

        section[data-testid="stSidebar"] * {
            color: var(--ff-ink) !important;
        }

        h1, h2, h3, h4, h5, h6,
        p, li, span, label,
        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] * {
            color: var(--ff-ink);
            letter-spacing: 0;
        }

        p, li, .stCaptionContainer, small {
            color: var(--ff-muted) !important;
        }

        a {
            color: #93C5FD !important;
        }

        hr {
            border-color: var(--ff-border) !important;
        }

        div[data-testid="stMetric"] {
            background: linear-gradient(180deg, #223047 0%, var(--ff-surface) 100%);
            border: 1px solid var(--ff-border);
            border-radius: 8px;
            padding: 16px 18px;
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.22);
        }

        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricLabel"] * {
            color: var(--ff-muted) !important;
        }

        div[data-testid="stMetricValue"],
        div[data-testid="stMetricValue"] * {
            color: var(--ff-ink) !important;
            font-weight: 700;
        }

        div[data-testid="stMetricDelta"],
        div[data-testid="stMetricDelta"] * {
            color: #A7F3D0 !important;
        }

        div[data-testid="stDataFrame"],
        div[data-testid="stTable"],
        .stDataFrame,
        .stTable {
            background: var(--ff-surface) !important;
            border: 1px solid var(--ff-border);
            border-radius: 8px;
            overflow: hidden;
        }

        div[data-testid="stDataFrame"] *,
        div[data-testid="stTable"] *,
        .stDataFrame *,
        .stTable * {
            color: var(--ff-ink) !important;
        }

        .stTable table {
            background: var(--ff-surface) !important;
            color: var(--ff-ink) !important;
        }

        .stTable th {
            background: #263244 !important;
            color: var(--ff-ink) !important;
            border-color: var(--ff-border) !important;
        }

        .stTable td {
            background: var(--ff-surface) !important;
            color: var(--ff-muted) !important;
            border-color: var(--ff-border) !important;
        }

        .ff-header {
            padding: 18px 0 10px 0;
            border-bottom: 1px solid var(--ff-border);
            margin-bottom: 20px;
        }

        .ff-header h1 {
            color: var(--ff-ink) !important;
            font-weight: 750;
        }

        .ff-header p {
            color: var(--ff-muted) !important;
            margin: 4px 0 0 0;
            font-size: 1.02rem;
        }

        .ff-empty {
            border: 1px dashed var(--ff-border);
            border-radius: 8px;
            padding: 18px;
            color: var(--ff-muted);
            background: var(--ff-surface-2);
        }

        div[data-testid="stForm"],
        div[data-testid="stExpander"],
        details,
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--ff-surface-2) !important;
            border-color: var(--ff-border) !important;
            border-radius: 8px !important;
        }

        div[data-testid="stExpander"] summary,
        details summary,
        div[data-testid="stExpander"] summary * {
            color: var(--ff-ink) !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            border-bottom: 1px solid var(--ff-border);
        }

        .stTabs [data-baseweb="tab"] {
            background: var(--ff-surface-2);
            border: 1px solid var(--ff-border);
            border-bottom: none;
            border-radius: 8px 8px 0 0;
            color: var(--ff-muted) !important;
            padding: 8px 14px;
        }

        .stTabs [data-baseweb="tab"] p {
            color: var(--ff-muted) !important;
            font-weight: 600;
        }

        .stTabs [aria-selected="true"] {
            background: var(--ff-surface) !important;
            border-color: var(--ff-accent) !important;
        }

        .stTabs [aria-selected="true"] p {
            color: var(--ff-ink) !important;
        }

        input,
        textarea,
        select,
        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea,
        [data-baseweb="select"] > div,
        [data-baseweb="base-input"],
        [data-baseweb="input"],
        [data-baseweb="textarea"],
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] input {
            background-color: var(--ff-surface) !important;
            color: var(--ff-ink) !important;
            border-color: var(--ff-border-strong) !important;
        }

        input::placeholder,
        textarea::placeholder,
        [data-baseweb="input"] input::placeholder,
        [data-baseweb="textarea"] textarea::placeholder {
            color: var(--ff-subtle) !important;
            opacity: 1 !important;
        }

        [data-baseweb="select"] svg,
        [data-baseweb="input"] svg,
        [data-baseweb="base-input"] svg {
            color: var(--ff-muted) !important;
            fill: var(--ff-muted) !important;
        }

        div[data-baseweb="popover"],
        div[data-baseweb="popover"] ul,
        div[role="listbox"],
        [data-baseweb="menu"] {
            background: var(--ff-surface) !important;
            border: 1px solid var(--ff-border) !important;
            color: var(--ff-ink) !important;
        }

        div[role="option"],
        li[role="option"] {
            background: var(--ff-surface) !important;
            color: var(--ff-ink) !important;
        }

        div[role="option"]:hover,
        li[role="option"]:hover {
            background: var(--ff-surface-3) !important;
        }

        [data-testid="stDateInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea {
            background: var(--ff-surface) !important;
            color: var(--ff-ink) !important;
        }

        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] *,
        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] label * {
            color: var(--ff-muted) !important;
        }

        [data-testid="stCodeBlock"],
        code,
        pre {
            background: #0B1220 !important;
            color: #E5E7EB !important;
            border-color: var(--ff-border) !important;
        }

        div[data-testid="stAlert"] {
            border-radius: 8px;
            border: 1px solid var(--ff-border);
            color: var(--ff-ink) !important;
        }

        div[data-testid="stAlert"] * {
            color: var(--ff-ink) !important;
        }

        [data-testid="stPlotlyChart"] {
            background: var(--ff-surface-2);
            border: 1px solid var(--ff-border);
            border-radius: 8px;
            padding: 8px;
        }

        iframe,
        canvas {
            color-scheme: dark;
        }

        .stButton > button {
            border-radius: 6px;
            border: 1px solid var(--ff-accent);
            background: linear-gradient(180deg, #3B82F6 0%, #2563EB 100%);
            color: #fff !important;
            font-weight: 600;
            box-shadow: 0 8px 18px rgba(37, 99, 235, 0.25);
        }

        .stButton > button:hover {
            border-color: #60A5FA;
            background: linear-gradient(180deg, #60A5FA 0%, var(--ff-accent-hover) 100%);
            color: #fff !important;
        }

        .stButton > button:focus {
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.35);
        }

        [data-testid="stFormSubmitButton"] button {
            background: linear-gradient(180deg, #3B82F6 0%, #2563EB 100%) !important;
            border-color: var(--ff-accent) !important;
            color: #fff !important;
            font-weight: 700;
        }

        .stDownloadButton button,
        button[kind="secondary"] {
            background: var(--ff-surface-2) !important;
            border-color: var(--ff-border-strong) !important;
            color: var(--ff-ink) !important;
        }

        .stDownloadButton button:hover,
        button[kind="secondary"]:hover {
            background: var(--ff-surface-3) !important;
            border-color: var(--ff-accent) !important;
        }

        ::-webkit-scrollbar {
            width: 10px;
            height: 10px;
        }

        ::-webkit-scrollbar-track {
            background: #0B1220;
        }

        ::-webkit-scrollbar-thumb {
            background: #4B5563;
            border-radius: 999px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #6B7280;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title, subtitle=None):
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(f'<div class="ff-header"><h1>{title}</h1>{sub}</div>', unsafe_allow_html=True)


def metric_card(label, value, help_text=None):
    st.metric(label, value, help=help_text)


def show_success(message):
    st.success(message)


def show_error(message):
    st.error(message)


def show_warning(message):
    st.warning(message)


def show_info(message):
    st.info(message)


def show_sql_expander(sql_text, title="SQL Used"):
    with st.expander(title):
        st.code(sql_text, language="sql")


def show_dataframe(title, df):
    st.subheader(title)
    if df is None or df.empty:
        empty_state("No rows found.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


def empty_state(message):
    st.markdown(f'<div class="ff-empty">{message}</div>', unsafe_allow_html=True)
