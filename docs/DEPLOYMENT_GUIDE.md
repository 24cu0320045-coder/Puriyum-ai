# Puriyum AI Deploy Guide — Sondha Link Create Pannunga

Simple English + Tanglish notes. Total time: **30–45 minutes** first time.
Cost: **₹0** start la (free tiers). Laptop la panna easy; phone la-yum mudiyum,
aana GitHub push ku laptop better.

> **Mukkiyam:** API key-a yaarukum anuppaadhinga, screenshot la kaattaadhinga,
> GitHub la podaadhinga. Key = unga veetu saavi maadhiri.

---

## Step 1: GitHub account + repo + push

GitHub na code save panra idam (Google Drive maadhiri, aana code ku).

1. `github.com` open panni **Sign up** — email, password, username
   (e.g. `mohamed-ismail`). Email verify pannunga.
2. Login aanadhum mela right **+** → **New repository**.
3. Repository name: `puriyum-ai` · **Public** select pannunga
   (portfolio ku public nalladhu) · vera edhuvum tick pannaadhinga →
   **Create repository**.
4. Laptop la terminal open panni (Windows: search "cmd" illa "PowerShell";
   Mac: Terminal), indha commands ovvonna run pannunga.
   `YOUR-USERNAME` idathula unga GitHub username podunga:

```bash
cd puriyum-ai-standalone
git init
git add .
git commit -m "Puriyum AI standalone app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/puriyum-ai.git
git push -u origin main
```

Git install pannala na `git-scm.com` la irundhu install pannunga.
Push pannum podhu GitHub login kekkum — browser la login pannunga.

**Check:** GitHub repo page refresh panna ella file-um theriyanum.
`.env` file theriya koodadhu (adhu dhaan correct — `.gitignore` block pannum).

---

## Step 2: Free Gemini API key (AI Teacher ku)

1. `aistudio.google.com` open pannunga, unga Google account la login pannunga.
2. Left side **Get API key** → **Create API key** → **Create API key in new project**.
3. Key varum (`AIza...` nu start aagum). **Copy panni safe idathula veinga**
   (notes app private note). Yaarukum anuppaadhinga!
4. Free tier limit irukku (daily requests limit) — start ku podhum.
   Limit mudinja AI Teacher offline tutor mode ku pogum, app crash aagaadhu.

---

## Step 3: Render la deploy (sondha link)

Render na app-a internet la podura service. Free tier irukku.

1. `render.com` → **Get Started** → **GitHub** vachu sign up pannunga
   (adhe GitHub account). Render ku repo access **Allow** pannunga.
2. Dashboard la **New +** → **Blueprint**.
3. Unga `puriyum-ai` repo select pannunga → **Connect**.
   Render `render.yaml` padichu automatic-aa kaattum:
   web service `puriyum-ai` + free PostgreSQL `puriyum-db`.
4. **GEMINI_API_KEY** kekkum idathula Step 2 key paste pannunga.
5. **Apply / Create** press pannunga. Build start aagum — 3–6 minutes aagum.
   Logs la `Your service is live` varum varaikkum wait pannunga.
6. Mela unga link theriyum: `https://puriyum-ai-xxxx.onrender.com`
   **Idhu dhaan unga sondha link!** Open panni test pannunga:
   onboarding → diagnostic → oru lesson → Teacher kelvi.
7. Link-a friends ku WhatsApp la anuppalam. Avangalukku Muse login thevai illa,
   avanga progress avangalukku separate.

Code update panna: laptop la change → `git add .` → `git commit -m "..."` →
`git push`. Render automatic-aa pudhu version deploy pannum.

### Vercel pathi note

Vercel frontend/static ku super, aana indha app Python backend + database oda
irukku — adhaan Render better fit. Vercel la panna backend separate deploy pannanum,
complicated. Ippo Render dhaan correct choice.

---

## Step 4: Phone la install (app maadhiri)

**iPhone (Safari la unga link open pannunga):**
Share button (⬆ box la arrow) → keezha scroll → **Add to Home Screen** → **Add**.
Home screen la Puriyum AI icon varum, app maadhiri open aagum.

**Android (Chrome la link open pannunga):**
⋮ menu → **Install app** (illa **Add to Home screen**) → **Install**.

