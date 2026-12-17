# 0002 — SQLite in every environment

- Status: Accepted
- Date: 2026-12-17

## Context
The original stack named PostgreSQL. Production targets the PythonAnywhere free plan, which offers
only MySQL or SQLite. MySQL ignores conditional `UniqueConstraint`s, which the soft-delete design
relies on. The product owner asked to drop PostgreSQL entirely.

## Decision
Use SQLite in development, tests, CI, Docker and production. `DATABASE_URL` is still parsed with
`dj-database-url` so code stays database-agnostic. SQLite runs with
`transaction_mode=IMMEDIATE` and a 20 s busy timeout to avoid "database is locked" errors.
WAL mode is not enabled because PythonAnywhere stores files on a network file system.

## Alternatives
- **MySQL in production, PostgreSQL elsewhere:** the tested database would differ from production,
  and partial unique indexes would silently vanish.
- **MySQL everywhere:** loses partial unique indexes; invariants would move into application code.

## Consequences
- One database engine is tested end to end.
- Writes are serialized. Fine for staff-only writes; reads (students) are concurrent.
- No database container; Docker keeps the SQLite file in a named volume.
- Backups are file copies via SQLite's online backup API (documented in docs/DEPLOY.md).
- Revisit if the school outgrows a single server or needs a paid plan.
