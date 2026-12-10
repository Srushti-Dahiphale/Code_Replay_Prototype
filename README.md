# ScamSaathi MVP (Hackathon prototype)

Consent-first fraud triage + incident-response assistant. **PREPARED — NOT SUBMITTED**: handoff never submits on your behalf.

## Stack (mandatory)
- Frontend: React 18 + Vite, installable PWA (service worker + IndexedDB)
- Backend: FastAPI modular monolith (routers → services → repositories/adapters), SQLAlchemy 2.0, SQLite
- Tests: pytest (backend)
- Model via `ExtractionAdapter`: default deterministic heuristic; optional OpenAI-compatible if `LLM_API_KEY` set. Verdicts **only** from versioned deterministic policy (`rules-2025.1`, `policy-2025.1`). Model never sets verdict.

## One-command run
```bash
./run.sh
- API: http://localhost:8000 (health: /health)
- PWA: http://localhost:5173
Demo identity table (seeded)
Use these values in the PWA header Actor ID field (sent as X-Actor-Id):
Role	Actor ID	Notes
Affected user	user-1	Owns seeded cases (LIKELY_SCAM, UNCLEAR, RESCUE)
Helper	helper-1	Can act as actor; cross-user access denied
Reviewer	reviewer-1	Can access review queue/case review endpoints
All UI shows “Synthetic demo data” where relevant.
Screens (routes)
/ Intake/consent, /result/:caseId Result, /rescue/:caseId Golden-hour rescue, /handoff/:caseId Prepared handoff, /review Reviewer queue, /review/:caseId Reviewer case, /audit/:caseId Audit trail, /emergency Emergency checklist, /recent Recent checks.
Offline drill steps
1. Open PWA, go to /emergency once (cached by SW).
2. In DevTools → Network set Offline.
3. Go to / (app shell cached) and create a local draft (fill form; it stores in IndexedDB). You will see “Offline: cached shell + local draft only. No live verdict/handoff.”
4. Re-enable network, go to app; use Sync queued drafts action (or POST /api/v1/sync flow in UI) to submit queued events (idempotency keys). Duplicates do not create duplicate cases/evidence.
Degraded-path steps (demoable)
1. On Intake, toggle “Simulate model failure” ON.
2. Submit triage with any text. Backend forces adapter failure → bounded retry once → fallback to heuristic → response labeled mode=LIMITED ANALYSIS and model_version=heuristic-fallback.
3. Result page shows LIMITED ANALYSIS badge.
What is deliberately not built (non-goals)
- No live bank/UPI/NCRP/1930 integration; no payment interception/reversal
- No Aadhaar/DigiLocker
- No real auth/SSO (demo uses X-Actor-Id)
- No analytics; no free-form chat
- No multi-language translation (stores preferred_language, UI not translated)
- Handoff always PREPARED — NOT SUBMITTED; never submits on user’s behalf
API (implemented)
POST /api/v1/consent, POST /api/v1/triage, POST /api/v1/cases, GET /api/v1/cases, GET /api/v1/cases/{case_id}, PATCH /api/v1/cases/{case_id}, POST /api/v1/cases/{case_id}/evidence, POST /api/v1/cases/{case_id}/confirm, POST /api/v1/cases/{case_id}/handoff, GET /api/v1/review/queue, POST /api/v1/review/{case_id}, GET /api/v1/cases/{case_id}/audit, POST /api/v1/sync, GET /health
Notes
- Evidence hash = SHA-256 of exact uploaded bytes (proves byte integrity, not source/authenticity).
- Reviewers cannot see raw secrets in redacted views (redaction applied before storage/display paths used here).