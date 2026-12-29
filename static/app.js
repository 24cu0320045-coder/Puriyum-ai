"use strict";
const $ = (id) => document.getElementById(id);
const store = {
  get learnerId() { return localStorage.getItem("puriyum_learner_id"); },
  set learnerId(v) { localStorage.setItem("puriyum_learner_id", v); },
  get profile() { try { return JSON.parse(localStorage.getItem("puriyum_profile") || "null"); } catch { return null; } },
  set profile(v) { localStorage.setItem("puriyum_profile", JSON.stringify(v)); },
  get token() { return localStorage.getItem("puriyum_token"); },
  set token(v) { v ? localStorage.setItem("puriyum_token", v) : localStorage.removeItem("puriyum_token"); },
  get account() { try { return JSON.parse(localStorage.getItem("puriyum_account") || "null"); } catch { return null; } },
  set account(v) { v ? localStorage.setItem("puriyum_account", JSON.stringify(v)) : localStorage.removeItem("puriyum_account"); },
};
let chatHistory = [];
let currentLesson = null;
let puriyalaAttempt = 0;
let hintsShown = 0;
let diagAnswers = {};
let allLessons = [];
const doneLessons = () => { try { return new Set(JSON.parse(localStorage.getItem("fp_done_lessons") || "[]")); } catch { return new Set(); } };
const markDone = (slug) => { const d = doneLessons(); d.add(slug); localStorage.setItem("fp_done_lessons", JSON.stringify([...d])); };

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (store.token) headers.Authorization = "Bearer " + store.token;
  const res = await fetch(path, { ...options, headers });
  if (!res.ok) {
    let msg = "Server error. Please try again.";
    try { msg = (await res.json()).detail || msg; } catch {}
    throw new Error(msg);
  }
  return res.json();
}
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function show(view) {
  for (const v of ["onboarding", "diagnostic", "home", "learn", "teacher", "build", "more"])
    $("view-" + v).hidden = v !== view;
  document.querySelectorAll("#tabbar button").forEach((b) =>
    b.classList.toggle("active", b.dataset.view === view));
  window.scrollTo(0, 0);
}
document.querySelectorAll("#tabbar button").forEach((b) =>
  b.addEventListener("click", () => { show(b.dataset.view); if (b.dataset.view === "home") loadDashboard(); if (b.dataset.view === "build") loadBuildProjects(); }));

