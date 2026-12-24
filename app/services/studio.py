"""Release 5-8: agent orchestrator, lesson projects, simulator, notes RAG.

Deterministic validation ellame Python la; LLM build mattum Gemini/offline.
"""
import math
import re
import uuid

from .interpreter import run_code
from .llm_teacher import ai_build_project

# ---------------- Release 5: Agent orchestrator ----------------
_RUNS: dict[str, dict] = {}


def agent_run(prompt: str, language: str = "tanglish", max_steps: int = 6) -> dict:
    """Planner -> Developer -> Tester -> Debugger -> Reviewer, budget oda.
    Cancel: /api/agent/runs/{id}/cancel flag check ovvoru step munnadiyum."""
    run_id = str(uuid.uuid4())
    run = {"id": run_id, "status": "running", "steps": [], "cancelled": False,
           "budget": {"max_steps": max_steps, "used": 0}}
    _RUNS[run_id] = run

    def step(agent, action, detail):
        if run["cancelled"]:
            run["status"] = "cancelled"
            return False
        if run["budget"]["used"] >= max_steps:
            run["status"] = "budget_exceeded"
            return False
        run["budget"]["used"] += 1
        run["steps"].append({"agent": agent, "action": action, "detail": detail})
        return True

    if not step("Planner Agent", "plan",
                f"Requirement purinjiduchu: {prompt[:120]}. Plan: main.py + README, test oda."):
        return run
    built = ai_build_project(prompt, language)
    if not step("Developer Agent", "build",
                f"{built['name']} — {len(built['files'])} files ({built['engine']})."):
        return run
    main_py = next((f["content"] for f in built["files"] if f["path"] == "main.py"), "")
    test = run_code(main_py, simulated_input=["Test", "10", "yes"])
    if not step("Tester Agent", "test",
                f"main.py run: ok={test['ok']} output={test['output'][:80]!r}"):
        return run
    if not test["ok"]:
        if not step("Debugger Agent", "diagnose",
                    f"Error: {test['error_tanglish']} (line {test['error_line']}). "
                    "Fix suggestion learner ku kaattuvom, code silent-aa maatha maatom."):
            return run
    issues = []
    if "input(" in main_py and "int(input" not in main_py:
        issues.append("input() text varum — number na int() check pannunga")
    if len(main_py.splitlines()) > 120:
        issues.append("File perusu — functions-aa pirikalam")
    if not step("Reviewer Agent", "review",
                "; ".join(issues) if issues else "Code clean, beginner-friendly."):
        return run
    run["status"] = "completed"
    run["project"] = built
    run["test"] = {"ok": test["ok"], "output": test["output"]}
    return run


def agent_cancel(run_id: str) -> dict | None:
    run = _RUNS.get(run_id)
    if run:
        run["cancelled"] = True
        if run["status"] == "running":
            run["status"] = "cancelled"
    return run


def agent_get(run_id: str) -> dict | None:
    return _RUNS.get(run_id)


# ---------------- Release 6: Lesson -> project ----------------
LESSON_PROJECTS = {
    "print": ("Personal Profile App", "Unga peru, city, goal print pannunga.", ["print"]),
    "variables": ("Student Info System", "name, age variables vachu print pannunga.", ["="]),
    "numbers": ("Billing Calculator", "price x quantity total print pannunga.", ["*"]),
    "input": ("Greeting App", "Peru ketu Vanakkam sollunga.", ["input"]),
    "conditions": ("ATM Simulation", "balance check panni allow/deny sollunga.", ["if"]),
    "loops": ("Number Guessing / Table App", "Loop vachu table print pannunga.", ["for"]),
    "functions": ("Calculator App", "add function create panni use pannunga.", ["def", "return"]),
    "lists": ("Shopping List App", "List la items add panni count print pannunga.", ["append", "len"]),
    "strings": ("Name Formatter", "Peru upper/title panni kaattunga.", ["upper"]),
    "dictionaries": ("Contact / Price Book", "Dictionary la rate vachu edukkuradhu.", ["{"]),
    "errors": ("Robust Login", "try/except vachu crash illama handle pannunga.", ["try", "except"]),
    "oop": ("Library System", "Class vachu book object create pannunga.", ["class"]),
    "files": ("Notes App", "Notes list la save panni count kaattunga.", ["append"]),
    "logic": ("Sum Challenge", "Loop vachu total kandupidunga.", ["for"]),
    "arrays": ("Topper Finder", "Marks la biggest kandupidunga.", ["for", "if"]),
    "search_sort": ("Item Finder", "List la item thedunga.", ["for", "=="]),
    "stack_queue": ("Undo Feature", "Stack push/pop vachu undo simulate pannunga.", ["append", "pop"]),
    "big_o": ("Speed Counter", "Loop evlo time run aagudhu count pannunga.", ["for"]),
}


