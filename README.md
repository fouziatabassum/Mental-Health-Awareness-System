# MindScope AI

An AI-powered mental health screening, mood tracking, and privacy-first analytics platform.
Built with **FastAPI + SQLAlchemy** (backend) and **Streamlit + Pandas + Plotly** (frontend), exactly
as specified in the original project brief.

> ⚠️ This is a screening and wellness-monitoring tool. It does **not** diagnose any condition and is
> not a substitute for professional care.

## What's included

| Feature | Status |
|---|---|
| JWT auth, org admin / individual user roles | ✅ |
| Mood tracking (mood, energy, sleep, stress, notes) | ✅ |
| Digital journal with sentiment analysis (VADER) | ✅ |
| PHQ-9 depression screening + scoring | ✅ |
| GAD-7 anxiety screening + scoring | ✅ |
| Weighted risk-detection engine (Low/Moderate/High/Critical) | ✅ |
| Rule-based AI insights (trend summaries + recommendations) | ✅ |
| Individual dashboard (Streamlit + Plotly charts) | ✅ |
| Organization dashboard — **anonymous, department-level only** | ✅ |
| Self-harm safety flag (PHQ-9 item 9) with crisis resources | ✅ |
| Docker / docker-compose | ✅ |

Not included (left as extensions, per the original 12-week roadmap): Alembic migrations, PDF/CSV
export, HuggingFace-based emotion detection, rate limiting. The database tables are created
automatically on first run via `Base.metadata.create_all`, so you don't need Alembic to get started.

## Project structure

```
mindscope/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app + router registration
│   │   ├── config.py          # env-based settings
│   │   ├── database.py        # SQLAlchemy engine/session
│   │   ├── models.py          # ORM models
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── auth.py            # JWT + password hashing
│   │   ├── routers/           # one file per feature area
│   │   └── services/          # sentiment, risk engine, insights, scoring
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── Home.py                 # login/register
│   ├── pages/                  # one Streamlit page per feature
│   ├── utils/api_client.py     # thin wrapper around the backend API
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Running it locally (no Docker)

You'll need Python 3.10+ installed.

### 1. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # defaults to a local SQLite file, works out of the box

uvicorn app.main:app --reload --port 8000
```

The API is now running at `http://localhost:8000`. Interactive docs (Swagger UI) are at
`http://localhost:8000/docs`.

### 2. Frontend (in a second terminal)

```bash
cd frontend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

streamlit run Home.py
```

Streamlit opens at `http://localhost:8501`. It's already pointed at `http://localhost:8000`, so
you don't need to configure anything if you're running the backend as above.

### 3. Try it out

1. On the Home page, register as an **Organization admin** (this creates an organization and gives
   you an org ID).
2. Register a couple more users as **Individual users**, entering that org ID and a department name
   (e.g. "Engineering") so they join the org.
3. Log in as one of those users and log a mood entry, write a journal entry, and complete the PHQ-9
   / GAD-7 screenings.
4. Visit **Dashboard** to see the risk score, AI insight, and trend charts for that user.
5. Log back in as the admin and visit **Organization** to see anonymized, department-level analytics
   (only shown once a department has 3+ members, so no individual can be singled out).

## Running it with Docker

```bash
docker compose up --build
```

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:8501`

## Switching from SQLite to PostgreSQL

The app defaults to SQLite so it runs with zero setup. To use PostgreSQL instead:

1. In `backend/requirements.txt`, uncomment `psycopg2-binary`.
2. Set `DATABASE_URL` (in `.env` or as an environment variable) to something like:
   ```
   postgresql://user:password@localhost:5432/mindscope
   ```
3. Restart the backend. Tables are created automatically on startup.

## How the risk engine works

Each time a user logs a mood entry, writes a journal entry, or completes a screening, the backend
recomputes a weighted risk score (0-100) from whatever signals are available in the last 30 days:

- PHQ-9 score (30%), GAD-7 score (25%), mood (15%), journal sentiment (15%), stress (10%), sleep
  deviation from 7–9 hrs (5%)
- Any missing signal is simply excluded and the remaining weights are renormalized.
- **Safety override:** if PHQ-9 item 9 (thoughts of self-harm) is answered above "Not at all," the
  risk level is forced to at least "High" regardless of the weighted score, and the API/UI surface
  crisis-line information immediately.

## Privacy model

The organization dashboard **only** ever returns department-level aggregates (average mood, average
PHQ-9/GAD-7, risk-level distribution, member count) — never names, journal text, or individual
scores. Departments with fewer than 3 members are shown with no averages at all, so a small team's
individual score can't be inferred from the aggregate. This is enforced server-side in
`organization.py`, not just hidden in the UI.

## Extending this further

The original brief's 12-week roadmap includes several things worth adding next: Alembic migrations,
PDF/CSV weekly & monthly reports, an emotion-detection model (HuggingFace) alongside VADER sentiment,
and rate limiting. The codebase is structured (routers + services) so each of these can be dropped in
without touching the rest.
