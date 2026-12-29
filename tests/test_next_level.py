"""Next-level round: 30/30 playable, safe math import, richer interpreter."""
from app.services.curriculum import LESSONS, PLAYABLE_LESSONS, OUTLINE_LESSONS
from app.services.interpreter import run_code, line_feedback
from app.services.questions import QUESTIONS


def test_all_30_lessons_playable_with_exercise_and_hints():
    assert len(LESSONS) == 30 and len(PLAYABLE_LESSONS) == 30 and OUTLINE_LESSONS == []
    for lesson in PLAYABLE_LESSONS:
        assert lesson["exercise"] and lesson["exercise"]["prompt"], lesson["slug"]
        assert lesson["hints"] and lesson["code_example"], lesson["slug"]


def test_every_lesson_example_actually_runs():
    for lesson in PLAYABLE_LESSONS:
        result = run_code(lesson["code_example"],
                          (lesson["exercise"] or {}).get("simulated_input"))
        assert result["ok"], (lesson["slug"], result)


def test_safe_math_import_only():
    assert run_code("import math\nprint(math.sqrt(25))")["output"] == "5.0"
    assert run_code("from math import ceil\nprint(ceil(4.2))")["output"] == "5"
    assert run_code("import os\nprint(1)")["ok"] is False
    assert run_code("from os import path\nprint(1)")["ok"] is False
    assert line_feedback("import math\nprint(math.sqrt(4))")["syntax_ok"] is True
    assert line_feedback("import os")["syntax_ok"] is False


def test_richer_interpreter_builtins_and_methods():
    assert run_code("print(sorted([3, 1, 2]))")["output"] == "[1, 2, 3]"
    assert run_code("print(sum([1, 2, 3]), min([5, 2]), max([5, 2]))")["output"] == "6 2 5"
    assert run_code("x = [1, 2, 3]\nprint(x[0:2])")["output"] == "[1, 2]"
    assert run_code("print('tea' in ['tea', 'coffee'])")["output"] == "True"
    assert run_code("print(', '.join(['tea', 'coffee']))")["output"] == "tea, coffee"
    assert run_code("for i in range(10):\n    if i == 2:\n        break\n    print(i)")["output"] == "0\n1"
    assert run_code("break")["ok"] is False


def test_question_bank_covers_new_concepts():
    concepts = {q["concept"] for q in QUESTIONS}
    for concept in ("modules", "html", "css", "javascript", "sql", "git", "deployment"):
        assert concept in concepts
