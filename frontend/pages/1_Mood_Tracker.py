import pandas as pd
import plotly.express as px
import streamlit as st

from utils import api_client as api
from utils.styles import apply_dark_calm_style
apply_dark_calm_style()

st.set_page_config(page_title="Mood Tracker", page_icon="🙂")

if not st.session_state.get("token"):
    st.warning("Please log in from the Home page first.")
    st.stop()

st.title("🙂 Mood Tracker")

with st.form("mood_form"):
    mood = st.slider("Mood (1 = very low, 6 = excellent)", 1, 6, 4)
    energy = st.slider("Energy", 1, 6, 3)
    sleep = st.number_input("Hours of sleep last night", min_value=0.0, max_value=24.0, value=8.0, step=0.5)
    stress = st.slider("Stress level", 1, 6, 3)
    notes = st.text_area("Notes (optional)")
    submitted = st.form_submit_button("Log Today's Mood")
    if submitted:
        r = api.log_mood(mood, energy, sleep, stress, notes or None)
        if r.status_code == 200:
            st.success("Mood logged!")
        else:
            st.error(r.json().get("detail", "Failed to log mood"))

st.subheader("History")
r = api.mood_history(days=60)
if r.status_code == 200 and r.json():
    df = pd.DataFrame(r.json())
    df["date"] = pd.to_datetime(df["date"])
    fig = px.line(df, x="date", y="mood", markers=True, title="Mood over time")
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
    st.dataframe(df[["date", "mood", "energy", "sleep", "stress", "notes"]], use_container_width=True)
else:
    st.info("No mood entries yet — log your first one above.")
