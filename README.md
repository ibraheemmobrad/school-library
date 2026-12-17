# المكتبة المدرسية — School Library

A digital school library for blind students. Staff organize textbooks (Word, audio books, videos,
audio clips) hosted on an external drive into categories and lessons; students and parents open
the library with an access code, without accounts.

## Quick start
Requirements: Python 3.13, [uv](https://docs.astral.sh/uv/), Node 22, pnpm 10, Docker (optional).

```bash
make setup     # creates .env, installs dependencies and git hooks, builds the Docker image
make migrate
make dev       # http://localhost:5173 (frontend), http://localhost:8000 (API/admin)
```

Or run everything in Docker: `docker compose up --build` → http://localhost:8000.

Create a staff superuser for the admin:
`cd backend && uv run --env-file ../.env python manage.py createsuperuser`

## Quality
`make check` runs exactly what CI runs. See `CLAUDE.md` for all commands, architecture, conventions
and the role/permission matrix, and `docs/PROGRESS.md` for the current status.
