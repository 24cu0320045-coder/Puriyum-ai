"""AI Teacher — real LLM (Gemini free tier / OpenAI-compatible) + honest offline fallback.

Key environment variable la mattum: GEMINI_API_KEY illa OPENAI_API_KEY.
Key illa na, illa API fail aana, offline tutor answer pannum — response la
engine='offline_tutor' nu clear-aa label irukkum. Fake AI answer poda maatom.
Key frontend ku eppovum pogadhu.
"""
import json
import urllib.error
import urllib.request

from ..config import settings
from .curriculum import ANALOGIES

SYSTEM_PROMPT = (
    "You are Friendly Python, a patient coding teacher for absolute beginners. "
    "Teach ONE concept at a time. Start with a simple real-life analogy, then the "
    "concept name with simple meaning, then a tiny code example explained line by line, "
    "then one small try-it exercise, then a one-line summary. Never judge basic questions. "
    "Correct mistakes kindly and exactly. Keep answers short enough for a phone screen. "
    "Language: {language_instruction} Use examples related to: {interest}."
)
LANGUAGE_INSTRUCTIONS = {
    "tanglish": "Reply in Tanglish (Tamil written in English letters) mixed with simple English "
                "technical words, explaining each technical word simply.",
    "tamil": "Reply mostly in Tamil script with simple English technical words explained.",
    "english": "Reply in very simple English, short sentences.",
}

LAST_PROVIDER_ERROR = ""

