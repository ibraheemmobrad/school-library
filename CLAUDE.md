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
- Frontend: React 19 + Vite + TypeScript 6 (strict), Tailwind CSS 4, i18next, React Router 8,
  TanStack Query 5, React Hook Form + Zod 4.
- Tooling: uv, ruff, pytest (+pytest-django, factory_boy, time-machine); pnpm, ESLint 9
  (+jsx-a11y), Prettier, Vitest + Testing Library (+user-event) + axe-core + MSW, openapi-typescript.
  Version caps: ADR 0004.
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

**API types** (ADR 0008): after changing any serializer or view schema, regenerate both files:
`cd backend && uv run python manage.py spectacular --settings=config.settings.test --file ../frontend/openapi.yml && cd ../frontend && pnpm gen:api`.
A backend test fails if `frontend/openapi.yml` is stale; `pnpm check:api-types` (in `make check`
and CI) fails if `src/shared/types/api.generated.ts` is. Never edit either file by hand.

## Architecture
```
backend/
  config/settings/{base,dev,test,prod}.py   all env-specific values from env (config/env.py helpers)
  apps/core/      BaseModel, request-id middleware, JSON logging, /health/, SPA catch-all
  apps/core/roles.py        Role choices + ROLE_CAPABILITIES (single source of truth for roles)
  apps/core/permissions.py  IsStaffMember, HasCapability subclasses (CanManageCategories, ...)
  apps/core/api_exceptions.py  the one API exception handler (error shape, 400/401/403/404/422/429/500)
  apps/core/pagination.py   StandardPagination + get_paginated_response
  apps/core/authentication.py  StaffSessionAuthentication (401), CSRF helper
  apps/core/throttling.py   per-IP throttles for login endpoints
  apps/core/openapi.py      error_responses() helper and the ErrorResponse schema
  apps/core/soft_delete.py  require_not_deleted / require_deleted guards for services
  apps/core/admin.py        SoftDeleteAdmin / ServiceOnlyAdmin (ADR 0006)
  apps/users/     custom User (email login, role) — first migration
  apps/library/   Grade, Category (tree), Lesson, LessonResource
  apps/access_codes/  AccessCode (scope: grades, general categories or full access),
                  code-holder session authentication, HasLibraryAccess permission
  apps/authentication/  /api/v1/auth/ session, login, code-login, logout (ADR 0007)
  apps/<domain>/  models.py, services.py (writes), selectors.py (reads), admin.py, api/
  tests/          mirrors apps; factories in tests/factories/
frontend/src/
  app/            routes.tsx (route tree), App.tsx, providers, layouts/AppLayout (skip link,
                  header, main, navigation focus), routes/ (error boundary, not found)
  features/auth/  session query (authKeys), login/logout mutations, RequireSession guard,
                  SessionRedirect, code entry and staff login pages
  features/library, features/staff   start pages for code holders and staff (Phase 4 grows them)
  features/<f>/   components/, api/, hooks/, pages/, types.ts, index.ts (public API only)
  shared/lib/     api-client (only way to call the API), api-error (ApiError), query-client,
                  form-errors (422 details -> fields), paths, route-focus, i18n, format
  shared/ui/      Button, Input, Field, Alert, ErrorSummary, LoadingState, ErrorState,
                  PageHeading, TextLink, SkipLink
  shared/types/   api.generated.ts (openapi-typescript) + api.ts (`Schema<'Name'>`, `Paginated`)
  test/           setup, msw/ (server + handlers), render-app (real routes in memory), axe
  locales/ar.json all user-facing strings
```
- URLs: `/health/`, `/admin/`, `/api/v1/...`, `/api/schema/`, `/api/docs/`; every other path
  returns the built SPA (ADR 0005).
- Auth (ADR 0007): `GET /api/v1/auth/session/` (sets CSRF cookie; `kind` = anonymous | staff |
  code_holder, staff `capabilities`), `POST login/`, `POST code-login/`, `POST logout/`.
  Unsafe requests need the `X-CSRFToken` header (value of the `csrftoken` cookie).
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
- Separate input/output serializers; explicit `permission_classes` on every view, chosen from
  `apps/core/permissions.py`, `apps/library/api/permissions.py` (`CanEditLessonObject`) and
  `apps/access_codes/api/permissions.py` (`HasLibraryAccess`). Every view documents its errors
  with `@extend_schema(..., responses={..., **error_responses(...)})`; a test fails on any
  OpenAPI warning.
- Frontend: TanStack Query with key factories, one API client in `shared/lib`, RHF + Zod,
  shared/ui primitives, no hard-coded strings, logical CSS only (ESLint blocks `ml-`, `left-`, …),
  features import each other only via `index.ts` (ESLint-enforced). API types come from
  `Schema<'Name'>`, never hand-written. Route paths live in `shared/lib/paths.ts`.
- Frontend accessibility patterns (ADR 0008): every page renders one `PageHeading` (takes focus
  after in-app navigation) and calls `usePageTitle`; forms use `Field` (label, hint and error wired
  by `aria-describedby`), `ErrorSummary` focused on failed submit, `Alert` for non-field API
  errors (Arabic text from `errors.<code>` in ar.json); buttons stay focusable while loading
  (`aria-disabled`). Every async view renders loading, error, empty and success states.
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

Roles live in `apps/core/roles.py` (`Role`, `Capability`, `ROLE_CAPABILITIES`); new users default
to `volunteer`, superusers to `principal`. Staff admin access follows `manage_staff`; only
principals (or superusers) may change principal-level accounts or grant the principal role. Password resets are done by the principal (no email on the free host).

## Environment notes
- PythonAnywhere free plan is the production target (Phase 6, `docs/DEPLOY.md`).
- Docker builds need only PyPI, npm and Docker Hub.
- Throttle counters use the database cache: `make migrate` also runs `createcachetable`.
- Behind a reverse proxy set `DJANGO_NUM_PROXIES` (see `.env.example`).
