"""API request shapes (Pydantic validation — thappu input reject aagum)."""
from typing import Literal

from pydantic import BaseModel, Field


class LearnerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    language: Literal["tanglish", "tamil", "english"] = "tanglish"
    goal: Literal["job", "college", "project"] = "job"
    interest: Literal["shop", "bike", "food", "cricket", "general"] = "shop"
    daily_minutes: int = Field(default=60, ge=5, le=600)


class DiagnosticSubmit(BaseModel):
    answers: dict[str, int] = Field(max_length=50)  # -1 = theriyaadhu


class PuriyalaRequest(BaseModel):
    lesson_slug: str = Field(max_length=80)
    attempt: int = Field(default=0, ge=0, le=100)
    interest: str = Field(default="shop", max_length=40)
    learner_id: str | None = Field(default=None, max_length=36)


class ExerciseCheck(BaseModel):
    lesson_slug: str = Field(max_length=80)
    code: str = Field(max_length=5000)
    learner_id: str | None = Field(default=None, max_length=36)
    hints_used: int = Field(default=0, ge=0, le=20)


class CodeFeedback(BaseModel):
    code: str = Field(max_length=5000)


class MasteryUpdate(BaseModel):
    learner_id: str = Field(max_length=36)
    concept: str = Field(max_length=80)
    correct: bool
    hints_used: int = Field(default=0, ge=0, le=20)


class TutorChat(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    interest: str = Field(default="shop", max_length=40)
    language: Literal["tanglish", "tamil", "english"] = "tanglish"
    learner_id: str | None = Field(default=None, max_length=36)
    history: list[dict] = Field(default_factory=list, max_length=10)
    conversation_id: str | None = Field(default=None, max_length=36)


class AuthRegister(BaseModel):
    email: str = Field(min_length=5, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(default="", max_length=120)
    learner_id: str | None = Field(default=None, max_length=36)


class AuthLogin(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=128)
    learner_id: str | None = Field(default=None, max_length=36)
