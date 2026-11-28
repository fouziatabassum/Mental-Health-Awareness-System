import pandas as pd
import plotly.express as px
import streamlit as st

from utils import api_client as api

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")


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

/* Cards / forms / alerts / expanders / metrics */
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
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# HELPER FUNCTIONS (DEFINED FIRST — before any calls)
# ──────────────────────────────────────────────

def _render_org_insights():
    department = st.text_input("Filter by department (leave blank for all)", key="org_dept_filter")
    days = st.slider("Look-back window (days)", 7, 180, 30, key="org_days_filter")

    r = api.org_analytics(department=department or None, days=days)
    if r.status_code != 200 or not r.json():
        st.info("No organizational data available yet.")
        return

    data = r.json()
    df = pd.DataFrame(data)

    # Summary cards
    cols = st.columns(4)
    with cols[0]:
        st.metric("Departments", len(df))
    with cols[1]:
        total_members = int(df["member_count"].sum())
        st.metric("Total Members", total_members)
    with cols[2]:
        avg_mood = round(df["average_mood"].mean(), 1) if df["average_mood"].notna().any() else "—"
        st.metric("Avg Mood (1-6)", avg_mood)
    with cols[3]:
        high_risk_depts = sum(1 for row in data if row.get("risk_distribution", {}).get("High", 0) + row.get("risk_distribution", {}).get("Critical", 0) > 0)
        st.metric("Depts w/ High Risk", high_risk_depts)

    st.divider()

    # Department table
    st.subheader("Department Overview")
    display_df = df[["department", "member_count", "average_mood", "average_phq9", "average_gad7"]].copy()
    display_df.columns = ["Department", "Members", "Avg Mood", "Avg PHQ-9", "Avg GAD-7"]
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # Risk distribution per department
    for row in data:
        if row["member_count"] < 3:
            st.info(f"{row['department']} (n={row['member_count']}) — group too small for anonymized averages (minimum 3).")
            continue
        dist = row["risk_distribution"]
        dist_df = pd.DataFrame({"Risk Level": list(dist.keys()), "Count": list(dist.values())})
        fig = px.pie(
            dist_df, names="Risk Level", values="Count",
            title=f"{row['department']} — Risk Distribution (n={row['member_count']})",
            color="Risk Level",
            color_discrete_map={"Low": "#88B04B", "Moderate": "#D4A843", "High": "#D4A5A5", "Critical": "#E57373"},
            hole=0.45,
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(showlegend=False, margin=dict(t=40, b=0, l=0, r=0), font=dict(family="Inter, sans-serif", color="#3D4A4A"))
        st.plotly_chart(fig, use_container_width=True)


def _render_personal_dashboard():
    st.title("📊 Your Wellness Dashboard")
    st.caption("A gentle overview of your patterns — for self-awareness, not diagnosis.")

    # ─── Current Risk Level with Soothing Table ───
    rr = api.latest_risk()
    if rr.status_code == 200:
        risk = rr.json()
        level = risk["level"]
        score = risk["score"]
        breakdown = risk.get("breakdown", {})

        # Badge
        badge_class = {"Low": "badge-low", "Moderate": "badge-moderate", "High": "badge-high", "Critical": "badge-critical"}.get(level, "badge-low")
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin-bottom:8px;">
          <span class="{badge_class}">{level}</span>
          <span style="color:#6B7B7B;font-size:15px;">Overall Score: <strong>{score}/100</strong></span>
        </div>
        """, unsafe_allow_html=True)

        # Crisis banner if self-harm flag
        if breakdown.get("self_harm_flag"):
            st.markdown("""
            <div class="crisis-banner">
              <strong>⚠️ Safety Note:</strong> Your recent PHQ-9 response indicated thoughts of self-harm.
              Please consider reaching out right now — you matter.
              <br><br>
              <strong>India:</strong> Call or text <strong>9152987821</strong> (Suicide & Crisis Lifeline) — 24/7, free, confidential.<br>
              <strong>International:</strong> Find a local helpline at <a href="https://findahelpline.com/" target="_blank">findahelpline.com</a> or contact emergency services.
            </div>
            """, unsafe_allow_html=True)

        # ─── SOOTHING RISK BREAKDOWN TABLE ───
        if breakdown:
            st.subheader("Risk Factor Breakdown")
            st.caption("Each factor contributes to your overall score. Lower is better. Missing factors are excluded from weighting.")

            factor_labels = {
                "phq9": "PHQ-9 (Depression Screening)",
                "gad7": "GAD-7 (Anxiety Screening)",
                "mood": "Mood (1–6 scale)",
                "stress": "Stress Level (1–6)",
                "sleep": "Sleep Deviation (from 7–9 hrs)",
                "journal_sentiment": "Journal Sentiment",
                "self_harm_flag": "Self-Harm Flag (PHQ-9 Item 9)",
            }

            def score_class(val, key):
                if key == "self_harm_flag":
                    return "score-critical" if val else "score-low"
                if key in ("phq9", "gad7"):
                    if val <= 30: return "score-low"
                    if val <= 50: return "score-moderate"
                    if val <= 70: return "score-high"
                    return "score-critical"
                if key == "mood":
                    return "score-low" if val <= 20 else ("score-moderate" if val <= 40 else "score-high")
                if key == "stress":
                    return "score-low" if val <= 30 else ("score-moderate" if val <= 60 else "score-high")
                if key == "sleep":
                    return "score-low" if val <= 20 else ("score-moderate" if val <= 50 else "score-high")
                if key == "journal_sentiment":
                    return "score-low" if val <= 20 else ("score-moderate" if val <= 50 else "score-high")
                return "score-low"

            rows_html = []
            for key, label in factor_labels.items():
                val = breakdown.get(key)
                if val is None:
                    continue
                if key == "self_harm_flag":
                    display = "⚠️ Yes" if val else "✓ No"
                elif key in ("phq9", "gad7", "mood", "stress", "sleep", "journal_sentiment"):
                    display = f"{val}%"
                else:
                    display = str(val)
                cls = score_class(val, key)
                rows_html.append(f"<tr><td>{label}</td><td class='risk-score {cls}' style='text-align:right;'>{display}</td></tr>")

            table_html = f"""
            <table class="risk-table">
              <thead><tr><th>Factor</th><th style="text-align:right;">Contribution</th></tr></thead>
              <tbody>{"".join(rows_html)}</tbody>
            </table>
            """
            st.markdown(table_html, unsafe_allow_html=True)

    else:
        st.info("Not enough data yet to compute a risk score. Log a mood entry or complete a screening.")

    st.divider()

    # ─── AI Insight Card (soothing) ───
    ir = api.latest_insight()
    if ir.status_code == 200:
        insight = ir.json()
        st.markdown(f"""
        <div class="insight-card">
          <div class="insight-title">💡 Your Personal Insight</div>
          <div class="insight-text">{insight["summary"]}</div>
          <div style="margin-top:12px;padding-top:12px;border-top:1px solid #DCE8E6;color:var(--ink-soft);font-size:14px;">
            <strong>Suggestion:</strong> {insight["recommendation"]}
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Log more mood entries or complete a screening to generate insights.")

    st.divider()

    # ─── Trends (softer colors) ───
    _render_trend_section("Mood Trend", "mood", "mood", "#88B04B")
    col3, col4 = st.columns(2)
    with col3:
        _render_trend_section("PHQ-9 History", "phq9", "total_score", "#5FA8A6")
    with col4:
        _render_trend_section("GAD-7 History", "gad7", "total_score", "#D4A843")
    _render_trend_section("Risk Timeline", "risk", "score", "#D4A5A5")


def _render_trend_section(title, endpoint, y_col, color):
    st.subheader(title)
    func_map = {
        "mood": lambda: api.mood_history(days=90),
        "phq9": lambda: api.phq9_history(),
        "gad7": lambda: api.gad7_history(),
        "risk": lambda: api.risk_history(),
    }
    r = func_map[endpoint]()
    if r.status_code == 200 and r.json():
        df = pd.DataFrame(r.json())
        df["date"] = pd.to_datetime(df["date"])
        fig = px.line(df, x="date", y=y_col, markers=True, color_discrete_sequence=[color])
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", color="#E8EDE8", size=13),
            xaxis=dict(showgrid=False, linecolor="#3A403A", tickcolor="#3A403A", color="#A8B8A8"),
            yaxis=dict(showgrid=True, gridcolor="#2A302A", linecolor="#3A403A", tickcolor="#3A403A", color="#A8B8A8"),
            margin=dict(t=30, b=0, l=0, r=0),
        )
        fig.update_traces(line=dict(width=3), marker=dict(size=6))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info(f"No {title.lower()} data yet.")


# ──────────────────────────────────────────────
# AUTH & ROLE GATING (NOW calls defined functions)
# ──────────────────────────────────────────────
if not st.session_state.get("token"):
    st.warning("Please log in from the Home page first.")
    st.stop()

role = st.session_state.user.get("role", "user")

# ORG ADMIN: only show Insights page
if role == "admin":
    st.title("📊 Organization Insights")
    st.caption("Anonymous, department-level wellness trends — no individual data shown.")
    _render_org_insights()
    st.stop()

# INDIVIDUAL USER: show personal dashboard
_render_personal_dashboard()