# frontend/utils/styles.py
import streamlit as st

DARK_CALM_CSS = """
<style>
/* Dark calm palette: deep sage, muted teal, warm charcoal, soft rose */
:root {
  --bg-deep: #1A1F1A;
  --bg-card: #222822;
  --bg-hover: #2A302A;
  --sage: #88B04B;
  --sage-dim: #6A8A3D;
  --teal: #5FA8A6;
  --teal-dim: #4A8583;
  --sand: #C9B896;
  --sand-dim: #A69676;
  --rose: #C48A8A;
  --rose-dim: #9E6E6E;
  --ink: #E8EDE8;
  --ink-soft: #A8B8A8;
  --ink-muted: #7A8A7A;
  --border: #3A403A;
  --border-light: #4A504A;
}

/* Page background — DARK */
.stApp > div:first-child {
  background: var(--bg-deep) !important;
}

/* Cards / forms / alerts / expanders / metrics / dataframes */
.stForm, .stAlert, .stExpander, [data-testid="stMetric"], .stDataFrame {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 14px !important;
  color: var(--ink) !important;
}

/* Dataframe cells */
.stDataFrame [data-testid="stTable"] td, .stDataFrame [data-testid="stTable"] th {
  background: var(--bg-card) !important;
  color: var(--ink) !important;
  border-color: var(--border) !important;
}

/* Inputs */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div,
.stSlider > div > div,
.stTextArea > div > div > textarea {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  color: var(--ink) !important;
  border-radius: 8px !important;
}
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stSelectbox > div > div:focus-within,
.stTextArea > div > div > textarea:focus {
  border-color: var(--sage) !important;
  box-shadow: 0 0 0 2px rgba(136, 176, 75, 0.15) !important;
}

/* Typography */
h1, h2, h3 { color: var(--ink) !important; font-weight: 600; }
.stMarkdown, .stCaption, label, .stRadio > label { color: var(--ink-soft) !important; }
.stCaption { color: var(--ink-muted) !important; }

/* Risk level badges — darker backgrounds */
.badge-low { background: rgba(136, 176, 75, 0.18); color: var(--sage); padding: 6px 14px; border-radius: 999px; font-weight: 600; display: inline-block; border: 1px solid rgba(136, 176, 75, 0.35); }
.badge-moderate { background: rgba(201, 184, 150, 0.18); color: var(--sand); padding: 6px 14px; border-radius: 999px; font-weight: 600; display: inline-block; border: 1px solid rgba(201, 184, 150, 0.35); }
.badge-high { background: rgba(196, 138, 138, 0.18); color: var(--rose); padding: 6px 14px; border-radius: 999px; font-weight: 600; display: inline-block; border: 1px solid rgba(196, 138, 138, 0.35); }
.badge-critical { background: rgba(229, 115, 115, 0.18); color: #E57373; padding: 6px 14px; border-radius: 999px; font-weight: 600; display: inline-block; border: 1px solid rgba(229, 115, 115, 0.35); }

/* Table styling — dark */
.risk-table { width: 100%; border-collapse: collapse; margin-top: 8px; }
.risk-table th { text-align: left; padding: 12px 16px; background: rgba(136, 176, 75, 0.15); color: var(--sage); font-weight: 600; font-size: 14px; border-bottom: 1px solid var(--border); }
.risk-table td { padding: 12px 16px; border-bottom: 1px solid var(--border); color: var(--ink); font-size: 14px; }
.risk-table tr:last-child td { border-bottom: none; }
.risk-table tr:hover td { background: var(--bg-hover); }
.risk-score { font-variant-numeric: tabular-nums; font-weight: 600; }
.score-low { color: var(--sage); }
.score-moderate { color: var(--sand); }
.score-high { color: var(--rose); }
.score-critical { color: #E57373; }

/* Insight card — dark gradient */
.insight-card { background: linear-gradient(135deg, rgba(95, 168, 166, 0.12) 0%, rgba(201, 184, 150, 0.1) 100%); border-radius: 16px; padding: 24px; margin-top: 16px; border: 1px solid var(--border-light); }
.insight-title { color: var(--teal); font-weight: 700; font-size: 16px; margin-bottom: 8px; }
.insight-text { color: var(--ink); line-height: 1.6; }

/* Crisis banner — dark */
.crisis-banner { background: rgba(229, 115, 115, 0.12); border: 1px solid rgba(229, 115, 115, 0.35); border-radius: 12px; padding: 16px; margin: 16px 0; color: #E57373; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background: var(--bg-card); border-radius: 10px; padding: 4px; border: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] { color: var(--ink-soft) !important; }
.stTabs [aria-selected="true"] { background: var(--sage) !important; color: var(--bg-deep) !important; }

/* Buttons */
.stButton > button { background: var(--sage) !important; color: var(--bg-deep) !important; border: none !important; border-radius: 10px !important; font-weight: 600; }
.stButton > button:hover { background: var(--sage-dim) !important; }
.stButton > button[kind="secondary"] { background: var(--bg-card) !important; color: var(--ink) !important; border: 1px solid var(--border) !important; }
.stButton > button[kind="secondary"]:hover { background: var(--bg-hover) !important; }

/* Divider */
hr { border-color: var(--border) !important; }

/* Sidebar */
section[data-testid="stSidebar"] { background: var(--bg-card) !important; border-right: 1px solid var(--border) !important; }
section[data-testid="stSidebar"] .stMarkdown { color: var(--ink-soft) !important; }

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }

/* Plotly charts — dark background handled via fig.update_layout in Python */
</style>
"""

def apply_dark_calm_style():
    st.markdown(DARK_CALM_CSS, unsafe_allow_html=True)