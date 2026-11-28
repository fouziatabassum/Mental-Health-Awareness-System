from datetime import datetime, timedelta, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth
from app.services.scoring import gad7_severity, GAD7_QUESTIONS, RESPONSE_OPTIONS
from app.services.risk_engine import compute_risk_score

router = APIRouter(prefix="/assessments/gad7", tags=["gad7"])

IST = timedelta(hours=5, minutes=30)


def _today_bounds_utc():
    """Return naive-UTC (start, end) covering 'today' in IST."""
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    now_ist = now_utc + IST
    start = now_ist.replace(hour=0, minute=0, second=0, microsecond=0) - IST
    return start, start + timedelta(days=1)


@router.get("/questions")
def get_questions():
    return {"questions": GAD7_QUESTIONS, "options": RESPONSE_OPTIONS}


@router.post("")
def submit_gad7(
    payload: schemas.GAD7In,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    if len(payload.answers) != 7 or any(a < 0 or a > 3 for a in payload.answers):
        raise HTTPException(status_code=400, detail="GAD-7 requires exactly 7 answers between 0 and 3")

    # ── Once-per-day guard (IST day boundary) ──
    day_start_utc, day_end_utc = _today_bounds_utc()
    already_today = (
        db.query(models.GAD7Result)
        .filter(
            models.GAD7Result.user_id == current_user.id,
            models.GAD7Result.date >= day_start_utc,
            models.GAD7Result.date < day_end_utc,
        )
        .first()
    )
    if already_today:
        raise HTTPException(
            status_code=429,
            detail="You've already completed the GAD-7 today. Please come back tomorrow.",
        )

    total = sum(payload.answers)
    severity = gad7_severity(total)
    entry = models.GAD7Result(
        user_id=current_user.id, answers=payload.answers, total_score=total, severity=severity
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    compute_risk_score(db, current_user.id)
    return {"id": entry.id, "total_score": total, "severity": severity, "date": entry.date}


@router.get("/history", response_model=List[schemas.AssessmentOut])
def gad7_history(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.GAD7Result)
        .filter(models.GAD7Result.user_id == current_user.id)
        .order_by(models.GAD7Result.date.desc())
        .all()
    )

