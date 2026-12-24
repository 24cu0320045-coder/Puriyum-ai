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

LOCAL_ANSWERS = {
    "loop": "Loop na ore velaya pala time seiyuradhu. Example: for i in range(3): print(\"Vanakkam\") "
            "— moonu time print aagum. {analogy}",
    "print": "print() screen la kaattum. Text na quotes: print(\"Vanakkam\"), number na quotes illa: print(20). {analogy}",
    "variable": "Variable na peru vacha box. price = 20, aprom print(price) panna 20 theriyum. {analogy}",
    "input": "input() user kitta kelvi kekkum. name = input(\"Peru enna? \") answer-a name box la save pannum.",
    "function": "Function na peru vacha velai set. def greet(): print(\"Vanakkam\") — greet() koopta velai nadakkum.",
    "list": "List pala value ore variable la: items = [\"tea\", \"coffee\"]. items[0] first item, len(items) count.",
    "if": "if condition true na ulla code, illana else code run aagum. if marks >= 40: print(\"Pass\")",
    "dictionary": "Dictionary peru-value jodi: prices = {\"tea\": 20}. prices[\"tea\"] na 20. "
                  "(Outline lesson — full version varum.)",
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
            "note": "Key irundha real AI Teacher; illana offline tutor (label oda)."}


def _offline_answer(message: str, interest: str) -> dict:
    text = message.lower()
    for keyword, template in LOCAL_ANSWERS.items():
        if keyword in text:
            analogy = ANALOGIES.get(keyword, {}).get(interest, "")
            return {"answer": template.replace("{analogy}", analogy).strip(),
                    "engine": "offline_tutor", "matched_concept": keyword,
                    "label_tanglish": "Offline tutor answer (AI key connect pannala)."}
    return {"answer": "Indha kelvi enakku offline la theriyaadhu — poi solla maaten. "
                      "print, variable, input, if, loop, function, list pathi kelunga, "
                      "illa lesson la Puriyala button use pannunga. "
                      "Full AI Teacher venum na GEMINI_API_KEY set pannanum (deploy guide paarunga).",
            "engine": "offline_tutor", "matched_concept": None,
            "label_tanglish": "Offline tutor answer (AI key connect pannala)."}


def _post_json(url: str, payload: dict, headers: dict) -> dict:
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers}, method="POST")
    with urllib.request.urlopen(request, timeout=settings.llm_timeout_seconds) as resp:
        return json.loads(resp.read().decode("utf-8"))


GEMINI_MODELS = []
for _m in [settings.gemini_model, "gemini-2.5-flash", "gemini-2.0-flash-lite", "gemini-1.5-flash", "gemini-flash-latest"]:
    if _m and _m not in GEMINI_MODELS:
        GEMINI_MODELS.append(_m)
def _gemini_generate(payload: dict) -> str:
    """Model fallback: oru model quota/404 aana adutha free model try pannum."""
    global LAST_PROVIDER_ERROR
    last = None
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            data = _post_json(url, payload, {"x-goog-api-key": settings.gemini_api_key})
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as exc:  # HTTPError code record (key illa)
            code = getattr(exc, "code", type(exc).__name__)
            LAST_PROVIDER_ERROR = f"gemini {model}: {code}"
            last = exc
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
        result["label_tanglish"] = ("AI Teacher ippo connect aagala, offline tutor answer "
                                    "kuduthirukken. Konjam neram kalichu try pannunga.")
    return result


def vision_answer(image_base64: str, mime_type: str, question: str, language: str) -> dict:
    """Gemini Vision (free alternative to paid OCR). Key illana honest label."""
    if not settings.gemini_api_key:
        return {"answer": "Photo explain panna AI key venum — ippo connect pannala. "
                          "Code-a text-aa paste pannunga, explain panren.",
                "engine": "offline_tutor", "label_tanglish": "Vision ippo available illa (key illa)."}
    system = SYSTEM_PROMPT.format(
        language_instruction=LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["tanglish"]),
        interest="general")
    prompt = (question + " Photo la irukkura code/error first exact-aa ezhudhunge, "
              "uncertain character irundha 'confirm pannunga' nu sollunga, invent pannaadhinga. "
              "Apram line by line explain pannunga, oru practice kelvi kudunga.")
    try:
        text = _gemini_generate({"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [
                {"inline_data": {"mime_type": mime_type, "data": image_base64}},
                {"text": prompt}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1000}})
        return {"answer": text,
                "engine": "gemini_vision", "label_tanglish": "AI Vision (Gemini) answer."}
    except Exception:
        return {"answer": "Photo ippo padikka mudiyala. Clear photo try pannunga, "
                          "illa code text paste pannunga.",
                "engine": "offline_tutor", "label_tanglish": "Vision fail — honest fallback."}


def ai_build_project(prompt: str, language: str = "tanglish") -> dict:
    """Build Studio: description -> multi-file Python project (validated JSON).
    AI fail/illa na honest labelled offline template."""
    system = ("You generate small beginner Python projects. Reply ONLY valid JSON: "
              '{"name": str, "description": str, "files": [{"path": "main.py", "content": str}], '
              '"readme": str}. Max 5 files, .py/.md/.txt only, no imports beyond stdlib, '
              "code must run with python main.py, comments simple. "
              + LANGUAGE_INSTRUCTIONS.get(language, LANGUAGE_INSTRUCTIONS["tanglish"]))
    if settings.gemini_api_key:
        try:
            text = _gemini_generate({"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.5, "maxOutputTokens": 3000,
                                     "responseMimeType": "application/json"}})
            data = json.loads(text)
            files = []
            for f in data.get("files", [])[:5]:
                path = str(f.get("path", "")).strip().lstrip("/")
                if ".." in path or not path.endswith((".py", ".md", ".txt")):
                    continue
                files.append({"path": path[:120], "content": str(f.get("content", ""))[:20000]})
            if files:
                return {"name": str(data.get("name", "AI Project"))[:120],
                        "description": str(data.get("description", ""))[:500],
                        "files": files, "readme": str(data.get("readme", ""))[:5000],
                        "engine": "gemini", "label_tanglish": "AI (Gemini) build pannichu."}
        except Exception:
            pass
    safe = prompt.strip()[:80] or "My App"
    return {"name": "Starter: " + safe, "description": prompt[:500],
            "files": [{"path": "main.py", "content":
                       f'# {safe}\n# Offline template — AI connect aana full project varum.\n\n'
                       'def main():\n    print("Vanakkam! Idhu unga project start.")\n'
                       '    name = input("Unga peru enna? ")\n    print("Hello", name)\n\n'
                       'if __name__ == "__main__":\n    main()\n'}],
            "readme": f"# {safe}\n\nRun: `python main.py`\n\nOffline template (AI connect aagala).\n",
            "engine": "offline_template",
            "label_tanglish": "AI ippo connect aagala — offline starter template kuduthirukken."}
