import os

import requests
import streamlit as st

# Override with an env var when running in Docker / deployed, e.g. MINDSCOPE_API_URL=http://backend:8000
BASE_URL = os.environ.get("MINDSCOPE_API_URL", "https://mental-health-awareness-system.onrender.com")


def _headers():
    token = st.session_state.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def register(name, email, password, role, organization_name=None, organization_id=None, department=None):
    payload = {
        "name": name,
        "email": email,
        "password": password,
        "role": role,
        "organization_name": organization_name,
        "organization_id": organization_id,
        "department": department,
    }
    return requests.post(f"{BASE_URL}/auth/register", json=payload)


def login(email, password):
    return requests.post(f"{BASE_URL}/auth/login", data={"username": email, "password": password})


def get_me():
    return requests.get(f"{BASE_URL}/auth/me", headers=_headers())


def log_mood(mood, energy, sleep, stress, notes):
    payload = {"mood": mood, "energy": energy, "sleep": sleep, "stress": stress, "notes": notes}
    return requests.post(f"{BASE_URL}/mood", json=payload, headers=_headers())


def mood_history(days=30):
    return requests.get(f"{BASE_URL}/mood/history", params={"days": days}, headers=_headers())


def create_journal(text):
    return requests.post(f"{BASE_URL}/journal", json={"text": text}, headers=_headers())


def journal_history():
    return requests.get(f"{BASE_URL}/journal/history", headers=_headers())


def phq9_questions():
    return requests.get(f"{BASE_URL}/assessments/phq9/questions")


def submit_phq9(answers):
    return requests.post(f"{BASE_URL}/assessments/phq9", json={"answers": answers}, headers=_headers())


def phq9_history():
    return requests.get(f"{BASE_URL}/assessments/phq9/history", headers=_headers())


def gad7_questions():
    return requests.get(f"{BASE_URL}/assessments/gad7/questions")


def submit_gad7(answers):
    return requests.post(f"{BASE_URL}/assessments/gad7", json={"answers": answers}, headers=_headers())


def gad7_history():
    return requests.get(f"{BASE_URL}/assessments/gad7/history", headers=_headers())


def latest_risk():
    return requests.get(f"{BASE_URL}/risk/latest", headers=_headers())


def risk_history():
    return requests.get(f"{BASE_URL}/risk/history", headers=_headers())


def latest_insight():
    return requests.get(f"{BASE_URL}/insights/latest", headers=_headers())


def org_analytics(department=None, days=30):
    params = {"days": days}
    if department:
        params["department"] = department
    return requests.get(f"{BASE_URL}/organization/analytics", params=params, headers=_headers())