def evaluate_lesson_project(concept: str, code: str) -> dict:
    title, task, required = LESSON_PROJECTS.get(
        concept, ("Mini Project", "Concept use panni chinna program ezhudhunge.", []))
    result = run_code(code, simulated_input=["Mohamed", "10"])
    checks = {
        "runs_without_error": result["ok"],
        "produces_output": bool(result["output"].strip()),
        "uses_concept": all(r in code for r in required) if required else True,
        "has_structure": len([l for l in code.splitlines() if l.strip()]) >= 2,
    }
    score = round(100 * sum(checks.values()) / len(checks))
    return {"project_title": title, "task_tanglish": task, "score": score,
            "checks": checks, "output": result["output"],
            "feedback_tanglish": ("Super! Project ready 🎉" if score == 100 else
                                  "Konjam fix pannunga: " + ", ".join(
                                      k for k, v in checks.items() if not v)),
            "error_tanglish": result["error_tanglish"]}


# ---------------- Release 7: Professional simulator ----------------
SIMULATIONS = [
    {"id": "bug-bill-total", "type": "bug_report", "role": "Client",
     "title": "Bill total thappu varudhu",
     "brief_tanglish": "Shop owner: '2 tea (20 each) + 1 coffee (30) total 70 varanum, "
                       "aana app 50 kaattudhu.' Bug fix panni total print pannunga.",
     "starter_code": "tea = 20\ncoffee = 30\ntotal = tea + coffee\nprint(total)",
     "expected_output": "70"},
    {"id": "feature-discount", "type": "feature_request", "role": "Senior Developer",
     "title": "Discount feature add pannunga",
     "brief_tanglish": "Total 500 ku mela na 10% discount. total=600 ku final print pannunga.",
     "starter_code": "total = 600\n# discount logic inga ezhudhunge\nprint(total)",
     "expected_output": "540"},
    {"id": "bug-loop-count", "type": "failed_test", "role": "Tester",
     "title": "Test fail: 1-5 sum",
     "brief_tanglish": "Expected 15, code 10 kaattudhu. range fix pannunga.",
     "starter_code": "total = 0\nfor i in range(1, 5):\n    total += i\nprint(total)",
     "expected_output": "15"},
    {"id": "client-greeting", "type": "client_requirement", "role": "Client",
     "title": "Customer greeting program",
     "brief_tanglish": "Customer peru ketu 'Vanakkam <peru>' print pannanum. (Test peru: Mohamed)",
     "starter_code": "# inga ezhudhunge",
     "expected_output": "Vanakkam Mohamed"},
]


def evaluate_simulation(sim_id: str, code: str) -> dict | None:
    sim = next((s for s in SIMULATIONS if s["id"] == sim_id), None)
    if not sim:
        return None
    result = run_code(code, simulated_input=["Mohamed"])
    passed = result["ok"] and result["output"].strip() == sim["expected_output"]
    return {"passed": passed, "output": result["output"],
            "expected_output": sim["expected_output"],
            "feedback_tanglish": ("✅ Client happy! Task complete." if passed else
                                  result["error_tanglish"] or
                                  f"Output {result['output']!r} — expected {sim['expected_output']!r}. Marubadiyum paarunga."),
            "xp_award": 20 if passed else 0}


# ---------------- Notes RAG (keyword TF-IDF, pgvector-ready) ----------------
def notes_search(notes_text: str, question: str, top_k: int = 3) -> dict:
    """Notes chunk panni question oda match aagura chunk edukkuradhu.
    pgvector vandha idhe API embedding search-aa maarum."""
    chunks = [c.strip() for c in re.split(r"\n\s*\n|(?<=[.!?])\s+", notes_text) if len(c.strip()) > 20]
    if not chunks:
        chunks = [notes_text.strip()] if notes_text.strip() else []
    q_words = set(re.findall(r"[a-z0-9]+", question.lower()))
    scored = []
    for chunk in chunks:
        words = re.findall(r"[a-z0-9]+", chunk.lower())
        if not words:
            continue
        tf = sum(words.count(w) for w in q_words)
        score = tf / math.sqrt(len(words)) if tf else 0
        scored.append((score, chunk))
    scored.sort(reverse=True)
    hits = [{"chunk": c, "score": round(s, 3)} for s, c in scored[:top_k] if s > 0]
    return {"hits": hits, "engine": "keyword_tfidf",
            "answer_tanglish": (hits[0]["chunk"] if hits else
                                "Notes la indha kelvi ku answer illa — poi solla maaten."),
            "note": "pgvector RAG roadmap; ippo keyword search, source chunk oda."}
