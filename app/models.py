"""Database tables.

Learner isolation: ovvoru learner-kum oru random public_id (UUID) irukku.
Browser adha save panni ovvoru request-oda anuppum. Password illa, email illa.
Ella record-um learner_id vachu scope aagum — oru learner innoru learner
data paaka mudiyaadhu.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


def _now():
    return datetime.now(timezone.utc)


class Learner(Base):
    __tablename__ = "learners"

    id = Column(Integer, primary_key=True, index=True)
    public_id = Column(String(36), unique=True, index=True, nullable=False,
                       default=lambda: str(uuid.uuid4()))
    name = Column(String(120), nullable=False)
    language = Column(String(20), default="tanglish")   # tanglish|tamil|english
    goal = Column(String(40), default="job")            # job|college|project
    interest = Column(String(40), default="shop")       # shop|bike|food|cricket|general
    daily_minutes = Column(Integer, default=60)
    level = Column(String(30), default="zero")          # zero|beginner|intermediate
    xp = Column(Integer, default=0)
    streak_days = Column(Integer, default=1)
    last_active_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=_now)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=True)

    mastery = relationship("ConceptMastery", back_populates="learner", cascade="all, delete-orphan")
    attempts = relationship("Attempt", back_populates="learner", cascade="all, delete-orphan")
    activity = relationship("AgentActivity", back_populates="learner", cascade="all, delete-orphan")


class ConceptMastery(Base):
    """BKT state per learner per concept."""
    __tablename__ = "concept_mastery"

    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer, ForeignKey("learners.id"), index=True, nullable=False)
    concept = Column(String(80), index=True, nullable=False)
    p_known = Column(Float, default=0.10)
    attempts = Column(Integer, default=0)
    correct = Column(Integer, default=0)
    last_practised_at = Column(DateTime, default=_now)
    next_revision_at = Column(DateTime, nullable=True)

    learner = relationship("Learner", back_populates="mastery")


class Attempt(Base):
    __tablename__ = "attempts"

    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer, ForeignKey("learners.id"), index=True, nullable=True)
    lesson_slug = Column(String(80), index=True)
    concept = Column(String(80), index=True)
    code = Column(Text, default="")
    correct = Column(Boolean, default=False)
    hints_used = Column(Integer, default=0)
    error_type = Column(String(60), default="")
    created_at = Column(DateTime, default=_now)

    learner = relationship("Learner", back_populates="attempts")


class AgentActivity(Base):
    __tablename__ = "agent_activity"

    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer, ForeignKey("learners.id"), index=True, nullable=True)
    agent = Column(String(60), index=True)
    action = Column(String(120))
    detail = Column(Text, default="")
    created_at = Column(DateTime, default=_now)

    learner = relationship("Learner", back_populates="activity")


class User(Base):
    """Release 1: email+password account. Learner progress claim panna mudiyum."""
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(254), unique=True, index=True, nullable=False)
    password_hash = Column(String(300), nullable=False)  # pbkdf2_sha256$iter$salt$hash
    display_name = Column(String(120), default="")
    phone = Column(String(20), unique=True, index=True, nullable=True)  # Firebase OTP
    created_at = Column(DateTime, default=_now)
    last_login_at = Column(DateTime, nullable=True)


class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(Integer, primary_key=True, index=True)
    public_id = Column(String(36), unique=True, index=True, nullable=False,
                       default=lambda: str(uuid.uuid4()))
    learner_id = Column(Integer, ForeignKey("learners.id"), index=True, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=True)
    title = Column(String(200), default="AI Teacher chat")
    created_at = Column(DateTime, default=_now)
    updated_at = Column(DateTime, default=_now)


class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), index=True, nullable=False)
    role = Column(String(20), nullable=False)  # user|assistant
    text = Column(Text, nullable=False)
    engine = Column(String(40), default="")
    created_at = Column(DateTime, default=_now)


class QuestionExposure(Base):
    """Dynamic question engine: kelvi repeat aagaama track pannum."""
    __tablename__ = "question_exposure"
    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer, ForeignKey("learners.id"), index=True, nullable=False)
    question_id = Column(String(40), index=True, nullable=False)
    concept = Column(String(80), index=True)
    correct = Column(Boolean, nullable=True)
    created_at = Column(DateTime, default=_now)


class BuildProject(Base):
    """Release 4 Build Studio project. Owner = learner (account claim apramum)."""
    __tablename__ = "build_projects"
    id = Column(Integer, primary_key=True, index=True)
    public_id = Column(String(36), unique=True, index=True, nullable=False,
                       default=lambda: str(uuid.uuid4()))
    learner_id = Column(Integer, ForeignKey("learners.id"), index=True, nullable=False)
    name = Column(String(160), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=_now)
    updated_at = Column(DateTime, default=_now)


class BuildFile(Base):
    __tablename__ = "build_files"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("build_projects.id"), index=True, nullable=False)
    path = Column(String(200), nullable=False)
    content = Column(Text, default="")
    updated_at = Column(DateTime, default=_now)
