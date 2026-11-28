import streamlit as st

from utils import api_client as api
from utils.styles import apply_dark_calm_style
apply_dark_calm_style()

st.set_page_config(page_title="Journal", page_icon="📓")

if not st.session_state.get("token"):
    st.warning("Please log in from the Home page first.")
    st.stop()

st.title("📓 Digital Journal")
st.caption("Write freely — your entries are private and only visible to you, never to your organization.")

with st.form("journal_form"):
    text = st.text_area("What's on your mind today?", height=200)
    submitted = st.form_submit_button("Save Entry")
    if submitted and text.strip():
        r = api.create_journal(text)
        if r.status_code == 200:
            result = r.json()
            st.success(f"Saved. Detected sentiment: {result['sentiment_label']} ({result['sentiment_score']:.2f})")
        else:
            st.error(r.json().get("detail", "Failed to save entry"))

st.subheader("Past Entries")
r = api.journal_history()
if r.status_code == 200 and r.json():
    for entry in r.json():
        with st.expander(f"{entry['date']} — {entry['sentiment_label']}"):
            st.write(entry["text"])
else:
    st.info("No journal entries yet.")
