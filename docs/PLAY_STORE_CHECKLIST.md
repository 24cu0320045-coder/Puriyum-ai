# Play Store Checklist — Friendly Python (honest status, 2026-12-25)
## DONE (free, in repo/app)
- [x] Privacy policy live: /privacy · Terms live: /terms
- [x] Account + data deletion in app (More > Account > Delete, password confirm) + DELETE /api/me
- [x] Data safety answers drafted: playstore/DATA_SAFETY.md
- [x] Store listing copy EN+Tanglish: playstore/STORE_LISTING.md
- [x] Icon 512 + feature graphic 1024x500 + screenshot mock frames: playstore/ (replace mocks with REAL device screenshots before submit)
- [x] TWA config: playstore/twa-manifest.json (Bubblewrap) + assetlinks template static/.well-known/assetlinks.json
- [x] PWA installable, HTTPS, mobile-first, gzip + cache headers, lazy Monaco/Pyodide/Mermaid
- [x] Capacitor fallback plan: if TWA review issues, wrap same PWA with Capacitor (free), same backend; needs Android Studio build.
## REMAINING — needs Mohamed / paid (approval required)
- [ ] **Google Play Console developer account: $25 one-time (PAID — founder approval needed, not paid)**
- [ ] Identity verification in Play Console (Mohamed's documents)
- [ ] Bubblewrap build on a computer with JDK/Android SDK: `npx @bubblewrap/cli init --manifest=https://puriyum-ai.onrender.com/manifest.json` then `bubblewrap build` -> signed .aab; put signing SHA256 into assetlinks.json and deploy
- [ ] **New personal accounts: closed testing with 12+ testers for 14 continuous days before production access** (Google policy) — plan testers early (friends/classmates)
- [ ] Content rating questionnaire, target audience, ads declaration (no ads), data safety form submit
- [ ] Real device screenshots (min 2 phone), contact email in listing
- [ ] Internal test -> closed test (14 days) -> apply production -> review
## Costs summary
Play Console $25 once. Everything else above free. Optional later: custom domain, paid hosting.
