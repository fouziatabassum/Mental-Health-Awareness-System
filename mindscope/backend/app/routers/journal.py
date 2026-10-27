from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth
from app.services.sentiment import analyze_sentiment
from app.services.risk_engine import compute_risk_score

router = APIRouter(prefix="/journal", tags=["journal"])


@router.post("", response_model=schemas.JournalOut)
def create_journal(
    payload: schemas.JournalIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    score, label = analyze_sentiment(payload.text)
    entry = models.Journal(
        user_id=current_user.id, text=payload.text, sentiment_score=score, sentiment_label=label
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    compute_risk_score(db, current_user.id)
    return entry


@router.get("/history", response_model=List[schemas.JournalOut])
def journal_history(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.Journal)
        .filter(models.Journal.user_id == current_user.id)
        .order_by(models.Journal.date.desc())
        .all()
    )
