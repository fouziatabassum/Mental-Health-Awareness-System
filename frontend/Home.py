import streamlit as st

from utils import api_client as api
# from utils.styles import apply_dark_calm_style
# apply_dark_calm_style()

st.set_page_config(page_title="MindScope AI", page_icon="🧠", layout="wide")

# ──────────────────────────────────────────────
# DARK CALM STYLES (with padded buttons)
# ──────────────────────────────────────────────
st.markdown("""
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

/* ── Login & Register form submit buttons ── */
.stForm [data-testid="stFormSubmitButton"] > button,
.stForm button[kind="primary"] {
  padding: 16px 36px !important;
  font-size: 17px !important;
  font-weight: 600 !important;
  border-radius: 14px !important;
  min-height: 56px !important;
  min-width: 200px !important;
  height: auto !important;
  transition: background 0.2s ease, transform 0.1s ease, box-shadow 0.2s ease !important;
}

/* Hover — softer, slightly brighter */
.stForm [data-testid="stFormSubmitButton"] > button:hover,
.stForm button[kind="primary"]:hover {
  filter: brightness(1.08) !important;
  box-shadow: 0 4px 12px rgba(136, 176, 75, 0.35) !important;
  transform: translateY(-1px) !important;
}

/* Clicked/active */
.stForm [data-testid="stFormSubmitButton"] > button:active,
.stForm button[kind="primary"]:active {
  transform: translateY(0) scale(0.985) !important;
  filter: brightness(0.95) !important;
}

/* Log out button — keep rounded but smaller */
.stButton > button[kind="secondary"] {
  padding: 10px 24px !important;
  font-size: 14px !important;
  border-radius: 12px !important;
  min-height: 44px !important;
}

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
/* ── Tabs: padded, rounded, soft ── */
.stTabs [data-baseweb="tab-list"] {
  background: var(--bg-card) !important;
  border-radius: 14px !important;
  padding: 8px !important;
  gap: 8px !important;
  border: 1px solid var(--border) !important;
  height: auto !important;
}

.stTabs [data-baseweb="tab"],
.stTabs button[role="tab"] {
  height: auto !important;
  min-height: 46px !important;
  color: var(--ink-soft) !important;
  background: transparent !important;
  border-radius: 10px !important;
  padding: 12px 30px !important;
  transition: background 0.25s ease, color 0.25s ease !important;
}

/* Text inside the tab */
.stTabs [data-baseweb="tab"] p,
.stTabs button[role="tab"] p {
  margin: 0 !important;
  line-height: 1.2 !important;
  font-size: 15px !important;
}

/* Soft hover */
.stTabs [data-baseweb="tab"]:hover,
.stTabs button[role="tab"]:hover {
  background: var(--bg-hover) !important;
  color: var(--ink) !important;
}

/* Selected tab — soft sage pill */
.stTabs [aria-selected="true"] {
  background: rgba(136, 176, 75, 0.18) !important;
  color: var(--sage) !important;
  box-shadow: inset 0 0 0 1px rgba(136, 176, 75, 0.40) !important;
}

/* Kill the underline bar in every Streamlit version */
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"],
.stTabs div[data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
  display: none !important;
  height: 0 !important;
  background: transparent !important;
}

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
""", unsafe_allow_html=True)

if "token" not in st.session_state:
    st.session_state.token = None
    st.session_state.user = None

st.title("🧠 MindScope AI")
st.caption("Mental health screening & wellness analytics — for self-awareness, not diagnosis.")

if st.session_state.token:
    st.success(f"Logged in as {st.session_state.user['name']} ({st.session_state.user['role']})")
    st.write(
        "Use the sidebar to navigate: Mood Tracker, Journal, PHQ-9, GAD-7, Dashboard"
        + (", Organization" if st.session_state.user["role"] == "admin" else "")
    )
    if st.session_state.user["role"] == "admin" and st.session_state.user.get("organization_id"):
        st.info(
            f"Your organization ID is **{st.session_state.user['organization_id']}** — "
            "share it with employees so they can join when they register."
        )
    if st.button("Log out"):
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()
else:
    tab_login, tab_register = st.tabs(["Log In", "Register"])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log In")
            if submitted:
                r = api.login(email, password)
                if r.status_code == 200:
                    st.session_state.token = r.json()["access_token"]
                    me = api.get_me()
                    if me.status_code == 200:
                        st.session_state.user = me.json()
                        st.rerun()
                else:
                    st.error(r.json().get("detail", "Login failed"))

    with tab_register:
        with st.form("register_form"):
            name = st.text_input("Full name")
            email_r = st.text_input("Email", key="reg_email")
            password_r = st.text_input("Password (min 6 characters)", type="password", key="reg_password")
            role = st.selectbox("I am registering as", ["Individual user", "Organization admin"])

            org_name, org_id, department = None, None, None
            if role == "Organization admin":
                org_name = st.text_input("Organization name (will be created)")
            else:
                org_id_input = st.text_input("Organization ID (ask your admin — optional)")
                org_id = int(org_id_input) if org_id_input.strip().isdigit() else None
                department = st.text_input("Department (optional)")

            submitted_r = st.form_submit_button("Register")
            if submitted_r:
                r = api.register(
                    name,
                    email_r,
                    password_r,
                    role="admin" if role == "Organization admin" else "user",
                    organization_name=org_name,
                    organization_id=org_id,
                    department=department or None,
                )
                if r.status_code == 200:
                    st.success("Registration successful! Please log in from the 'Log In' tab.")
                    if role == "Organization admin":
                        st.info(f"Your organization ID is **{r.json()['organization_id']}**.")
                else:
                    st.error(r.json().get("detail", "Registration failed"))

st.divider()
st.caption(
    "⚠️ MindScope AI provides screening and wellness monitoring only. It does not diagnose any "
    "condition and is not a substitute for professional care. If you are in crisis, contact local "
    "emergency services or a crisis line immediately (e.g.14416 in the INDIA)."
)
