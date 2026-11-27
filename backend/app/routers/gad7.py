from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth
from app.services.scoring import gad7_severity, GAD7_QUESTIONS, RESPONSE_OPTIONS
from app.services.risk_engine import compute_risk_score

router = APIRouter(prefix="/assessments/gad7", tags=["gad7"])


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
