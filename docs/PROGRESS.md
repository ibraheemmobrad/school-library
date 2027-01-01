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
- [ ] **Phase 2 — Auth, roles, API conventions**: staff session login/logout, code login/logout,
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

## Next
Phase 2: staff session login/logout, access-code login/logout with throttling, DRF permission
classes from `apps/core/roles.py`, admin rule for assistant principals, global exception handler
(422 validation / 400 business rules, single error shape), pagination, OpenAPI docs.

## Known issues / open items
- VoiceOver verification is manual (cannot run in the build environment); axe runs in tests.
- Content cannot be created from any UI until Phase 4 (admin is read-only for content).
- Code-holder visibility selector (which lessons a code opens) is specified in ADR 0001 and will be
  implemented with the browsing slice (Phase 4).
