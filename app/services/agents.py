"""12-agent system — deterministic orchestrator + decision log.

Honest note: agents rule-based Python functions, ovvoru decision-um
agent_activity table la log aagum. AI Teacher mattum real LLM (key irundha).
"""
from sqlalchemy.orm import Session

from ..models import AgentActivity

AGENTS = [
    {"name": "Teacher Agent", "job_tanglish": "Lesson solli tharum, Puriyala na vera style la explain pannum", "status": "implemented"},
    {"name": "Error Doctor Agent", "job_tanglish": "Code error enna, yen, epdi fix nu Tanglish la sollum", "status": "implemented"},
    {"name": "Practice Coach Agent", "job_tanglish": "BKT mastery paathu practice/revision schedule pannum", "status": "implemented"},
    {"name": "Planner Agent", "job_tanglish": "Daily minutes vachu innaiku plan podum", "status": "implemented"},
    {"name": "Memory Agent", "job_tanglish": "Learner Digital Twin: profile, mastery, mistakes nyabagam veikum", "status": "implemented"},
    {"name": "Diagnostic Agent", "job_tanglish": "Starting level kandupidikkum", "status": "implemented"},
    {"name": "Example Generator Agent", "job_tanglish": "Interest (shop/bike/food/cricket) vachu example tharum", "status": "implemented"},
    {"name": "Motivation Agent", "job_tanglish": "XP, streak, chinna win celebrate pannum", "status": "implemented"},
    {"name": "Project Mentor Agent", "job_tanglish": "Project ladder + milestones guide pannum", "status": "implemented (ladder), deep mentoring roadmap"},
    {"name": "Interview Coach Agent", "job_tanglish": "Interview kelvi + hint tharum", "status": "implemented (questions), AI feedback via Teacher"},
    {"name": "Revision Agent", "job_tanglish": "Spaced repetition queue maintain pannum", "status": "implemented"},
    {"name": "Safety Agent", "job_tanglish": "Code safe-aa run aaga check pannum, import block pannum", "status": "implemented"},
]


def log_activity(db: Session, learner_id, agent: str, action: str, detail: str = ""):
    row = AgentActivity(learner_id=learner_id, agent=agent, action=action, detail=detail[:500])
    db.add(row)
    db.commit()
    return row
