# CLAUDE.md — المكتبة المدرسية (School Library)

Source of truth for every session. Keep it updated. Current status: see `docs/PROGRESS.md`.

## What this is
A digital school library for blind students. Staff (principal, assistant principal, supervisors,
volunteers) manage categories, lessons and links to textbooks hosted elsewhere (e.g. Google Drive:
Word documents, audio books, videos, audio clips). **Files are never uploaded to the platform.**
Students and parents have **no accounts**: they open the library with an access code
(ministry rule: no student data on external platforms). See `docs/decisions/0001-data-model.md`
and `0003-access-codes.md`.

Accessibility (WCAG 2.2 AA, screen readers) and Arabic RTL are hard requirements.
UI language: Arabic only. Code, comments, commits and docs: English.

## Stack (fixed; ask before changing)
- Backend: Django 6.1 + DRF, drf-spectacular, django-cors-headers, WhiteNoise, dj-database-url.
- Database: **SQLite everywhere** (ADR 0002). No PostgreSQL.
- Frontend: React 19 + Vite + TypeScript 6 (strict), Tailwind CSS 4, i18next.
- Tooling: uv, ruff, pytest (+pytest-django, factory_boy, time-machine); pnpm, ESLint 9
  (+jsx-a11y), Prettier, Vitest + Testing Library + axe-core. Version caps: ADR 0004.
- Add no dependency without the product owner's approval.

## Commands (run from repo root)
| Command | What it does |
|---|---|
| `make setup` | Create `.env` from `.env.example` if missing, install deps, install pre-commit hooks, build Docker image |
| `make dev` | Django on :8000 + Vite on :5173 (open http://localhost:5173) |
| `make migrate` | Apply migrations to the dev database |
| `make test` | Backend pytest, then frontend Vitest |
| `make lint` | ruff check, ESLint, TypeScript type check |
| `make format` | ruff format + Prettier (writes files) |
| `make deploy-check` | `check --deploy` with production settings (needs `.env`) |
| `make check` | Format check + lint + tests + `makemigrations --check` — what CI runs |
| `docker compose up --build` | Full stack (prod settings, HTTP on localhost:8000, SQLite in volume `db-data`) |

Backend-only: `cd backend && uv run pytest tests/core -q`. Dev management commands need the env
file: `cd backend && uv run --env-file ../.env python manage.py <cmd>`.
Tests use `config.settings.test` and need no `.env`.

## Architecture
```
backend/
  config/settings/{base,dev,test,prod}.py   all env-specific values from env (config/env.py helpers)
  apps/core/      BaseModel, request-id middleware, JSON logging, /health/, SPA catch-all
  apps/core/roles.py        Role choices + role sets (single source of truth for roles)
  apps/core/soft_delete.py  require_not_deleted / require_deleted guards for services
  apps/core/admin.py        SoftDeleteAdmin / ServiceOnlyAdmin (ADR 0006)
  apps/users/     custom User (email login, role) — first migration
  apps/library/   Grade, Category (tree), Lesson, LessonResource
  apps/access_codes/  AccessCode (scope: grades, general categories or full access)
  apps/<domain>/  models.py, services.py (writes), selectors.py (reads), admin.py, api/
  tests/          mirrors apps; factories in tests/factories/
frontend/src/
  app/            router, providers, layouts
  features/<f>/   components/, api/, hooks/, types.ts, index.ts (public API only)
  shared/         ui/ primitives, lib/ (api client, i18n), hooks/, types/
  locales/ar.json all user-facing strings
```
- URLs: `/health/`, `/admin/`, `/api/v1/...`, `/api/schema/`, `/api/docs/`; every other path
  returns the built SPA (ADR 0005).
- Every response has an `X-Request-ID` header; logs are JSON with `request_id`.

## Conventions (summary; the full brief is binding)
- Layering: views/serializers = HTTP + shape validation; `services.py` = all writes and business
  rules (`<entity>_<verb>`, keyword-only args, `transaction.atomic`); `selectors.py` = reads
  (`<entity>_list` / `<entity>_get`, exclude soft-deleted rows, no N+1).
- Models inherit `BaseModel`; API exposes `public_id`, never the integer pk. Soft delete via
  `deleted_at`; unique constraints conditional on `deleted_at IS NULL`. `PROTECT` by default.
- API: `/api/v1/`, plural kebab-case, trailing slash. 201 create, 204 delete, 400 business rule,
  401/403/404, **422 validation**. One paginated list shape and one error shape
  (`{"error": {"code", "message", "details"}}`) from a single exception handler (Phase 2).
- Errors in services: field/constraint problems raise Django `ValidationError` (from
  `full_clean`, mapped to 422); business rules raise `ApplicationError(code, message)` (400).
- Category `path` and inherited `grade` are written only by `apps.library.services`; never
  update them directly. Factories for Category and AccessCode go through services.
- Django admin is read-only for content, with Soft delete / Restore actions (ADR 0006).
- Separate input/output serializers; explicit `permission_classes` on every view.
- Frontend: TanStack Query with key factories, one API client in `shared/lib`, RHF + Zod,
  shared/ui primitives, no hard-coded strings, logical CSS only (ESLint blocks `ml-`, `left-`, …),
  features import each other only via `index.ts` (ESLint-enforced).
- Tests: every endpoint gets success / unauthenticated / forbidden / invalid input; list endpoints
  assert query counts; frontend queries by role/label, network mocked with MSW, axe check per page.
- Commits: Conventional Commits, one logical change each. Never commit `.env`.

## Roles and permissions (enforced server-side; UI only hides)
| Action | Principal | Assistant principal | Supervisor | Volunteer | Code holder (student/parent) |
|---|---|---|---|---|---|
| Browse published content | ✓ | ✓ | ✓ | ✓ | ✓ (code scope only) |
| Manage grades and categories | ✓ | ✓ | ✓ | ✗ | ✗ |
| Create / edit lessons and resources | ✓ | ✓ | ✓ | ✓ (drafts only) | ✗ |
| Publish / delete lessons | ✓ | ✓ | ✓ | ✗ | ✗ |
| Issue / view / revoke access codes | ✓ | ✓ | ✓ | ✗ | ✗ |
| Manage staff accounts (Django admin) | ✓ | ✓ (not the principal's account) | ✗ | ✗ | ✗ |

Roles live in `apps/core/roles.py` (`Role` + role sets such as `CONTENT_MANAGER_ROLES`); new users
default to `volunteer`, superusers to `principal`. Reusable DRF permission classes come in Phase 2;
the "assistant principal cannot manage the principal's account" admin rule also lands in Phase 2. Password resets are done by the principal (no email on the free host).

## Environment notes
- PythonAnywhere free plan is the production target (Phase 6, `docs/DEPLOY.md`).
- Docker builds need only PyPI, npm and Docker Hub.
