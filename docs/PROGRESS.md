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
- [ ] **Phase 3 — Frontend shell**: router, layouts, shared UI primitives, API client + generated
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

## Next
Phase 3: frontend shell — router with lazy pages and per-route error boundaries, layouts, shared UI
primitives, one API client (CSRF + error normalization), types generated from the OpenAPI
schema, staff login and code-entry screens, TanStack Query, i18n/RTL, MSW + axe tests.

## Known issues / open items
- VoiceOver verification is manual (cannot run in the build environment); axe runs in tests.
- Content cannot be created from any UI until Phase 4 (admin is read-only for content).
- Code-holder visibility selector (which lessons a code opens) is specified in ADR 0001 and will be
  implemented with the browsing slice (Phase 4).
