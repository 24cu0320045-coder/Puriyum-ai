"""Bayesian Knowledge Tracing (BKT) — Phase 1 implemented, simple version.

Tanglish explanation:
Ovvoru concept-kum learner-ku evlo theriyum nu oru probability P(L) vechirukom.
Answer correct/wrong paathu, Bayes rule vachu andha probability update panrom.

Parameters (standard BKT):
  P(L0) prior      = 0.10  start la theriyum chance
  P(T)  learn      = 0.15  oru practice la kathukura chance
  P(G)  guess      = 0.20  theriyaama correct solla chance
  P(S)  slip       = 0.10  therinjum thappu panna chance

Correct answer:
  P(L|correct) = P(L)(1-P(S)) / [P(L)(1-P(S)) + (1-P(L))P(G)]
Wrong answer:
  P(L|wrong)   = P(L)P(S)     / [P(L)P(S)     + (1-P(L))(1-P(G))]
Aprom learning transition:
  P(L') = P(L|obs) + (1 - P(L|obs)) * P(T)

Hint use panna, correct answer oda weight kammi (guess chance adhigam nu treat).
Phase 6 la indha parameters real student data vachu fit pannalam (scikit-learn).
"""
from datetime import datetime, timedelta, timezone

P_LEARN = 0.15
P_GUESS = 0.20
P_SLIP = 0.10
P_PRIOR = 0.10
MASTERY_THRESHOLD = 0.85


def bkt_update(p_known: float, correct: bool, hints_used: int = 0) -> float:
    p = min(max(p_known, 0.01), 0.99)
    guess = min(P_GUESS + 0.15 * max(hints_used, 0), 0.60)
    if correct:
        posterior = p * (1 - P_SLIP) / (p * (1 - P_SLIP) + (1 - p) * guess)
    else:
        posterior = p * P_SLIP / (p * P_SLIP + (1 - p) * (1 - guess))
    learned = posterior + (1 - posterior) * P_LEARN
    return round(min(max(learned, 0.01), 0.99), 4)


def revision_due(p_known: float, now: datetime | None = None) -> datetime:
    """Spaced repetition: mastery kammi na seekiram revision, adhigam na late."""
    now = now or datetime.now(timezone.utc)
    if p_known < 0.40:
        days = 1
    elif p_known < 0.70:
        days = 3
    elif p_known < MASTERY_THRESHOLD:
        days = 7
    else:
        days = 21
    return now + timedelta(days=days)


def difficulty_for(p_known: float) -> str:
    """Adaptive difficulty: mastery base panni next question level."""
    if p_known < 0.40:
        return "easy"
    if p_known < 0.75:
        return "medium"
    return "hard"