Friends kum idhe steps sollunga.

---

## Free tier limits — honest-aa (Dec 2026 check panna info, maaralam)

- **Sleep:** 15 minutes yaarum use pannala na app thoongidum. Adutha person
  open pannum podhu **~1 minute** load aagum. Idhu free tier normal dhaan.
  Demo/interview munaadi neenga oru time link open panni "wake up" pannidunga.
- **Database expiry (mukkiyam!):** Render free PostgreSQL **30 days la expire**
  aagum, aprom 14 days grace, aprom data delete. So:
  - Deploy panna date note pannunga, **25th day calendar reminder** veinga.
  - Approm options: paid DB upgrade (chinna cost), illa pudhu free DB create panni
    `DATABASE_URL` maathuradhu (progress reset aagum), illa Neon/Supabase free
    PostgreSQL use panradhu (expiry illa; avanga connection string-a Render
    Environment la `DATABASE_URL` aa paste panna podhum).
- **Hours:** Month ku 750 free hours — oru app ku podhum.
- **Gemini free:** daily limit irukku; adhigam users vandha limit mudiyum,
  appo offline tutor answer pannum (app work aagum, AI mattum illa).

Users perusa vandha dhaan paid plan thevai. Start la ₹0.

---

## Problem vandha?

| Problem | Solution |
|---|---|
| Build fail | Render → service → **Logs** paarunga; error line copy panni Muse kitta kelunga |
| Link open aaga late | Sleep la irundhu wake aagudhu, 1 minute wait pannunga |
| AI Teacher offline nu soludhu | Render → Environment la `GEMINI_API_KEY` correct-aa irukka check pannunga, aprom **Manual Deploy → Deploy latest commit** |
| Progress kaanaam | Browser data clear panna learner id pogum (ippo login system illa). Adhe browser use pannunga |
| `git push` error | GitHub login correct-aa? Repo name/username spelling check pannunga |

---

## Adutha steps (deploy aanadhum)

1. Link-a 2–3 friends ku anuppi feedback kelunga.
2. GitHub repo README la live link + screenshot add pannunga (portfolio).
3. Database expiry reminder veinga (Step 3 note paarunga).
4. Outline lessons onnu onna playable aakkalam — Muse kitta kelunga.

## Release 1 update (2026-12-25)
New env vars (Render → puriyum-ai → Environment): `JWT_SECRET` (long random string, recommended), `SENTRY_DSN` (optional). DB migration is additive only (new tables users/conversations/messages + learners.user_id) — existing progress preserved automatically on deploy.

## ⚠️ Database migration before ~20 Jan 2027 (Mohamed action, BLOCKED on account)
Render free Postgres expires ~30 days from 24 Dec 2026. Steps:
1. neon.tech → sign up (GitHub) → Create project `puriyum-ai` → copy connection string.
2. Render dashboard → puriyum-ai → Environment → set `DATABASE_URL` to Neon string (keep old value noted for rollback) → Save (auto-redeploy).
3. Verify https://puriyum-ai.onrender.com/api/health and login. Note: old data does not auto-copy — do this before real students accumulate, or ask Muse for pg_dump/restore help.
Alembic note: current migrations are additive create_all + column checks in app/database.py; adopt Alembic when schema changes become non-additive.

## Mobile OTP — Firebase Phone Auth setup (Mohamed, free, ~5 min)
1. https://console.firebase.google.com -> Add project -> name `friendly-python` (Analytics off ok)
2. Build -> Authentication -> Get started -> Sign-in method -> **Phone** -> Enable -> Save
3. Project settings (gear) -> Your apps -> Web app `</>` -> register `friendly-python-web` -> copy config values
4. Authentication -> Settings -> Authorized domains -> Add `puriyum-ai.onrender.com`
5. Render dashboard -> puriyum-ai -> Environment -> add:
   FIREBASE_API_KEY, FIREBASE_AUTH_DOMAIN, FIREBASE_PROJECT_ID, FIREBASE_APP_ID (config la irundhu)
6. Save -> auto redeploy. App More tab la OTP box active aagum. Test: unga number -> OTP SMS.
Free quota: Firebase phone auth free tier limited SMS/day; adhigam aana Blaze plan venum (paid — approval first).
