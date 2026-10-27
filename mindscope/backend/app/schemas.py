from datetime import datetime
from typing import Optional, List, Dict

from pydantic import BaseModel, EmailStr, Field, conlist

from app.models import UserRole, RiskLevel


# ---------------- Auth ----------------

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=6)
    role: UserRole = UserRole.user
    organization_name: Optional[str] = None   # required if role == admin (creates a new org)
    organization_id: Optional[int] = None      # optional if role == user (joins existing org)
    department: Optional[str] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    organization_id: Optional[int]
    department: Optional[str]

    class Config:
        from_attributes = True


# ---------------- Mood ----------------

class MoodLogIn(BaseModel):
    mood: int = Field(ge=1, le=6)
    energy: Optional[int] = Field(default=None, ge=1, le=5)
    sleep: Optional[float] = Field(default=None, ge=0, le=24)
    stress: Optional[int] = Field(default=None, ge=1, le=5)
    notes: Optional[str] = None


class MoodLogOut(MoodLogIn):
    id: int
    date: datetime

    class Config:
        from_attributes = True


# ---------------- Journal ----------------

class JournalIn(BaseModel):
    text: str = Field(min_length=1)


class JournalOut(BaseModel):
    id: int
    text: str
    sentiment_score: Optional[float]
    sentiment_label: Optional[str]
    date: datetime

    class Config:
        from_attributes = True


# ---------------- Assessments ----------------

class AssessmentIn(BaseModel):
    answers: conlist(int, min_length=9, max_length=9)


class GAD7In(BaseModel):
    answers: conlist(int, min_length=7, max_length=7)


class AssessmentOut(BaseModel):
    id: int
    answers: List[int]
    total_score: int
    severity: str
    date: datetime

    class Config:
        from_attributes = True


# ---------------- Risk ----------------

class RiskOut(BaseModel):
    id: int
    score: float
    level: RiskLevel
    breakdown: Optional[Dict] = None
    date: datetime

    class Config:
        from_attributes = True


# ---------------- Insight ----------------

class InsightOut(BaseModel):
    id: int
    summary: str
    recommendation: str
    date: datetime

    class Config:
        from_attributes = True


# ---------------- Organization ----------------

class OrgAnalyticsOut(BaseModel):
    department: str
    average_mood: Optional[float] = None
    average_phq9: Optional[float] = None
    average_gad7: Optional[float] = None
    risk_distribution: Dict[str, int]
    member_count: int