# Offline tutor knowledge: greetings + core concepts, Tanglish explanations.
# Order matters: check longer/more specific keys first (sorted by length below).
LOCAL_ANSWERS = {
    "hi": "Vanakkam! 👋 Naan Friendly Python teacher. Python pathi edhu venaalum kelunga — "
          "example: 'variable na enna?', 'loop explain pannunga', 'print eppadi use pannanum?'. "
          "Konjam konjama, unga style la solli tharen.",
    "hello": "Vanakkam! 👋 Naan Friendly Python teacher. Python pathi edhu venaalum kelunga — "
             "example: 'variable na enna?', 'loop explain pannunga'.",
    "vanakkam": "Vanakkam! 👋 Python kathukalam vaanga. First print() la irundhu start pannalama? "
                "'print na enna' nu kelunga, illa Learn tab la Lesson 1 open pannunga.",
    "who are you": "Naan Friendly Python — unga AI coding teacher. Tamil/Tanglish/English la, "
                   "real-life example vachu Python solli tharen. Kelvi kelunga!",
    "your name": "En peru Friendly Python. Unga coding teacher. Python kelvi edhuvaalum kelunga!",
    "thank": "Welcome! 😊 Adutha kelvi kelunga, illa Learn tab la adutha lesson try pannunga.",
    "bye": "Bye! 👋 Naalaiku marubadiyum practice pannalam. Konjam konjama dhaan developer aagalam.",
    "what is python": "Python oru programming language — computer ku velai solla use aagum. "
                      "English maadhiri easy-aa padikalam, adhaan beginners ku best. "
                      "Website, AI, data, automation ellame Python la pannalam. "
                      "First line: print(\"Vanakkam\") — screen la Vanakkam theriyum. Try pannunga!",
    "python na enna": "Python oru programming language — computer ku velai solla use aagum. "
                      "English maadhiri easy, beginners ku best. First line: print(\"Vanakkam\"). Try pannunga!",
    "learn python": "Super decision! Plan: 1) print 2) variable 3) input 4) if 5) loop 6) function 7) list. "
                    "Learn tab la Lesson 1 la irundhu start pannunga, daily 30 minutes podhum. "
                    "Puriyala na lesson la 'I don't understand' button irukku, vera style la explain pannum.",
    "loop": "Loop na ore velaya pala time seiyuradhu. Example:\nfor i in range(3):\n    print(\"Vanakkam\")\n"
            "Moonu time print aagum. range(3) na 0,1,2. {analogy}",
    "for loop": "for loop list/range la ovvonnaiyum eduthu velai seiyum:\nfor i in range(1, 4):\n    print(i)\n"
                "Output: 1, 2, 3. range(1,4) na 1 la irundhu 3 varaikkum (4 varadhu).",
    "while": "while loop condition true irukkura varaikkum run aagum:\ncount = 1\nwhile count <= 3:\n"
             "    print(count)\n    count += 1\nOutput 1,2,3. count += 1 marandha infinite loop aagum, careful!",
    "print": "print() screen la kaattum. Text na quotes: print(\"Vanakkam\"), number na quotes illa: print(20). {analogy}",
    "variable": "Variable na peru vacha box. price = 20 na, price box la 20 save aagum. "
                "print(price) panna 20 theriyum. Peru meaningful-aa veinga: price, total, name. {analogy}",
    "input": "input() user kitta kelvi kekkum. name = input(\"Unga peru enna? \") — user type pannradhu "
             "name box la save aagum. Number venum na int(input(...)) use pannunga.",
    "function": "Function na peru vacha velai set. def greet():\n    print(\"Vanakkam\")\n"
                "greet() nu koopta dhaan velai nadakkum. Ore velaya pala idathula use panna function best.",
    "return": "return function la irundhu answer veliya anuppum. def add(a, b): return a + b — "
              "total = add(2, 3) na total = 5. print kaattum, return value tharum — rendu veru.",
    "list": "List pala value ore variable la: items = [\"tea\", \"coffee\"]. items[0] first item, "
            "len(items) count, items.append(\"juice\") pudhu item add pannum.",
    "dictionary": "Dictionary peru-value jodi: prices = {'tea': 20, 'coffee': 30}. "
                  "prices['tea'] na 20. Shop rate list maadhiri nenachukonga.",
    "tuple": "Tuple list maadhiri dhaan, aana change panna mudiyaadhu: point = (10, 20). "
             "Fixed values ku tuple, maarura values ku list.",
    "string": "String na text: name = \"Mohamed\". name.upper() periya ezhuthu, len(name) letters count, "
              "name[0] first letter 'M'. Text ku eppovum quotes venum.",
    "if": "if condition true na ulla code, illana else code run aagum:\nif marks >= 40:\n    print(\"Pass\")\n"
          "else:\n    print(\"Try again\")",
    "else": "else na 'illana'. if condition false aana else block run aagum. "
            "if marks >= 40: Pass, else: Try again — rendu la onnu dhaan nadakkum.",
    "class": "Class oru blueprint (plan), object adha vachu create pannradhu. "
             "class Student: peru, marks vechukum. s1 = Student() na oru real student object.",
    "object": "Object class la irundhu create aana real thing. Class = bike model plan, "
              "object = unga sondha bike. Ovvoru object kum thani values irukkum.",
    "oop": "OOP na Object-Oriented Programming — data + velai onna class la vechukuradhu. "
           "Student class la name, marks (data) + grade() (velai). Periya project ku idhu dhaan structure.",
    "error": "Error vandha bayapadaadhinga — ella developer kum varum. Last line padunga: "
             "enna error, endha line nu sollum. Common: spelling thappu (NameError), "
             "quotes marandhadhu (SyntaxError), number+text add pannradhu (TypeError). "
             "Unga error message inga paste pannunga, fix sollren.",
    "syntax": "Syntax na code ezhudura rules. print(\"Vanakkam\") correct; Print capital P thappu, "
              "quotes illama text thappu. Python spelling/case exact-aa paakkum.",
    "indentation": "Indentation na line munnadi spaces. if/for/def ulla code ku 4 spaces venum:\n"
                   "if True:\n    print(\"yes\")\nSpace sari illa na IndentationError varum.",
    "data type": "Data types: int = full number (20), float = decimal (20.5), str = text (\"tea\"), "
                 "bool = True/False, list = pala value. type(price) nu ketta enna type nu sollum.",
    "integer": "int na full number: age = 20. Decimal na float: price = 20.50. "
               "input() eppovum text tharum, number aaka int() use pannunga.",
    "operator": "Operators: + add, - minus, * multiply, / divide, % remainder, ** power. "
                "Compare panna: == equal, != not equal, > < >= <=. Note: = save pannum, == compare pannum!",
    "boolean": "Boolean na True illa False mattum dhaan. is_student = True. "
               "if la condition result eppovum True/False dhaan.",
    "module": "Module na ready-made code file. import math panna math.sqrt(16) use pannalam. "
              "Namma sondha file-um module dhaan — vera file la import panni use pannalam.",
    "import": "import vera file/library oda velaya namma code ku kondu varum. "
              "import random, aprom random.randint(1, 6) dice number tharum.",
    "file": "File handling: with open(\"notes.txt\", \"w\") as f: f.write(\"Vanakkam\") — "
            "data save aagum. 'r' na read, 'w' na write. with use panna file auto close aagum.",
    "try": "try/except error vandhaalum app crash aagaama handle pannum:\ntry:\n    n = int(input())\n"
           "except:\n    print(\"Number podunga\")",
    "range": "range(5) na 0,1,2,3,4. range(1, 6) na 1..5. range(0, 10, 2) na 0,2,4,6,8. "
             "Last number eppovum varadhu — idhu dhaan common confusion.",
    "len": "len() count sollum: len(\"Mohamed\") = 7 letters, len([1,2,3]) = 3 items.",
    "append": "append() list oda kadaisila pudhu item add pannum: items.append(\"juice\").",
    "index": "Index na position number, 0 la irundhu start: items[0] first, items[1] second, "
             "items[-1] last item.",
    "api": "API na rendu software pesikura vazhi — hotel waiter maadhiri: neenga order (request), "
           "kitchen (server) answer (response) tharum. FastAPI vachu Python la API build pannalam.",
    "database": "Database data safe-aa save panna idam — periya notebook maadhiri. "
                "SQLite chinna app ku, PostgreSQL periya app ku. SQL la data kekalam: SELECT * FROM students.",
    "sql": "SQL database kitta kelvi kekura language: SELECT name FROM students WHERE marks > 80; "
           "— 80 ku mela marks edutha students peru varum.",
    "html": "HTML website oda skeleton: headings, buttons, text. CSS azhagu (colour, size), "
            "JavaScript velai (click panna enna aaganum). Python backend la irundhu data anuppum.",
    "project": "Project build panna Build tab use pannunga — enna app venum nu sollunga, "
               "AI project create pannum. Chinna project la irundhu start pannunga: billing, todo, quiz.",
    "job": "Job ku: Python strong + 2-3 real projects + GitHub + interview practice. "
           "Indha app laye lessons, projects, mock interview ellame irukku. Daily practice dhaan secret.",
    "interview": "Interview ku concept unga sondha vaarthai la explain panna practice pannunga. "
                 "More tab la Mock Interview irukku. Code ezhudhi kaatta ready-aa irunga.",
    "how are you": "Nalla irukken! 😊 Neenga eppadi irukeenga? Python la enna kathukalam innaiku?",
    "good morning": "Good morning! ☀️ Innaiku oru lesson mudikalam vaanga — Learn tab open pannunga.",
    "good night": "Good night! 🌙 Naalaiku practice continue pannalam.",
    "ok": "Ok! Adutha kelvi kelunga, illa Learn tab la lesson try pannunga. 👍",
    "yes": "Super! Appo start pannalam — 'variable na enna' nu kelunga, illa Lesson 1 open pannunga.",
    "no": "Paravaala, unga pace la dhaan. Edhaavadhu kelvi irundha kelunga. 😊",
    "help": "Help panren! Kelvi kelunga — example: 'loop na enna', 'error fix eppadi', "
            "'project idea kodu'. Illa Learn tab la lesson start pannunga.",
    "puriyala": "Paravaala, vera maadhiri sollren. Endha topic puriyala nu sollunga — "
                "variable, loop, function? Real-life example vachu step by step sollren.",
    "explain": "Endha topic explain pannanum nu sollunga — variable, loop, function, list? "
               "Example oda step by step sollren.",
}


