import pandas as pd
import plotly.express as px
import streamlit as st

from utils import api_client as api
from utils.styles import apply_dark_calm_style
apply_dark_calm_style()

st.set_page_config(page_title="Organization Dashboard", page_icon="🏢", layout="wide")

if not st.session_state.get("token"):
    st.warning("Please log in from the Home page first.")
    st.stop()

if st.session_state.user["role"] != "admin":
    st.error("This page is only available to organization admins.")
    st.stop()

st.title("🏢 Organization Dashboard")
st.caption(
    "Aggregated, anonymous analytics only. No names, journals, moods, or individual screening "
    "results are ever exposed here — only department-level averages and risk distributions, and "
    "only for departments with at least 3 members."
)

department = st.text_input("Filter by department (leave blank for all)")
days = st.slider("Look-back window (days)", 7, 180, 30)

r = api.org_analytics(department=department or None, days=days)
if r.status_code == 200 and r.json():
    data = r.json()
    df = pd.DataFrame(data)
    st.dataframe(
        df[["department", "member_count", "average_mood", "average_phq9", "average_gad7"]],
        use_container_width=True,
    )

    for row in data:
        st.subheader(f"{row['department']} (n={row['member_count']})")
        if row["member_count"] < 3:
            st.info("Group too small to report anonymized averages (minimum 3 members).")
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
        fig.update_layout(
            showlegend=False,
            margin=dict(t=40, b=0, l=0, r=0),
            font=dict(family="Inter, sans-serif", color="#E8EDE8"),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No organizational data available yet.")
