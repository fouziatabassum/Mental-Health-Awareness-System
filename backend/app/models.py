import enum
from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey, DateTime, Text, JSON, Enum as SAEnum
)
from sqlalchemy.orm import relationship

from app.database import Base


class UserRole(str, enum.Enum):
    user = "user"
    admin = "admin"


class RiskLevel(str, enum.Enum):
    low = "Low"
    moderate = "Moderate"
    high = "High"
    critical = "Critical"


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    users = relationship("User", back_populates="organization")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(SAEnum(UserRole), default=UserRole.user, nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    department = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="users")
    mood_logs = relationship("MoodLog", back_populates="user")
    journals = relationship("Journal", back_populates="user")
    phq9_results = relationship("PHQ9Result", back_populates="user")
    gad7_results = relationship("GAD7Result", back_populates="user")
    risk_scores = relationship("RiskScore", back_populates="user")
    insights = relationship("AIInsight", back_populates="user")


class MoodLog(Base):
    __tablename__ = "mood_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    mood = Column(Integer, nullable=False)       # 1 (very low) - 6 (excellent)
    energy = Column(Integer, nullable=True)      # 1-5
    sleep = Column(Float, nullable=True)         # hours
    stress = Column(Integer, nullable=True)      # 1-5
    notes = Column(Text, nullable=True)
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="mood_logs")


class Journal(Base):
    __tablename__ = "journals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    text = Column(Text, nullable=False)
    sentiment_score = Column(Float, nullable=True)    # -1 .. 1 (VADER compound)
    sentiment_label = Column(String, nullable=True)   # Positive / Neutral / Negative
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="journals")


class PHQ9Result(Base):
    __tablename__ = "phq9_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    answers = Column(JSON, nullable=False)   # list of 9 ints, 0-3
    total_score = Column(Integer, nullable=False)
    severity = Column(String, nullable=False)
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="phq9_results")


class GAD7Result(Base):
    __tablename__ = "gad7_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    answers = Column(JSON, nullable=False)   # list of 7 ints, 0-3
    total_score = Column(Integer, nullable=False)
    severity = Column(String, nullable=False)
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="gad7_results")


class RiskScore(Base):
    __tablename__ = "risk_scores"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    score = Column(Float, nullable=False)   # 0-100
    level = Column(SAEnum(RiskLevel), nullable=False)
    breakdown = Column(JSON, nullable=True)
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="risk_scores")


class AIInsight(Base):
    __tablename__ = "ai_insights"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    summary = Column(Text, nullable=False)
    recommendation = Column(Text, nullable=False)
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="insights")