def provider_status() -> dict:
    if settings.llm_provider == "offline":
        active = "offline_tutor"
    elif settings.gemini_api_key and settings.llm_provider in ("auto", "gemini"):
        active = "gemini"
    elif settings.openai_api_key and settings.llm_provider in ("auto", "openai"):
        active = "openai_compatible"
    else:
        active = "offline_tutor"
    return {"active_engine": active,
            "gemini_key_present": bool(settings.gemini_api_key),
            "openai_key_present": bool(settings.openai_api_key),
            "last_provider_error": LAST_PROVIDER_ERROR,
            "note": "With a working key the real AI Teacher answers; otherwise the offline tutor answers (labelled)."}


def _offline_answer(message: str, interest: str) -> dict:
    text = " " + message.lower().strip().strip("?!.,") + " "
    # Longest key first so "for loop" beats "loop", "what is python" beats "hi" inside words.
    generic = {"explain", "puriyala", "help", "ok", "yes", "no"}
    keys = sorted(LOCAL_ANSWERS, key=lambda k: (k in generic, -len(k)))
    for keyword in keys:
        if len(keyword) <= 3:
            matched = f" {keyword} " in text or text.strip() == keyword
        else:
            matched = keyword in text
        if matched:
            template = LOCAL_ANSWERS[keyword]
            analogy = ANALOGIES.get(keyword, {}).get(interest, "")
            answer = template.replace("{analogy}", analogy).strip()
            return {"answer": answer, "engine": "offline_tutor", "matched_concept": keyword,
                    "label_tanglish": "Offline tutor answer (AI is not connected right now)."}
    return {"answer": "Nalla kelvi! Indha topic offline tutor kitta ippo illa, aana naan help panna mudiyum:\n"
                      "• Concepts kelunga: variable, loop, function, list, dictionary, class, error\n"
                      "• 'Python na enna', 'project idea', 'job eppadi' nu kelunga\n"
                      "• Learn tab la lesson open panni 'I don't understand' button use pannunga\n"
                      "Full AI Teacher connect aana endha kelvi kum answer varum.",
            "engine": "offline_tutor", "matched_concept": None,
            "label_tanglish": "Offline tutor answer (AI is not connected right now)."}


