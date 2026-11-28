import streamlit as st

from utils import api_client as api
from utils.styles import apply_dark_calm_style
apply_dark_calm_style()

st.set_page_config(page_title="MindScope AI", page_icon="🧠", layout="wide")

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
