# 0008 — Frontend shell: API access, routing and accessibility patterns

- Status: Accepted
- Date: 2027-01-01

## Context
Phase 3 sets the patterns every later screen copies. The users are blind students (screen
readers, keyboard only) and staff; the UI is Arabic, right-to-left. The SPA and the API share one
origin (ADR 0005) and use session cookies with CSRF (ADR 0007).

## Decision
- **One API client** (`shared/lib/api-client.ts`) on `fetch`: same-origin credentials, the
  `X-CSRFToken` header from the `csrftoken` cookie on unsafe methods, and every failure turned into
  `ApiError { status, code, message, details }` (network failures are `network_error`, non-JSON
  responses `unexpected_response`). No HTTP library was added.
- **Generated types**: drf-spectacular writes `frontend/openapi.yml` (committed);
  openapi-typescript turns it into `src/shared/types/api.generated.ts`. Features use
  `Schema<'Name'>`. A pytest test and `pnpm check:api-types` fail when either file is stale, so a
  backend contract change cannot ship without the frontend seeing it. Output serializers mark
  fields read-only so always-present fields are required in the types.
- **Session is server state**: `GET /auth/session/` is a TanStack Query (`authKeys.session()`);
  login mutations write the returned session into the cache and drop every other query, logout
  clears the whole cache (no data from one person's session can leak into the next). The session
  query also sets the CSRF cookie; mutations await it first.
- **Routing**: React Router data router. `/` redirects by session kind; `RequireSession` guards
  route groups (the API still enforces everything). Sign-in pages are in the main bundle because
  most visits start there; staff and library pages are lazy. Every route has an error boundary;
  unknown paths render a 404 page. Third-party code is split into long-lived chunks.
- **Focus and announcements**: each page has one `PageHeading` (h1) and a document title. After an
  in-app navigation that follows a user interaction, the h1 takes focus so screen readers announce
  the new page; redirects on load do not move focus, so the skip link stays the first Tab stop.
- **Forms**: React Hook Form + Zod schemas that mirror the API input; Zod messages are translation
  keys. On a failed submit an `ErrorSummary` takes focus and links to each field; `Field` wires the
  label, hint and error with `aria-describedby`/`aria-invalid`. 422 `details` from the server are
  mapped onto fields; other API errors render in an `Alert` (`role="alert"`) with Arabic text
  looked up by `error.code` (`errors.*` in ar.json, with a generic fallback). Submit buttons stay
  focusable while pending (`aria-disabled`) so focus is never lost.
- **Access codes** may be typed with Arabic-Indic digits, spaces or dashes; the client normalizes
  exactly like `apps/access_codes/formatting.py`, and the server normalizes again.
- **Tests**: Vitest + Testing Library + MSW (unmocked requests fail), rendering the real route tree
  in a memory router; axe on every page. jsdom cannot check contrast, so contrast is checked with
  axe in Chromium.

## Alternatives
- Hand-written API types: drift silently from the backend.
- Axios or ky: one more dependency for what ~100 lines of `fetch` do.
- A global auth store (Context/Zustand): duplicates server state that TanStack Query already owns.
- Announcing route changes through an aria-live region instead of moving focus: leaves keyboard
  focus on a link that no longer exists; moving focus to the h1 does both.

## Consequences
- Every new endpoint needs the two-step regeneration documented in CLAUDE.md.
- New pages must use `PageHeading` and `usePageTitle`; new forms must use `Field`, `ErrorSummary`
  and the helpers in `shared/lib/form-errors.ts`.
