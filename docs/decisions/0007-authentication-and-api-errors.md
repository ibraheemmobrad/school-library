# 0007 — Session authentication, code holders and API errors

- Status: Accepted
- Date: 2027-01-01

## Context
Staff log in with email and password; students and parents open the library with an access code
and have no accounts (ADR 0003). The SPA and API share one origin (ADR 0005). The brief asks for
session cookies + CSRF, rate-limited login, 401 vs 403, and one error shape.

## Decision
- **Endpoints** (`apps/authentication`): `GET /api/v1/auth/session/` (current session; sets the
  CSRF cookie), `POST /api/v1/auth/login/`, `POST /api/v1/auth/code-login/`,
  `POST /api/v1/auth/logout/`.
- **Authenticators** (DRF defaults, in order):
  1. `StaffSessionAuthentication` — Django session; answers **401** with a `WWW-Authenticate`
     header when no credentials are sent.
  2. `AccessCodeSessionAuthentication` — reads `access_code_id` from the session and re-checks
     that the code is active on every request. `request.user` stays anonymous;
     `request.auth` is the `AccessCode`. Revoking or expiring a code ends access at once.
- **CSRF**: login endpoints are `csrf_protect`ed even though the visitor is anonymous
  (prevents login CSRF); both authenticators enforce CSRF on unsafe methods. Failures return
  `403 {"error": {"code": "csrf_failed"}}`.
- **Session hygiene**: staff login drops any code-holder key; code login logs out staff and rotates
  the session key.
- **Throttling**: per client IP — staff login 5/min and 20/hour, code login 5/min and 30/hour.
  `DJANGO_NUM_PROXIES` (default 0) controls trust in `X-Forwarded-For`; with 0 a spoofed header
  cannot bypass throttling. Counters live in Django's database cache so all workers share them
  (`createcachetable` runs with `make migrate` and at container start).
- **Codes as typed**: Arabic-Indic and Extended Arabic-Indic digits, spaces, dashes and
  direction marks are normalized before validation.
- **Permissions**: `apps/core/roles.py` maps each role to capabilities; `HasCapability`
  subclasses (`CanManageCategories`, `CanEditLessons`, `CanPublishLessons`,
  `CanManageAccessCodes`) and `CanEditLessonObject` (volunteers: drafts only) enforce them;
  `HasLibraryAccess` admits staff or an active code holder. The session endpoint returns the
  staff user's `capabilities` so the UI can hide actions (the server stays the authority).
- **Errors**: one handler (`apps/core/api_exceptions.py`) produces
  `{"error": {"code", "message", "details"}}`: `ApplicationError` → 400 (its code),
  DRF or Django `ValidationError` → **422** `validation_error` with field `details`
  (`__all__` → `non_field_errors`), 401 `not_authenticated`, 403 `permission_denied` /
  `csrf_failed`, 404 `not_found`, 429 `throttled` (+ `Retry-After`), anything else → logged,
  500 `server_error` without internals. Unknown `/api/` URLs and Django CSRF failures under `/api/`
  use the same shape. UI text is chosen from `error.code` (Arabic in `ar.json`); `details`
  messages come from Django/DRF in the active language.
- **Pagination**: `StandardPagination` (page size 20, `page_size` up to 100) via
  `apps.core.pagination.get_paginated_response`.
- **Staff admin**: access follows `Capability.MANAGE_STAFF`; only principals/superusers change
  principal-level accounts or grant the principal role; nobody deletes their own account.

## Alternatives
- **Accounts or tokens for students**: forbidden by the ministry rule.
- **JWT**: the brief fixes session cookies; JWT adds storage and revocation problems.
- **Local-memory cache for throttling**: per process, so limits would multiply by workers.

## Consequences
- Every new view must pick explicit permission classes from these modules.
- Each throttled login attempt writes one cache row in SQLite (acceptable at school scale).
