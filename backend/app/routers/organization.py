from datetime import datetime, timedelta
from typing import List, Optional

import pandas as pd
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/organization", tags=["organization"])

# Departments smaller than this never get individual-metric averages reported,
# to avoid making it possible to infer one person's score from a tiny group.
MIN_GROUP_SIZE = 3


@router.get("/analytics", response_model=List[schemas.OrgAnalyticsOut])
def org_analytics(
    department: Optional[str] = None,
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin),
):
    since = datetime.utcnow() - timedelta(days=days)

    users_q = db.query(models.User).filter(models.User.organization_id == current_user.organization_id)
    if department:
        users_q = users_q.filter(models.User.department == department)
    users = users_q.all()
    user_ids = [u.id for u in users]

    if not user_ids:
        return []

    dept_by_user = {u.id: (u.department or "Unspecified") for u in users}

    moods = db.query(models.MoodLog).filter(
        models.MoodLog.user_id.in_(user_ids), models.MoodLog.date >= since
    ).all()
    phqs = db.query(models.PHQ9Result).filter(
        models.PHQ9Result.user_id.in_(user_ids), models.PHQ9Result.date >= since
    ).all()
    gads = db.query(models.GAD7Result).filter(
        models.GAD7Result.user_id.in_(user_ids), models.GAD7Result.date >= since
    ).all()
    risks = db.query(models.RiskScore).filter(
        models.RiskScore.user_id.in_(user_ids), models.RiskScore.date >= since
    ).all()

    mood_df = pd.DataFrame([{"department": dept_by_user[m.user_id], "mood": m.mood} for m in moods])
    phq_df = pd.DataFrame([{"department": dept_by_user[p.user_id], "score": p.total_score} for p in phqs])
    gad_df = pd.DataFrame([{"department": dept_by_user[g.user_id], "score": g.total_score} for g in gads])
    risk_df = pd.DataFrame(
        [{"department": dept_by_user[r.user_id], "level": r.level.value} for r in risks]
    )

    departments = sorted(set(dept_by_user.values()))
    results = []

    for dept in departments:
        dept_users = [uid for uid, d in dept_by_user.items() if d == dept]
        member_count = len(dept_users)

        if member_count < MIN_GROUP_SIZE:
            results.append(
                schemas.OrgAnalyticsOut(
                    department=dept,
                    average_mood=None,
                    average_phq9=None,
                    average_gad7=None,
                    risk_distribution={"Low": 0, "Moderate": 0, "High": 0, "Critical": 0},
                    member_count=member_count,
                )
            )
            continue

        avg_mood = mood_df.loc[mood_df.department == dept, "mood"].mean() if not mood_df.empty else None
        avg_phq = phq_df.loc[phq_df.department == dept, "score"].mean() if not phq_df.empty else None
        avg_gad = gad_df.loc[gad_df.department == dept, "score"].mean() if not gad_df.empty else None

        distribution = {"Low": 0, "Moderate": 0, "High": 0, "Critical": 0}
        if not risk_df.empty:
            dept_risk = risk_df.loc[risk_df.department == dept]
            counts = dept_risk["level"].value_counts().to_dict()
            for k, v in counts.items():
                distribution[str(k)] = int(v)

        results.append(
            schemas.OrgAnalyticsOut(
                department=dept,
                average_mood=round(avg_mood, 2) if pd.notna(avg_mood) else None,
                average_phq9=round(avg_phq, 2) if pd.notna(avg_phq) else None,
                average_gad7=round(avg_gad, 2) if pd.notna(avg_gad) else None,
                risk_distribution=distribution,
                member_count=member_count,
            )
        )

    return results
