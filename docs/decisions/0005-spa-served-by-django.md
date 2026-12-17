# 0005 — Serve the React build from Django

- Status: Accepted
- Date: 2026-12-17

## Context
Session cookies and CSRF work best when the SPA and the API share one origin. The free hosting plan
allows a single web app.

## Decision
Vite builds into `frontend/dist` with `base: '/static/'`. Django adds `frontend/dist` to
`STATICFILES_DIRS`; WhiteNoise serves the assets, and a catch-all route (`apps.core.views.spa_index`)
returns `index.html` for every path except `api/`, `admin/`, `static/` and `health/`.
In development the Vite dev server proxies `/api`, `/admin` and `/health` to Django.

## Consequences
- One deployable service; no CORS configuration needed (allow-list stays empty).
- Deployments must build the frontend before `collectstatic`.
