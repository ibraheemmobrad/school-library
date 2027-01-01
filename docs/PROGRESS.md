# Progress

Resume from here. Decisions: `docs/decisions/`. Commands and conventions: `CLAUDE.md`.

## Phases
- [x] **Phase 0 — Foundation**: repo, uv/pnpm, ruff/ESLint/Prettier, Makefile, pre-commit
  (ruff, ESLint, Prettier, gitleaks), Dockerfile + compose (SQLite volume, healthcheck, non-root),
  CI workflow, settings split + `.env.example`, JSON logging + request IDs, `/health/`, SPA
  catch-all, custom User in the first migration, docs.
- [x] **Phase 1 — Data model**: roles module + `User.role`, Grade, Category (tree), Lesson,
  LessonResource, AccessCode; migrations, admin (with soft-delete restore), factories,
  service/selector tests.
- [x] **Phase 2 — Auth, roles, API conventions**: staff session login/logout, code login/logout,
  throttling, permission classes, exception handler (422/400 shapes), pagination, OpenAPI.
- [x] **Phase 3 — Frontend shell**: router, layouts, shared UI primitives, API client + generated
  types, staff login and code entry screens, i18n/RTL.
- [ ] **Phase 4 — Features** (vertical slices): grades & categories, lessons + publishing,
  resources, access codes, student browsing.
- [ ] **Phase 5 — Hardening**: security review, query counts and indexes, VoiceOver checklist, docs.
- [ ] **Phase 6 — Deployment**: PythonAnywhere, `docs/DEPLOY.md`, smoke test on the live URL.

## Done in Phase 0 (verified locally)
- `make check` passes (ruff format/lint, ESLint, tsc, pytest 16 tests, Vitest 2 tests incl. axe,
  makemigrations --check).
- `make deploy-check` clean (HSTS preload warning silenced with reason in prod settings).
- Docker image builds; container is healthy, runs as `app` user, serves `/health/`, the SPA on
  client routes, and hashed static assets.
- CI green on GitHub (`ibraheemmobrad/school-library`, branch `main`): backend, frontend and Docker
  image build jobs.

## Done in Phase 1 (verified locally)
- Models, constraints and indexes per ADR 0001; migrations: `users.0002_user_role`,
  `library.0001_grade`, `0002_category`, `0003_lesson_and_resource`,
  `access_codes.0001_access_code` (apply, reverse to zero and re-apply cleanly).
- Services for every write (create/update/delete/restore; category move; lesson publish/unpublish;
  access code revoke/regenerate) and selectors with `select_related`/`prefetch_related`
  (query counts asserted).
- Read-only admin with Soft delete / Restore actions (ADR 0006); user admin with soft delete.
- 129 backend tests.

## Done in Phase 2 (verified locally, ADR 0007)
- Auth endpoints under `/api/v1/auth/` (session, login, code-login, logout) with CSRF, session
  rotation, per-IP throttling and Arabic-digit normalization for codes.
- Code-holder authentication re-validates the code on every request.
- Role capabilities + permission classes; volunteers edit drafts only (object permission).
- One exception handler (400/401/403/404/422/429/500), JSON 404/CSRF for `/api/`, pagination.
- Staff admin follows the role matrix; principal accounts protected from assistants.
- OpenAPI schema generates with zero warnings (tested). Manual curl run of the full flow OK.
- 212 backend tests.

## Done in Phase 3 (verified locally, ADR 0008)
- Route tree with session-driven start page (`/` -> `/enter`, `/library` or `/staff`), guards,
  lazy staff/library pages, an error boundary on every route and an accessible 404 page.
- API client (same origin, CSRF header, `ApiError` normalization), TanStack Query client, types
  generated from a committed OpenAPI snapshot with freshness checks in pytest and CI.
- Code entry (accepts Arabic-Indic digits) and staff login with RHF + Zod, error summary,
  server field errors and translated API error codes; logout clears all cached data.
- Shared UI primitives; skip link; focus moves to the page heading after in-app navigation only.
- 43 frontend tests (MSW, axe on every page). Browser run in Chromium against the real backend:
  both sign-in flows, wrong code/password, throttling (429), reload keeps the session, logout,
  axe with color contrast on every page, no horizontal scroll at 320px. That run found a focus bug
  (load-time redirect skipped the skip link), fixed with a regression test.
- Backend: session output fields are read-only in the schema; `capabilities` is a typed enum.
  213 backend tests.

## Next
Phase 4, vertical slices in this order: 4.1 grades and categories (staff), 4.2 lessons and
publishing, 4.3 lesson resources, 4.4 access codes, 4.5 student browsing (code-holder visibility
selector from ADR 0001). With the first data queries, add central 401 handling (a revoked code or
expired session refetches the session so the guards redirect).

## Known issues / open items
- VoiceOver verification is manual (cannot run in the build environment); axe runs in tests and
  in a Chromium run. Checklist to be written in Phase 5.
- `openapi-typescript` 7.13 is marked "maintenance mode" on npm and declares a TypeScript `^5` peer;
  it works with TypeScript 6 (generation and type check pass). Revisit in Phase 5 (ADR 0004).
- Django's own `django.request` log records (e.g. 4xx/429 warnings) have `request_id: null`
  because they are emitted after the request-ID middleware resets its context. Fix in Phase 5.
- Content cannot be created from any UI until Phase 4 (admin is read-only for content).
- Code-holder visibility selector (which lessons a code opens) is specified in ADR 0001 and will be
  implemented with the browsing slice (Phase 4).
