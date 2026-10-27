from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth
from app.services.insights_engine import generate_insight

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/latest", response_model=schemas.InsightOut)
def latest_insight(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return generate_insight(db, current_user.id)
