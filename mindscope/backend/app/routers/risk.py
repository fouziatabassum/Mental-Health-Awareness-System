from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/risk", tags=["risk"])


@router.get("/latest", response_model=schemas.RiskOut)
def latest_risk(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    entry = (
        db.query(models.RiskScore)
        .filter(models.RiskScore.user_id == current_user.id)
        .order_by(models.RiskScore.date.desc())
        .first()
    )
    if not entry:
        raise HTTPException(
            status_code=404,
            detail="No risk data yet. Log a mood entry or complete a screening first.",
        )
    return entry


@router.get("/history", response_model=List[schemas.RiskOut])
def risk_history(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.RiskScore)
        .filter(models.RiskScore.user_id == current_user.id)
        .order_by(models.RiskScore.date.asc())
        .all()
    )
