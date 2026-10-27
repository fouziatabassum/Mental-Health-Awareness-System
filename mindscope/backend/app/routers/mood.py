from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth
from app.services.risk_engine import compute_risk_score

router = APIRouter(prefix="/mood", tags=["mood"])


@router.post("", response_model=schemas.MoodLogOut)
def log_mood(
    payload: schemas.MoodLogIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    entry = models.MoodLog(user_id=current_user.id, **payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    compute_risk_score(db, current_user.id)
    return entry


@router.get("/history", response_model=List[schemas.MoodLogOut])
def mood_history(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    since = datetime.utcnow() - timedelta(days=days)
    return (
        db.query(models.MoodLog)
        .filter(models.MoodLog.user_id == current_user.id, models.MoodLog.date >= since)
        .order_by(models.MoodLog.date.asc())
        .all()
    )
