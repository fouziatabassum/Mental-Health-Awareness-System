import pandas as pd
import plotly.express as px
import streamlit as st

from utils import api_client as api

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

if not st.session_state.get("token"):
    st.warning("Please log in from the Home page first.")
    st.stop()

st.title("📊 Your Dashboard")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Current Risk Level")
    rr = api.latest_risk()
    if rr.status_code == 200:
        risk = rr.json()
        level = risk["level"]
        color = {"Low": "green", "Moderate": "orange", "High": "red", "Critical": "red"}.get(level, "gray")
        st.markdown(f"### :{color}[{level}]  ·  Score: {risk['score']}/100")
        if risk.get("breakdown"):
            st.json(risk["breakdown"])
    else:
        st.info("Not enough data yet to compute a risk score. Log a mood entry or complete a screening.")

with col2:
    st.subheader("AI Insight")
    ir = api.latest_insight()
    if ir.status_code == 200:
        insight = ir.json()
        st.write(insight["summary"])
        st.info(insight["recommendation"])
    else:
        st.info("Log more mood entries or complete a screening to generate insights.")

st.divider()

st.subheader("Mood Trend")
mr = api.mood_history(days=90)
if mr.status_code == 200 and mr.json():
    df = pd.DataFrame(mr.json())
    df["date"] = pd.to_datetime(df["date"])
    fig = px.line(df, x="date", y="mood", markers=True)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No mood history yet.")

col3, col4 = st.columns(2)
with col3:
    st.subheader("PHQ-9 History")
    hr = api.phq9_history()
    if hr.status_code == 200 and hr.json():
        df = pd.DataFrame(hr.json())
        df["date"] = pd.to_datetime(df["date"])
        fig = px.line(df, x="date", y="total_score", markers=True, title="PHQ-9 score over time")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No PHQ-9 history yet.")

with col4:
    st.subheader("GAD-7 History")
    hr = api.gad7_history()
    if hr.status_code == 200 and hr.json():
        df = pd.DataFrame(hr.json())
        df["date"] = pd.to_datetime(df["date"])
        fig = px.line(df, x="date", y="total_score", markers=True, title="GAD-7 score over time")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No GAD-7 history yet.")

st.subheader("Risk Timeline")
rh = api.risk_history()
if rh.status_code == 200 and rh.json():
    df = pd.DataFrame(rh.json())
    df["date"] = pd.to_datetime(df["date"])
    fig = px.line(df, x="date", y="score", markers=True, title="Risk score over time")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No risk history yet.")
