from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app import models

LOOKBACK_DAYS = 30

WEIGHTS = {
    "phq": 0.30,
    "gad": 0.25,
    "mood": 0.15,
    "stress": 0.10,
    "sleep": 0.05,
    "sentiment": 0.15,
}


def _normalize_phq(score: int) -> float:
    return min(score / 27, 1.0)


def _normalize_gad(score: int) -> float:
    return min(score / 21, 1.0)


def _normalize_mood(mood: int) -> float:
    # mood 1 (very low) -> highest risk contribution, mood 6 (excellent) -> none
    return max(0.0, (6 - mood) / 5)


def _normalize_stress(stress: int) -> float:
    return max(0.0, (stress - 1) / 4)


def _normalize_sleep(sleep) -> float:
    if sleep is None:
        return 0.0
    if 7 <= sleep <= 9:
        return 0.0
    deviation = min(abs(sleep - 8), 8)
    return deviation / 8


def _normalize_sentiment(compound: float) -> float:
    # negative sentiment increases risk; positive sentiment contributes nothing
    return max(0.0, -compound)


def compute_risk_score(db: Session, user_id: int) -> models.RiskScore:
    since = datetime.utcnow() - timedelta(days=LOOKBACK_DAYS)

    latest_phq = (
        db.query(models.PHQ9Result)
        .filter(models.PHQ9Result.user_id == user_id, models.PHQ9Result.date >= since)
        .order_by(models.PHQ9Result.date.desc())
        .first()
    )
    latest_gad = (
        db.query(models.GAD7Result)
        .filter(models.GAD7Result.user_id == user_id, models.GAD7Result.date >= since)
        .order_by(models.GAD7Result.date.desc())
        .first()
    )
    latest_mood = (
        db.query(models.MoodLog)
        .filter(models.MoodLog.user_id == user_id)
        .order_by(models.MoodLog.date.desc())
        .first()
    )
    latest_journal = (
        db.query(models.Journal)
        .filter(models.Journal.user_id == user_id, models.Journal.sentiment_score.isnot(None))
        .order_by(models.Journal.date.desc())
        .first()
    )

    breakdown = {}
    weighted_sum = 0.0
    weight_used = 0.0

    if latest_phq:
        v = _normalize_phq(latest_phq.total_score)
        breakdown["phq9"] = round(v * 100, 1)
        weighted_sum += v * WEIGHTS["phq"]
        weight_used += WEIGHTS["phq"]

    if latest_gad:
        v = _normalize_gad(latest_gad.total_score)
        breakdown["gad7"] = round(v * 100, 1)
        weighted_sum += v * WEIGHTS["gad"]
        weight_used += WEIGHTS["gad"]

    if latest_mood:
        v = _normalize_mood(latest_mood.mood)
        breakdown["mood"] = round(v * 100, 1)
        weighted_sum += v * WEIGHTS["mood"]
        weight_used += WEIGHTS["mood"]

        if latest_mood.stress is not None:
            vs = _normalize_stress(latest_mood.stress)
            breakdown["stress"] = round(vs * 100, 1)
            weighted_sum += vs * WEIGHTS["stress"]
            weight_used += WEIGHTS["stress"]

        if latest_mood.sleep is not None:
            vsl = _normalize_sleep(latest_mood.sleep)
            breakdown["sleep"] = round(vsl * 100, 1)
            weighted_sum += vsl * WEIGHTS["sleep"]
            weight_used += WEIGHTS["sleep"]

    if latest_journal:
        v = _normalize_sentiment(latest_journal.sentiment_score)
        breakdown["journal_sentiment"] = round(v * 100, 1)
        weighted_sum += v * WEIGHTS["sentiment"]
        weight_used += WEIGHTS["sentiment"]

    score = (weighted_sum / weight_used) * 100 if weight_used > 0 else 0.0

    # Safety override: PHQ-9 item 9 (index 8) asks about self-harm ideation.
    # Any non-zero answer forces the risk level to at least "High", regardless
    # of the weighted score, so it never gets averaged away.
    self_harm_flag = False
    if latest_phq and isinstance(latest_phq.answers, list) and len(latest_phq.answers) >= 9:
        if latest_phq.answers[8] > 0:
            self_harm_flag = True
            score = max(score, 85.0)

    if score < 25:
        level = models.RiskLevel.low
    elif score < 50:
        level = models.RiskLevel.moderate
    elif score < 75:
        level = models.RiskLevel.high
    else:
        level = models.RiskLevel.critical

    breakdown["self_harm_flag"] = self_harm_flag

    risk = models.RiskScore(
        user_id=user_id,
        score=round(score, 1),
        level=level,
        breakdown=breakdown,
    )
    db.add(risk)
    db.commit()
    db.refresh(risk)
    return risk