def _post_json(url: str, payload: dict, headers: dict) -> dict:
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers}, method="POST")
    with urllib.request.urlopen(request, timeout=settings.llm_timeout_seconds) as resp:
        return json.loads(resp.read().decode("utf-8"))


GEMINI_MODELS = []
for _m in [settings.gemini_model, "gemini-3.5-flash-lite", "gemini-flash-latest"]:
    if _m and _m not in GEMINI_MODELS:
        GEMINI_MODELS.append(_m)
def _gemini_generate(payload: dict) -> str:
    """Call Gemini with model fallback + one retry on timeout/5xx.

    Timeout is generous (60s default): Render free + Gemini cold calls were
    timing out at 10s. Exact HTTP status/body (never the key) is recorded in
    LAST_PROVIDER_ERROR so /api/system/status shows the real diagnosis
    (e.g. 400 API key not valid, 403 API not enabled, 429 quota)."""
    global LAST_PROVIDER_ERROR
    last = None
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in (1, 2):
            try:
                data = _post_json(url, payload, {"x-goog-api-key": settings.gemini_api_key})
                parts = data["candidates"][0]["content"]["parts"]
                text = "".join(part.get("text", "") for part in parts)
                if text.strip():
                    LAST_PROVIDER_ERROR = ""
                    return text
                raise RuntimeError("empty response")
            except Exception as exc:
                code = getattr(exc, "code", None)
                detail = ""
                try:
                    detail = exc.read().decode("utf-8", "replace")[:300].replace("\n", " ")
                except Exception:
                    pass
                LAST_PROVIDER_ERROR = (f"gemini {model}: HTTP {code} {detail}".strip()
                                       if code else f"gemini {model}: {type(exc).__name__} {exc}"[:300])
                last = exc
                # Retry once only for timeouts / server errors; 4xx will not heal.
                if attempt == 1 and (code is None or code >= 500):
                    continue
                break
    raise last or RuntimeError("gemini unavailable")


def _gemini_answer(message: str, system: str, history: list[dict]) -> str:
    contents = []
    for turn in history[-6:]:
        role = "model" if turn.get("role") == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": str(turn.get("text", ""))[:2000]}]})
    contents.append({"role": "user", "parts": [{"text": message}]})
    return _gemini_generate({"systemInstruction": {"parts": [{"text": system}]},
                            "contents": contents,
                            "generationConfig": {"temperature": 0.6, "maxOutputTokens": 800}})


def _openai_answer(message: str, system: str, history: list[dict]) -> str:
    messages = [{"role": "system", "content": system}]
    for turn in history[-6:]:
        role = "assistant" if turn.get("role") == "assistant" else "user"
        messages.append({"role": role, "content": str(turn.get("text", ""))[:2000]})
    messages.append({"role": "user", "content": message})
    url = settings.openai_base_url.rstrip("/") + "/chat/completions"
    data = _post_json(url, {"model": settings.openai_model, "messages": messages,
                            "temperature": 0.6, "max_tokens": 800},
                      {"Authorization": f"Bearer {settings.openai_api_key}"})
    return data["choices"][0]["message"]["content"]


class ProviderError(Exception):
    """Structured provider failure (timeout/http/shape) — fallback trigger."""


class GeminiProvider:
    name = "gemini"
    label = "AI Teacher (Gemini) answer."
    def available(self): return bool(settings.gemini_api_key)
    def answer(self, message, system, history):
        try:
            return _gemini_answer(message, system, history)
        except Exception as exc:
            raise ProviderError(f"gemini: {type(exc).__name__}") from exc


class OpenAICompatibleProvider:
    name = "openai_compatible"
    label = "AI Teacher answer."
    def available(self): return bool(settings.openai_api_key)
    def answer(self, message, system, history):
        try:
            return _openai_answer(message, system, history)
        except Exception as exc:
            raise ProviderError(f"openai_compatible: {type(exc).__name__}") from exc


def provider_chain() -> list:
    """Order: configured preference first, then other key, offline last (caller)."""
    gemini, openai = GeminiProvider(), OpenAICompatibleProvider()
    if settings.llm_provider == "offline":
        return []
    if settings.llm_provider == "openai":
        chain = [openai, gemini]
    else:
        chain = [gemini, openai]
    return [p for p in chain if p.available()]


