from datetime import datetime, timedelta

import pandas as pd
from sqlalchemy.orm import Session

from app import models

LOOKBACK_DAYS = 14


def generate_insight(db: Session, user_id: int) -> models.AIInsight:
    since = datetime.utcnow() - timedelta(days=LOOKBACK_DAYS)

    moods = (
        db.query(models.MoodLog)
        .filter(models.MoodLog.user_id == user_id, models.MoodLog.date >= since)
        .order_by(models.MoodLog.date.asc())
        .all()
    )
    journals = (
        db.query(models.Journal)
        .filter(
            models.Journal.user_id == user_id,
            models.Journal.date >= since,
            models.Journal.sentiment_score.isnot(None),
        )
        .order_by(models.Journal.date.asc())
        .all()
    )
    latest_phq = (
        db.query(models.PHQ9Result)
        .filter(models.PHQ9Result.user_id == user_id)
        .order_by(models.PHQ9Result.date.desc())
        .first()
    )
    latest_gad = (
        db.query(models.GAD7Result)
        .filter(models.GAD7Result.user_id == user_id)
        .order_by(models.GAD7Result.date.desc())
        .first()
    )

    lines = []

    if len(moods) >= 2:
        df = pd.DataFrame(
            [{"date": m.date, "mood": m.mood, "stress": m.stress, "sleep": m.sleep} for m in moods]
        )
        mood_change = df["mood"].iloc[-1] - df["mood"].iloc[0]
        if mood_change <= -1:
            lines.append("Over the tracked period your mood has gradually declined.")
        elif mood_change >= 1:
            lines.append("Over the tracked period your mood has been improving.")
        else:
            lines.append("Your mood has stayed relatively stable over the tracked period.")

        stress_series = df["stress"].dropna()
        if len(stress_series) >= 2:
            stress_change = stress_series.iloc[-1] - stress_series.iloc[0]
            if stress_change > 0:
                lines.append("Stress levels have increased recently.")
            elif stress_change < 0:
                lines.append("Stress levels have eased recently.")

        sleep_series = df["sleep"].dropna()
        if len(sleep_series) >= 2:
            sleep_change = sleep_series.iloc[-1] - sleep_series.iloc[0]
            if sleep_change < -0.5:
                lines.append("Sleep quality or duration has decreased.")
            elif sleep_change > 0.5:
                lines.append("Sleep quality or duration has improved.")
    else:
        lines.append("Not enough mood entries yet to identify a trend - keep logging daily.")

    if len(journals) >= 2:
        scores = [j.sentiment_score for j in journals]
        change = scores[-1] - scores[0]
        if change < -0.2:
            lines.append("Journal sentiment has become increasingly negative.")
        elif change > 0.2:
            lines.append("Journal sentiment has become more positive.")

    if latest_phq:
        lines.append(
            f"Your most recent depression screening (PHQ-9) indicates {latest_phq.severity.lower()} symptoms."
        )
    if latest_gad:
        lines.append(
            f"Your most recent anxiety screening (GAD-7) indicates {latest_gad.severity.lower()} symptoms."
        )

    summary = " ".join(lines)

    self_harm_flag = bool(
        latest_phq
        and isinstance(latest_phq.answers, list)
        and len(latest_phq.answers) >= 9
        and latest_phq.answers[8] > 0
    )

    if self_harm_flag:
        recommendation = (
            "You indicated thoughts of self-harm on a recent screening. Please reach out to a "
            "licensed mental health professional or a crisis line right away. In INDIA you can "
            "call or text 14416 (Suicide & Crisis Lifeline). This tool is not a substitute for "
            "professional care."
        )
    elif latest_phq and latest_phq.severity in ("Moderately Severe", "Severe"):
        recommendation = (
            "Consider speaking with a licensed mental health professional soon - your screening "
            "suggests noticeable symptoms."
        )
    elif latest_gad and latest_gad.severity == "Severe":
        recommendation = (
            "Your anxiety screening suggests significant symptoms - consider talking with a professional."
        )
    else:
        recommendation = (
            "Keep up your self-care routine. If these feelings persist or worsen, consider talking "
            "with a trusted person or professional."
        )

    insight = models.AIInsight(user_id=user_id, summary=summary, recommendation=recommendation)
    db.add(insight)
    db.commit()
    db.refresh(insight)
    return insight