function speak(text) {
  if (!("speechSynthesis" in window)) {
    alert("Voice read-aloud is not available in this browser.");
    return;
  }
  speechSynthesis.cancel();
  const clean = text.replace(/[*_`#]/g, "");
  const utter = new SpeechSynthesisUtterance(clean.slice(0, 600));
  utter.lang = /[\u0B80-\u0BFF]/.test(clean) ? "ta-IN" : "en-IN";
  utter.rate = 0.92;
  speechSynthesis.speak(utter);
}

// ---------- Onboarding + diagnostic ----------
$("ob-start").addEventListener("click", async () => {
  const name = $("ob-name").value.trim();
  if (!name) { alert("Please enter your name"); return; }
  try {
    const learner = await api("/api/learners", { method: "POST", body: JSON.stringify({
      name, language: $("ob-language").value, interest: $("ob-interest").value,
      goal: $("ob-goal").value, daily_minutes: Number($("ob-minutes").value) }) });
    store.learnerId = learner.id; store.profile = learner;
    await loadDiagnostic();
  } catch (e) { alert(e.message); }
});

async function loadDiagnostic() {
  const data = await api("/api/diagnostic");
  $("diag-note").textContent = data.note_tanglish;
  diagAnswers = {};
  $("diag-questions").innerHTML = data.questions.map((q) => `
    <div class="card" style="box-shadow:none;background:transparent;padding:8px 0">
      <p><strong>${esc(q.question)}</strong></p>
      ${q.options.map((o, i) => `<button class="q-option" data-q="${q.id}" data-i="${i}">${esc(o)}</button>`).join("")}
      <button class="q-option" data-q="${q.id}" data-i="-1">I don't know 🤷</button>
    </div>`).join("");
  document.querySelectorAll(".q-option").forEach((b) => b.addEventListener("click", () => {
    diagAnswers[b.dataset.q] = Number(b.dataset.i);
    document.querySelectorAll(`.q-option[data-q="${b.dataset.q}"]`)
      .forEach((x) => x.classList.toggle("selected", x === b));
  }));
  show("diagnostic");
}

$("diag-submit").addEventListener("click", async () => {
  try {
    const result = await api(`/api/learners/${store.learnerId}/diagnostic`,
      { method: "POST", body: JSON.stringify({ answers: diagAnswers }) });
    alert(result.message_tanglish);
    enterApp();
  } catch (e) { alert(e.message); }
});

// ---------- Home / dashboard ----------
async function loadDashboard() {
  if (!store.learnerId) return;
  try {
    const d = await api(`/api/learners/${store.learnerId}/dashboard`);
    store.profile = d.learner;
    $("home-greeting").textContent = `Welcome, ${d.learner.name} 👋`;
    $("home-plan").textContent = d.today_plan_tanglish;
    $("stat-xp").textContent = d.learner.xp;
    $("stat-streak").textContent = d.learner.streak_days;
    $("stat-level").textContent = d.learner.level;
    $("xpBadge").hidden = false;
    $("xpBadge").textContent = `⭐ ${d.learner.xp} XP · 🔥 ${d.learner.streak_days}`;
    $("revision-list").innerHTML = d.revision_queue.length
      ? d.revision_queue.map((r) => `<p>📌 <strong>${esc(r.concept)}</strong> — mastery ${r.mastery_percent}%
          ${r.lesson_slug ? `<button class="secondary" onclick="openLesson('${r.lesson_slug}')">Revise</button>` : ""}</p>`).join("")
      : `<p class="muted">Nothing due yet. Finish a lesson and it will appear here.</p>`;
    $("mastery-list").innerHTML = d.mastery.length
      ? d.mastery.map((m) => `<div class="mastery-row"><span><b>${esc(m.concept)}</b><span>${m.mastery_percent}%</span></span>
          <div class="bar"><i style="width:${m.mastery_percent}%"></i></div></div>`).join("")
      : `<p class="muted">Mastery appears after the level check / lessons.</p>`;
  } catch { /* offline — cached UI kaattum */ }
}
$("home-continue").addEventListener("click", () => { show("learn"); });

// ---------- Lessons ----------
async function loadLessons() {
  const data = await api("/api/lessons");
  allLessons = data.lessons;
  renderLessons("");
}
function renderLessons(filter) {
  const done = doneLessons();
  const q = (filter || "").toLowerCase();
  const shown = allLessons.map((l, i) => ({ ...l, n: i + 1 }))
    .filter((l) => !q || (l.title + " " + l.stage + " " + l.concept).toLowerCase().includes(q));
  const pct = Math.round((done.size / Math.max(allLessons.length, 1)) * 100);
  $("lesson-list").innerHTML = `<h2>30 Lessons — Zero to Developer</h2>
    <div class="card" style="padding:14px">
      <p style="margin:0 0 8px"><strong>${done.size}/${allLessons.length} lessons done</strong> · ${pct}%</p>
      <div class="bar"><i style="width:${pct}%"></i></div>
      <input id="lesson-search" type="search" placeholder="🔍 Search lessons — loop, SQL, Git..."
        value="${esc(filter || "")}" aria-label="Search lessons" style="margin-top:12px">
    </div>` + (shown.length ? shown.map((l) => `
    <button class="lesson-item" onclick="openLesson('${l.slug}')">
      <span>${done.has(l.slug) ? "✅" : "▶️"} ${l.n}. ${esc(l.title)}<small>${esc(l.stage)}</small></span>
      <span class="badge ${l.status}">${l.status === "playable" ? "▶ Playable" : "Outline"}</span>
    </button>`).join("") : `<p class="muted">No lesson found. Try: loop, list, SQL, Git.</p>`);
  const search = $("lesson-search");
  search.addEventListener("input", () => {
    const pos = search.selectionStart;
    renderLessons(search.value);
    const again = $("lesson-search"); again.focus(); again.setSelectionRange(pos, pos);
  });
}

window.openLesson = async function (slug) {
  show("learn");
  const interest = store.profile?.interest || "shop";
  const lesson = await api(`/api/lessons/${slug}?interest=${interest}`);
  currentLesson = lesson; puriyalaAttempt = 0; hintsShown = 0;
  $("lesson-list").hidden = true;
  const d = $("lesson-detail");
  d.hidden = false;
  d.innerHTML = `
    <button class="secondary" onclick="backToLessons()">← Lessons</button>
    <div class="card">
      <h2>${esc(lesson.title)}</h2>
      <span class="badge ${lesson.status}">${lesson.status === "playable" ? "Playable lesson" : "Outline lesson"}</span>
      <p>${esc(lesson.explain_tanglish)}</p>
      ${lesson.analogy ? `<p>💡 ${esc(lesson.analogy)}</p>` : ""}
      ${lesson.code_example ? `<pre>${esc(lesson.code_example)}</pre>` : ""}
      ${lesson.common_mistakes?.length ? `<p><strong>Common mistakes:</strong></p><ul>${
        lesson.common_mistakes.map((m) => `<li>${esc(m)}</li>`).join("")}</ul>` : ""}
      <button class="secondary" id="btn-voice">🔊 Listen</button>
      <button class="secondary" id="btn-puriyala">😕 I don't understand — explain differently</button>
      <button class="secondary" onclick="practiceQuestion('${lesson.concept}')">❓ Practice question</button>
      <div id="puriyala-box"></div><div id="practice-box"></div>
      <div class="mermaid">flowchart LR\n  A[Understand concept] --> B[See example] --> C[You try] --> D{Understood?}\n  D -- No --> E[Explain in another style] --> B\n  D -- Yes --> F[Next lesson]</div>
    </div>
    ${lesson.exercise ? `
    <div class="card">
      <h3>Your turn — try it ✍️</h3>
      <p>${esc(lesson.exercise.prompt)}</p>
      <div class="editor-wrap" id="editor-wrap">
        <div id="line-numbers"><div>1</div></div>
        <textarea id="code-editor" spellcheck="false" autocapitalize="off" autocomplete="off"
          placeholder="Write your code here..."></textarea>
      </div>
      <p class="muted" id="editor-hint">As you type, line colours change: green = good structure, red = mistake.</p>
      <button class="secondary" id="btn-example">📋 Put example in editor</button>
      <button class="secondary" id="btn-hint">Show hint</button>
      <div id="hint-box"></div>
      <button class="primary" id="btn-check" style="margin-top:12px">Run & Check ▶</button>
      <div id="exercise-result"></div>
    </div>` : `
    <div class="card"><p>This is an outline lesson — the full exercise is coming in an update. Ask about this topic in the <strong>Teacher</strong> tab.</p></div>`}`;
  $("btn-voice").addEventListener("click", () =>
    speak(lesson.title + ". " + lesson.explain_tanglish + " " + (lesson.analogy || "")));
  $("btn-puriyala").addEventListener("click", puriyala);
  if (lesson.exercise) {
    $("code-editor").addEventListener("input", debounce(editorFeedback, 350));
    $("btn-hint").addEventListener("click", () => {
      const hints = currentLesson.hints || [];
      if (hintsShown < hints.length) {
        $("hint-box").innerHTML += `<div class="feedback info">💡 ${esc(hints[hintsShown])}</div>`;
        hintsShown++;
      } else $("hint-box").innerHTML += `<div class="feedback info">No more hints — look at the example again.</div>`;
    });
    $("btn-check").addEventListener("click", checkExercise);
    $("btn-example").addEventListener("click", () => {
      $("code-editor").value = currentLesson.code_example || "";
      editorFeedback(); $("code-editor").focus();
    });
  }
  window.scrollTo(0, 0); renderMermaid();
};
window.backToLessons = function () {
  $("lesson-detail").hidden = true; $("lesson-list").hidden = false;
};

async function puriyala() {
  const result = await api("/api/puriyala", { method: "POST", body: JSON.stringify({
    lesson_slug: currentLesson.slug, attempt: puriyalaAttempt,
    interest: store.profile?.interest || "shop", learner_id: store.learnerId }) });
  puriyalaAttempt++;
  $("puriyala-box").innerHTML = `<div class="feedback info">${esc(result.explanation_tanglish)}
    <br><small>Style: ${esc(result.style)}${result.more_alternatives_available ? " · Press again for another explanation style" : ""}</small></div>
    <button class="secondary" onclick="speakPuriyala()">🔊 Listen</button>`;
  window._puriyalaText = result.explanation_tanglish;
}
window.speakPuriyala = () => speak(window._puriyalaText || "");

function debounce(fn, ms) { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; }

async function editorFeedback() {
  const code = $("code-editor").value;
  const lineCount = code.split("\n").length;
  $("line-numbers").innerHTML = Array.from({ length: lineCount }, (_, i) => `<div>${i + 1}</div>`).join("");
  if (!code.trim()) { $("editor-wrap").className = "editor-wrap"; return; }
  try {
    const fb = await api("/api/code/feedback", { method: "POST", body: JSON.stringify({ code }) });
    const nums = $("line-numbers").children;
    for (const line of fb.lines) {
      const el = nums[line.line - 1];
      if (!el) continue;
      el.className = line.status === "error" ? "err" : line.status === "warning" ? "warn" : "good";
      el.title = line.hint_tanglish;
    }
    const firstBad = fb.lines.find((l) => l.status === "error" || l.status === "warning");
    $("editor-wrap").className = "editor-wrap " + (fb.syntax_ok && !firstBad ? "ok" : "bad");
    $("editor-hint").textContent = firstBad
      ? `Line ${firstBad.line}: ${firstBad.hint_tanglish}` : fb.summary_tanglish;
  } catch { /* offline */ }
}

async function checkExercise() {
  const code = $("code-editor").value;
  const box = $("exercise-result");
  try {
    const r = await api("/api/exercises/check", { method: "POST", body: JSON.stringify({
      lesson_slug: currentLesson.slug, code, learner_id: store.learnerId, hints_used: hintsShown }) });
    box.innerHTML = `<div class="feedback ${r.correct ? "good" : "bad"}">
      ${r.output ? `Output:\n${esc(r.output)}\n\n` : ""}${esc(r.feedback_tanglish)}
      ${r.mastery ? `\nMastery: ${r.mastery.mastery_percent}%` : ""}</div>`;
    if (r.correct) {
      markDone(currentLesson.slug); loadDashboard();
      const idx = allLessons.findIndex((l) => l.slug === currentLesson.slug);
      const next = allLessons[idx + 1];
      if (next) box.innerHTML += `<button class="primary" style="margin-top:12px"
        onclick="openLesson('${next.slug}')">Next lesson: ${esc(next.title)} →</button>`;
      else box.innerHTML += `<p><strong>🎉 All 30 lessons done! You are ready for Build Studio + interview prep.</strong></p>`;
    }
  } catch (e) { box.innerHTML = `<div class="feedback bad">${esc(e.message)}</div>`; }
}

// ---------- Teacher chat ----------
function addMsg(text, who, label) {
  const div = document.createElement("div");
  div.className = "msg " + who;
  div.textContent = text;
  if (label) { const s = document.createElement("small"); s.textContent = label; div.appendChild(s); }
  if (who === "teacher") {
    const b = document.createElement("button");
    b.className = "secondary"; b.textContent = "🔊 Listen";
    b.addEventListener("click", () => speak(text));
    div.appendChild(document.createElement("br")); div.appendChild(b);
  }
  $("chat-log").appendChild(div);
  $("chat-log").scrollTop = $("chat-log").scrollHeight;
}
async function sendChat() {
  const input = $("chat-input");
  const message = input.value.trim();
  if (!message) return;
  input.value = "";
  addMsg(message, "user");
  const typing = document.createElement("div");
  typing.className = "msg teacher typing"; typing.textContent = "Teacher is thinking…";
  $("chat-log").appendChild(typing); $("chat-send").disabled = true;
  try {
    const r = await api("/api/tutor/chat", { method: "POST", body: JSON.stringify({
      message, interest: store.profile?.interest || "shop",
      language: store.profile?.language || "tanglish",
      learner_id: store.learnerId, history: chatHistory.slice(-6), conversation_id: window._conversationId || null }) });
    if (r.conversation_id) window._conversationId = r.conversation_id;
    addMsg(r.answer, "teacher", r.label_tanglish);
    chatHistory.push({ role: "user", text: message }, { role: "assistant", text: r.answer });
  } catch (e) { addMsg("Could not connect: " + e.message, "teacher"); }
  finally { typing.remove(); $("chat-send").disabled = false; $("chat-input").focus(); }
}
$("chat-send").addEventListener("click", sendChat);
$("chat-input").addEventListener("keydown", (e) => { if (e.key === "Enter") sendChat(); });

// ---------- More ----------
async function loadMore() {
  try {
    const [projects, interview, agents, status] = await Promise.all([
      api("/api/projects"), api("/api/interview"), api("/api/agents"), api("/api/system/status")]);
    $("projects-list").innerHTML = projects.projects.map((p) => `
      <details><summary>Level ${p.level}: ${esc(p.title)}</summary>
      <p>${esc(p.description_tanglish)}</p><p class="muted">Skills: ${p.skills.map(esc).join(", ")}</p>
      <ol>${p.milestones.map((m) => `<li>${esc(m)}</li>`).join("")}</ol></details>`).join("");
    $("interview-list").innerHTML = interview.questions.map((q) => `
      <details><summary>[${esc(q.topic)}] ${esc(q.question)}</summary>
      <p class="muted">Hint: ${esc(q.hint_tanglish)}</p></details>`).join("");
    $("agents-list").innerHTML = agents.agents.map((a) =>
      `<p><strong>${esc(a.name)}</strong> — ${esc(a.job_tanglish)} <span class="muted">(${esc(a.status)})</span></p>`).join("");
    $("status-note").textContent = "AI Teacher engine: " + status.llm.active_engine +
      ". Outline lessons: " + status.outline_lessons.length + " (full exercises coming).";
    $("teacher-label").textContent = status.llm.active_engine === "offline_tutor"
      ? "Offline tutor mode — ask anything, explanations in Tanglish."
      : "AI Teacher ready — ask in Tanglish, Tamil or English.";
  } catch { /* offline */ }
}

// ---------- Boot ----------
function enterApp() {
  $("tabbar").hidden = false;
  show("home");
  loadDashboard(); loadLessons(); loadMore();
}
if (store.learnerId) enterApp(); else show("onboarding");

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js").catch(() => {});
}

// ---------- Account (Release 1) ----------
function renderAccount() {
  const acc = store.account;
  $("account-status").textContent = acc
    ? `Logged in as ${acc.email} — your progress is linked to your account.`
    : "Log in to keep your progress on any phone.";
  $("account-form").hidden = !!acc;
  $("auth-logout").hidden = !acc;
  $("auth-delete").hidden = !acc;
}
async function authAction(kind) {
  const email = $("auth-email").value.trim(), password = $("auth-password").value;
  if (!email || !password) { alert("Enter email + password"); return; }
  try {
    const r = await api(`/api/auth/${kind}`, { method: "POST", body: JSON.stringify({
      email, password, display_name: store.profile?.name || "", learner_id: store.learnerId }) });
    store.token = r.token; store.account = r.user;
    if (r.learner) { store.learnerId = r.learner.id; store.profile = r.learner; }
    renderAccount(); loadDashboard(); loadChatHistory();
    alert(kind === "register" ? "Account ready! Progress linked ✅" : "Welcome back! Logged in ✅");
  } catch (e) { alert(e.message); }
}
$("auth-login").addEventListener("click", () => authAction("login"));
$("auth-register").addEventListener("click", () => authAction("register"));
$("auth-logout").addEventListener("click", async () => {
  try { await api("/api/auth/logout", { method: "POST" }); } catch {}
  store.token = null; store.account = null; renderAccount();
});
async function loadChatHistory() {
  if (!store.learnerId && !store.token) return;
  try {
    const data = await api(`/api/conversations?learner_id=${store.learnerId || ""}`);
    if (!data.conversations.length) return;
    $("chat-history-bar").innerHTML = `<button class="secondary" id="btn-history">🕘 Previous chats (${data.conversations.length})</button>`;
    $("btn-history").addEventListener("click", async () => {
      const conv = await api(`/api/conversations/${data.conversations[0].id}?learner_id=${store.learnerId || ""}`);
      window._conversationId = conv.id;
      $("chat-log").innerHTML = ""; chatHistory = [];
      for (const m of conv.messages) {
        addMsg(m.text, m.role === "user" ? "user" : "teacher");
        chatHistory.push({ role: m.role, text: m.text });
      }
    });
  } catch { /* offline */ }
}
renderAccount(); loadChatHistory();

// ---------- Release 2: voice-ask + Mermaid + practice question ----------
$("chat-mic").addEventListener("click", () => {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { alert("Voice ask is not available in this browser. Use the keyboard mic (🎤) instead."); return; }
  const rec = new SR();
  rec.lang = store.profile?.language === "tamil" ? "ta-IN" : "en-IN";
  rec.onresult = (e) => { $("chat-input").value = e.results[0][0].transcript; sendChat(); };
  rec.onerror = () => alert("Could not hear that — please try again or type.");
  rec.start();
});
async function renderMermaid() {
  if (!window.mermaid) {
    try { await new Promise((res, rej) => { const sc = document.createElement("script");
      sc.src = "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js";
      sc.onload = res; sc.onerror = rej; document.head.appendChild(sc); });
      mermaid.initialize({ startOnLoad: false, theme: "default" });
    } catch { return; }
  }
  for (const el of document.querySelectorAll(".mermaid:not([data-done])")) {
    el.dataset.done = "1";
    try { const { svg } = await mermaid.render("mm" + Math.random().toString(36).slice(2), el.textContent); el.innerHTML = svg; }
    catch { /* diagram fail na text apdiye irukkum */ }
  }
}
window.practiceQuestion = async function (concept) {
  const box = $("practice-box");
  if (!store.learnerId) { box.innerHTML = "<p>Please finish onboarding first.</p>"; return; }
  const q = await api("/api/assessments/generate", { method: "POST",
    body: JSON.stringify({ learner_id: store.learnerId, concept }) });
  box.innerHTML = `<p><strong>${esc(q.question)}</strong></p>` + q.options.map((o, i) =>
    `<button class="q-option" data-i="${i}">${esc(o)}</button>`).join("");
  box.querySelectorAll(".q-option").forEach((b) => b.addEventListener("click", async () => {
    const r = await api("/api/assessments/submit", { method: "POST", body: JSON.stringify({
      learner_id: store.learnerId, question_id: q.question_id,
      selected: Number(b.dataset.i), order: q.order }) });
    box.innerHTML = `<div class="feedback ${r.correct ? "good" : "bad"}">${r.correct ? "✅ Correct! +5 XP" : "❌ Not quite — let's learn"} — ${esc(r.explain_tanglish)} Mastery ${r.mastery.mastery_percent}%</div>
      <button class="secondary" onclick="practiceQuestion('${concept}')">Next question →</button>`;
    loadDashboard();
  }));
};

// ---------- Release 3: photo explain + Pyodide ----------
async function ocrPhotoInBrowser(file) {
  // Free OCR fallback (Tesseract.js CDN) — works even when the AI key is down.
  if (!window.Tesseract) {
    await new Promise((res, rej) => { const sc = document.createElement("script");
      sc.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js";
      sc.onload = res; sc.onerror = rej; document.head.appendChild(sc); });
  }
  const { data } = await Tesseract.recognize(file, "eng");
  return (data.text || "").trim();
}
$("photo-send").addEventListener("click", async () => {
  const file = $("photo-input").files[0];
  const box = $("photo-result");
  if (!file) { alert("Please select a photo first"); return; }
  if (file.size > 4500000) { alert("Keep the photo under 4.5 MB"); return; }
  box.innerHTML = "<p>Reading your photo… please wait</p>";
  const b64 = await new Promise((res) => { const r = new FileReader();
    r.onload = () => res(r.result.split(",")[1]); r.readAsDataURL(file); });
  try {
    const r = await api("/api/understand/image", { method: "POST", body: JSON.stringify({
      image_base64: b64, mime_type: file.type, learner_id: store.learnerId,
      language: store.profile?.language || "tanglish" }) });
    if (r.engine === "gemini_vision" && r.answer) {
      box.innerHTML = `<div class="feedback info">${esc(r.answer)}<br><small>${esc(r.label_tanglish)}</small></div>`;
      return;
    }
    // AI vision unavailable -> free browser OCR, then line-by-line explanation.
    box.innerHTML = "<p>AI photo reading is not connected — reading the photo in your browser (free OCR)…</p>";
    const text = await ocrPhotoInBrowser(file);
    if (!text) {
      box.innerHTML = `<div class="feedback bad">Could not read text from this photo. `
        + `Please take a clear, straight photo with good light, or paste the code as text in the Teacher tab.</div>`;
      return;
    }
    const ex = await api("/api/understand/code", { method: "POST", body: JSON.stringify({
      code: text, learner_id: store.learnerId, language: store.profile?.language || "tanglish" }) });
    box.innerHTML = `<p><strong>Code read from your photo</strong> (please check it matches):</p>`
      + `<pre>${esc(text)}</pre>`
      + `<div class="feedback ${ex.ok ? "info" : "bad"}">${esc(ex.answer)}<br><small>${esc(ex.label_tanglish || "")}</small></div>`;
  } catch (e) {
    box.innerHTML = `<div class="feedback bad">Photo reading failed: ${esc(e.message)}. `
      + `Please try a clear photo, or paste the code as text in the Teacher tab.</div>`;
  }
});
let pyodideReady = null;
$("pyodide-run").addEventListener("click", async () => {
  const out = $("pyodide-out");
  try {
    if (!pyodideReady) {
      out.textContent = "Loading Python (first time only)...";
      await new Promise((res, rej) => { const sc = document.createElement("script");
        sc.src = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js";
        sc.onload = res; sc.onerror = rej; document.head.appendChild(sc); });
      pyodideReady = await loadPyodide();
    }
    let text = "";
    pyodideReady.setStdout({ batched: (t) => { text += t + "\n"; } });
    pyodideReady.setStderr({ batched: (t) => { text += t + "\n"; } });
    await pyodideReady.runPythonAsync($("pyodide-code").value);
    out.textContent = text || "(no output)";
  } catch (e) { out.textContent = "Error: " + e.message; }
});


// ---------- Release 4: Build Studio ----------
let buildProject = null, buildFile = null, monacoEditor = null;
async function loadBuildProjects() {
  const box = $("build-projects");
  if (!store.learnerId) { box.innerHTML = "<p class='muted'>Please finish onboarding first.</p>"; return; }
  box.innerHTML = "<p class='muted'>Loading…</p>";
  try {
    const data = await api(`/api/build/projects?learner_id=${store.learnerId}`);
    box.innerHTML = data.projects.length ? data.projects.map((p) =>
      `<button class="lesson-item" onclick="openBuildProject('${p.id}')">
        <span>📁 ${esc(p.name)}<small>${p.file_count} files</small></span><span class="badge playable">Open</span>
      </button>`).join("")
      : "<p class='muted'>No projects yet. Ask the AI to build one, or create your own 👆</p>";
  } catch (e) { box.innerHTML = `<p class='muted'>Could not load: ${esc(e.message)}</p>`; }
}
window.openBuildProject = async function (id) {
  const p = await api(`/api/build/projects/${id}?learner_id=${store.learnerId}`);
  buildProject = p; buildFile = p.files[0]?.path || null;
  $("build-editor-card").hidden = false;
  $("build-project-name").textContent = "📁 " + p.name;
  renderBuildFiles(); showBuildFile();
  $("build-editor-card").scrollIntoView({ behavior: "smooth" });
};
function renderBuildFiles() {
  $("build-files").innerHTML = buildProject.files.map((f) =>
    `<button class="secondary ${f.path === buildFile ? "selected" : ""}" onclick="selectBuildFile('${esc(f.path)}')">${esc(f.path)}</button>`).join(" ");
}
window.selectBuildFile = function (path) { saveEditorToMemory(); buildFile = path; renderBuildFiles(); showBuildFile(); };
function currentBuildContent() { return buildProject.files.find((f) => f.path === buildFile)?.content || ""; }
function editorValue() { return monacoEditor ? monacoEditor.getValue() : $("build-code").value; }
function saveEditorToMemory() {
  const f = buildProject?.files.find((x) => x.path === buildFile);
  if (f) f.content = editorValue();
}
async function showBuildFile() {
  const content = currentBuildContent();
  $("build-code").value = content;
  // Monaco lazy-load; fail na textarea dhaan (honest fallback)
  if (!monacoEditor && !window._monacoFailed) {
    try {
      await new Promise((res, rej) => { const sc = document.createElement("script");
        sc.src = "https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs/loader.js";
        sc.onload = res; sc.onerror = rej; document.head.appendChild(sc); });
      require.config({ paths: { vs: "https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs" } });
      await new Promise((res) => require(["vs/editor/editor.main"], res));
      $("monaco-wrap").hidden = false; $("build-code").hidden = true;
      monacoEditor = monaco.editor.create($("monaco-editor"),
        { value: content, language: "python", theme: "vs-dark", minimap: { enabled: false },
          fontSize: 14, automaticLayout: true, wordWrap: "on" });
      return;
    } catch { window._monacoFailed = true; $("build-status").textContent = "Monaco could not load — using the simple editor."; }
  }
  if (monacoEditor) monacoEditor.setValue(content);
}
$("build-save").addEventListener("click", async () => {
  if (!buildProject || !buildFile) return;
  saveEditorToMemory();
  $("build-status").textContent = "Saving…";
  try {
    buildProject = await api(`/api/build/projects/${buildProject.id}/files`,
      { method: "PUT", body: JSON.stringify({ learner_id: store.learnerId, path: buildFile, content: editorValue() }) });
    $("build-status").textContent = "✅ Saved";
  } catch (e) { $("build-status").textContent = "Save failed: " + e.message; }
});
$("build-run").addEventListener("click", async () => {
  const out = $("build-out"); out.textContent = "Loading / running Python…";
  try {
    if (!pyodideReady) {
      await new Promise((res, rej) => { const sc = document.createElement("script");
        sc.src = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js";
        sc.onload = res; sc.onerror = rej; document.head.appendChild(sc); });
      pyodideReady = await loadPyodide();
    }
    let text = "";
    pyodideReady.setStdout({ batched: (t) => { text += t + "\n"; } });
    pyodideReady.setStderr({ batched: (t) => { text += t + "\n"; } });
    pyodideReady.setStdin({ stdin: () => prompt("The program is asking for input:") || "" });
    await pyodideReady.runPythonAsync(editorValue());
    out.textContent = text || "(no output)";
  } catch (e) { out.textContent = "Error: " + e.message; }
});
$("build-add-file").addEventListener("click", async () => {
  const path = prompt("File name (example: helper.py)");
  if (!path) return;
  try {
    buildProject = await api(`/api/build/projects/${buildProject.id}/files`,
      { method: "PUT", body: JSON.stringify({ learner_id: store.learnerId, path, content: "# new file\n" }) });
    buildFile = path; renderBuildFiles(); showBuildFile();
  } catch (e) { alert(e.message); }
});
$("build-export").addEventListener("click", () => {
  window.location = `/api/build/projects/${buildProject.id}/export?learner_id=${store.learnerId}`;
});
$("build-delete").addEventListener("click", async () => {
  if (!confirm(`Delete project "${buildProject.name}" permanently?`)) return;
  await api(`/api/build/projects/${buildProject.id}?learner_id=${store.learnerId}`, { method: "DELETE" });
  buildProject = null; $("build-editor-card").hidden = true; loadBuildProjects();
});
$("new-project-btn").addEventListener("click", async () => {
  const name = $("new-project-name").value.trim();
  if (!name) { alert("Enter a project name"); return; }
  const p = await api("/api/build/projects", { method: "POST",
    body: JSON.stringify({ learner_id: store.learnerId, name }) });
  $("new-project-name").value = ""; await loadBuildProjects(); openBuildProject(p.id);
});
$("ai-build-btn").addEventListener("click", async () => {
  const promptText = $("ai-build-prompt").value.trim();
  if (promptText.length < 3) { alert("Tell the AI what to build"); return; }
  $("ai-build-btn").disabled = true;
  $("ai-build-status").textContent = "🤖 Building your project… this can take 20-40 seconds";
  try {
    const p = await api("/api/build/ai", { method: "POST", body: JSON.stringify({
      learner_id: store.learnerId, prompt: promptText, language: store.profile?.language || "tanglish" }) });
    $("ai-build-status").textContent = "✅ " + p.label_tanglish;
    await loadBuildProjects(); openBuildProject(p.id);
  } catch (e) { $("ai-build-status").textContent = "Build failed: " + e.message; }
  finally { $("ai-build-btn").disabled = false; }
});

// ---------- Account deletion (Play Store requirement) ----------
$("auth-delete").addEventListener("click", async () => {
  const password = prompt("Enter your password to confirm. Your account and all data will be permanently deleted!");
  if (!password) return;
  if (!confirm("Really delete? This cannot be undone.")) return;
  try {
    const r = await api("/api/me", { method: "DELETE", body: JSON.stringify({ password }) });
    store.token = null; store.account = null;
    localStorage.removeItem("puriyum_learner_id"); localStorage.removeItem("puriyum_profile");
    alert(r.note_tanglish); location.reload();
  } catch (e) { alert(e.message); }
});


// ---------- Mobile OTP (Firebase Phone Auth) ----------
let _confirmation = null, _firebaseAuth = null;
async function initOtp() {
  try {
    const cfg = await api("/api/config");
    if (!cfg.firebase.configured) {
      $("otp-status").textContent = "📱 " + cfg.otp_note_tanglish;
      $("auth-otp-send").disabled = true;
      return;
    }
    const [{ initializeApp }, authMod] = await Promise.all([
      import("https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js"),
      import("https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js")]);
    const app = initializeApp(cfg.firebase);
    _firebaseAuth = { auth: authMod.getAuth(app), ...authMod };
    _firebaseAuth.verifier = new authMod.RecaptchaVerifier(_firebaseAuth.auth, "recaptcha-box", { size: "invisible" });
    $("otp-status").textContent = "Enter your mobile number to get an OTP SMS.";
  } catch { $("otp-status").textContent = "OTP could not load — please use email login."; }
}
$("auth-otp-send").addEventListener("click", async () => {
  if (!_firebaseAuth) { alert("OTP setup is pending — please use email login."); return; }
  let phone = $("auth-phone").value.trim().replace(/\s+/g, "");
  if (/^\d{10}$/.test(phone)) phone = "+91" + phone;
  if (!/^\+\d{10,15}$/.test(phone)) { alert("Enter your mobile number with +91"); return; }
  $("auth-otp-send").disabled = true;
  try {
    _confirmation = await _firebaseAuth.signInWithPhoneNumber(_firebaseAuth.auth, phone, _firebaseAuth.verifier);
    $("otp-code-row").hidden = false; $("auth-otp-verify").hidden = false;
    $("otp-status").textContent = "OTP SMS sent 📩 Enter the code.";
  } catch (e) { $("otp-status").textContent = "Could not send OTP: " + e.message; }
  finally { $("auth-otp-send").disabled = false; }
});
$("auth-otp-verify").addEventListener("click", async () => {
  if (!_confirmation) return;
  try {
    const cred = await _confirmation.confirm($("auth-otp").value.trim());
    const idToken = await cred.user.getIdToken();
    const r = await api("/api/auth/phone", { method: "POST",
      body: JSON.stringify({ id_token: idToken, learner_id: store.learnerId }) });
    store.token = r.token; store.account = r.user;
    if (r.learner) { store.learnerId = r.learner.id; store.profile = r.learner; }
    renderAccount(); loadDashboard(); loadChatHistory();
    alert("Welcome! Logged in with mobile OTP ✅");
  } catch (e) { alert("OTP is wrong or expired. Please try again."); }
});
initOtp();


// ---------- Release 5-8 UI: simulator, portfolio, trace, notes ----------
async function loadSimulations() {
  try {
    const data = await api("/api/simulations");
    $("sim-list").innerHTML = data.simulations.map((s) =>
      `<button class="lesson-item" onclick="openSim('${s.id}')"><span>${esc(s.title)}
       <small>${esc(s.role)} · ${esc(s.type)}</small></span><span class="badge playable">Start</span></button>`).join("");
    window._sims = data.simulations;
  } catch { /* offline */ }
}
window.openSim = function (id) {
  const s = window._sims.find((x) => x.id === id);
  $("sim-box").innerHTML = `<p>${esc(s.brief_tanglish)}</p>
    <textarea id="sim-code" rows="6" spellcheck="false">${esc(s.starter_code)}</textarea>
    <button class="primary" id="sim-submit">Submit</button><div id="sim-result"></div>`;
  $("sim-submit").addEventListener("click", async () => {
    const r = await api(`/api/simulations/${id}/submit`, { method: "POST",
      body: JSON.stringify({ learner_id: store.learnerId, code: $("sim-code").value }) });
    $("sim-result").innerHTML = `<div class="feedback ${r.passed ? "good" : "bad"}">${esc(r.feedback_tanglish)}</div>`;
    if (r.passed) loadDashboard();
  });
};
$("portfolio-load").addEventListener("click", async () => {
  const p = await api(`/api/portfolio?learner_id=${store.learnerId}`);
  $("portfolio-box").innerHTML =
    `<p><strong>${esc(p.learner.name)}</strong> · ⭐ ${p.learner.xp} XP · 🔥 ${p.learner.streak_days} days</p>
     <p>Projects: ${p.projects.length} · Strong: ${p.strong_concepts.map(esc).join(", ") || "in progress"}</p>
     <ul>${p.resume_bullets.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
     <p class="muted">${esc(p.next_steps_tanglish)}</p>`;
});
$("trace-run").addEventListener("click", async () => {
  const r = await api("/api/code/trace", { method: "POST",
    body: JSON.stringify({ code: $("trace-code").value }) });
  $("trace-out").innerHTML = r.steps.map((s, i) =>
    `<p>Step ${i + 1} · Line ${s.line} · ${esc(JSON.stringify(s.variables))}${s.output_so_far ? " · Output: " + esc(s.output_so_far) : ""}</p>`).join("")
    + `<div class="feedback ${r.ok ? "good" : "bad"}">Final output: ${esc(r.output || "—")} ${esc(r.error_tanglish || "")}</div>`;
});
$("notes-search").addEventListener("click", async () => {
  try {
    const r = await api("/api/notes/search", { method: "POST", body: JSON.stringify({
      notes_text: $("notes-text").value, question: $("notes-q").value }) });
    $("notes-out").innerHTML = `<div class="feedback info">${esc(r.answer_tanglish)}<br><small>${esc(r.note)}</small></div>`;
  } catch (e) { $("notes-out").innerHTML = `<div class="feedback bad">${esc(e.message)}</div>`; }
});
loadSimulations();