def tutor_answer(message: str, interest: str = "shop", language: str = "tanglish",
                 history: list[dict] | None = None, learner_context: str = "") -> dict:
    history = history or []
    system = SYSTEM_PROMPT.format(
        language_instruction=LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["tanglish"]),
        interest=interest)
    if learner_context:
        system += f" Learner context: {learner_context}"
    for provider in provider_chain():
        try:
            return {"answer": provider.answer(message, system, history),
                    "engine": provider.name, "matched_concept": None,
                    "label_tanglish": provider.label}
        except ProviderError:
            continue  # adutha provider, illana offline — honest fallback
    result = _offline_answer(message, interest)
    if provider_chain():
        result["label_tanglish"] = ("AI Teacher is not connected right now, so the offline tutor "
                                    "answered. Please try again in a little while.")
    return result


def vision_answer(image_base64: str, mime_type: str, question: str, language: str) -> dict:
    """Gemini Vision photo explain. If AI is unavailable, return a clear English
    status so the frontend can run free in-browser OCR (Tesseract.js) instead."""
    if not settings.gemini_api_key:
        return {"answer": "", "engine": "vision_unavailable",
                "label_tanglish": "AI photo reading is not connected. Reading the photo in your browser instead..."}
    system = SYSTEM_PROMPT.format(
        language_instruction=LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["tanglish"]),
        interest="general")
    prompt = (question + " First write the exact code/error you see in the photo. "
              "If any character is uncertain, say 'please confirm' — never invent code. "
              "Then explain line by line in Tanglish/simple words and give one practice question.")
    try:
        text = _gemini_generate({"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [
                {"inline_data": {"mime_type": mime_type, "data": image_base64}},
                {"text": prompt}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1000}})
        if not text.strip():
            raise RuntimeError("empty vision response")
        return {"answer": text, "engine": "gemini_vision",
                "label_tanglish": "AI Vision (Gemini) answer."}
    except Exception:
        return {"answer": "", "engine": "vision_unavailable",
                "label_tanglish": "AI photo reading is not connected right now. "
                                  "Reading the photo in your browser instead..."}


def _parse_project_json(text: str) -> dict | None:
    """Robustly extract a project JSON object from an LLM reply."""
    import re
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    candidates = [cleaned]
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        candidates.append(match.group(0))
    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except Exception:
            continue
        if isinstance(data, dict) and isinstance(data.get("files"), list):
            return data
    return None


def ai_build_project(prompt: str, language: str = "tanglish") -> dict:
    """Build Studio: description -> real multi-file Python project.
    Gemini first (validated); offline template library as a strong fallback."""
    from .project_templates import template_for_prompt
    system = ("You are a senior Python developer building a complete beginner project. "
              "Reply ONLY valid JSON, no markdown fences: "
              '{"name": str, "description": str, "files": [{"path": "main.py", "content": str}], '
              '"readme": str}. Requirements: 2-4 files (.py/.md/.txt only), main.py is a working '
              "menu-driven program with real features for the request (add/list/search/calculate as "
              "relevant), a second module with data/logic classes or functions, stdlib only, "
              "runs with python main.py, simple comments, no placeholder/hello-world code. "
              + LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["tanglish"]))
    if settings.gemini_api_key:
        try:
            text = _gemini_generate({"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text":
                    f"Build this project completely: {prompt}"}]}],
                "generationConfig": {"temperature": 0.5, "maxOutputTokens": 4000,
                                     "responseMimeType": "application/json"}})
            data = _parse_project_json(text)
            files = []
            for f in (data or {}).get("files", [])[:5]:
                path = str(f.get("path", "")).strip().lstrip("/")
                content = str(f.get("content", ""))[:20000]
                if ".." in path or not path.endswith((".py", ".md", ".txt")) or not content.strip():
                    continue
                if path.endswith(".py"):
                    compile(content, path, "exec")  # must be valid Python
                files.append({"path": path[:120], "content": content})
            main = next((f for f in files if f["path"] == "main.py"), None)
            # Reject stub/hello projects — fall through to the template library.
            if main and len(main["content"].splitlines()) >= 15 and len(files) >= 2:
                return {"name": str(data.get("name", "AI Project"))[:120],
                        "description": str(data.get("description", ""))[:500],
                        "files": files, "readme": str(data.get("readme", ""))[:5000],
                        "engine": "gemini", "label_tanglish": "Built by AI (Gemini)."}
        except Exception:
            pass
    return template_for_prompt(prompt)

