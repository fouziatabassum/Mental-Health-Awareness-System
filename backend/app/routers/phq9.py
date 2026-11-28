from datetime import datetime, timedelta, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth
from app.services.scoring import phq9_severity, PHQ9_QUESTIONS, RESPONSE_OPTIONS
from app.services.risk_engine import compute_risk_score

router = APIRouter(prefix="/assessments/phq9", tags=["phq9"])

IST = timedelta(hours=5, minutes=30)


def _today_bounds_utc():
    """Return naive-UTC (start, end) covering 'today' in IST."""
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    now_ist = now_utc + IST
    start = now_ist.replace(hour=0, minute=0, second=0, microsecond=0) - IST
    return start, start + timedelta(days=1)


@router.get("/questions")
def get_questions():
    return {"questions": PHQ9_QUESTIONS, "options": RESPONSE_OPTIONS}


@router.post("")
def submit_phq9(
    payload: schemas.AssessmentIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    if len(payload.answers) != 9 or any(a < 0 or a > 3 for a in payload.answers):
        raise HTTPException(status_code=400, detail="PHQ-9 requires exactly 9 answers between 0 and 3")

    # ── Once-per-day guard (IST day boundary) ──
    day_start_utc, day_end_utc = _today_bounds_utc()
    already_today = (
        db.query(models.PHQ9Result)
        .filter(
            models.PHQ9Result.user_id == current_user.id,
            models.PHQ9Result.date >= day_start_utc,
            models.PHQ9Result.date < day_end_utc,
        )
        .first()
    )
    if already_today:
        raise HTTPException(
            status_code=429,
            detail="You've already completed the PHQ-9 today. Please come back tomorrow.",
        )

    total = sum(payload.answers)
    severity = phq9_severity(total)
    entry = models.PHQ9Result(
        user_id=current_user.id, answers=payload.answers, total_score=total, severity=severity
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    compute_risk_score(db, current_user.id)

    self_harm_flag = payload.answers[8] > 0
    return {
        "id": entry.id,
        "total_score": total,
        "severity": severity,
        "date": entry.date,
        "self_harm_flag": self_harm_flag,
        "message": (
            "You indicated thoughts of self-harm. Please consider reaching out to a licensed "
            "professional or a crisis line (e.g. 14416 in the IND) right away."
        )
        if self_harm_flag
        else None,
    }


@router.get("/history", response_model=List[schemas.AssessmentOut])
def phq9_history(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.PHQ9Result)
        .filter(models.PHQ9Result.user_id == current_user.id)
        .order_by(models.PHQ9Result.date.desc())
        .all()
    )

