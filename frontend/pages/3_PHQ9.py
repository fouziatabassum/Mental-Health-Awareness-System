import pandas as pd
import streamlit as st

from utils import api_client as api
from utils.styles import apply_dark_calm_style
apply_dark_calm_style()

st.set_page_config(page_title="PHQ-9", page_icon="🧠")

if not st.session_state.get("token"):
    st.warning("Please log in from the Home page first.")
    st.stop()

st.title("🧠 PHQ-9 Depression Screening")
st.caption(
    "Over the last 2 weeks, how often have you been bothered by the following? "
    "This is a screening tool, not a diagnosis."
)

qr = api.phq9_questions()
if qr.status_code != 200:
    st.error("Could not load questions.")
    st.stop()

data = qr.json()
questions = data["questions"]
options = data["options"]

with st.form("phq9_form"):
    answers = []
    for i, q in enumerate(questions):
        ans = st.radio(f"{i + 1}. {q}", options, key=f"phq9_{i}", horizontal=True)
        answers.append(options.index(ans))
    submitted = st.form_submit_button("Submit Assessment")
    if submitted:
        r = api.submit_phq9(answers)
        if r.status_code == 200:
            result = r.json()
            st.success(f"Total score: {result['total_score']} — Severity: {result['severity']}")
            if result.get("self_harm_flag"):
                st.error(result["message"])
                st.info(
                    "INDIA: Call or text **14416** (Suicide & Crisis Lifeline). "
                    "If you're outside the India, please search for your local crisis line or emergency number."
                )
        else:
            st.error(r.json().get("detail", "Submission failed"))

st.subheader("History")
hr = api.phq9_history()
if hr.status_code == 200 and hr.json():
    df = pd.DataFrame(hr.json())
    st.dataframe(df[["date", "total_score", "severity"]], use_container_width=True)
