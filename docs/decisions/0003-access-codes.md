# 0003 — Access codes for students and parents

- Status: Accepted (implemented in Phases 2 and 4)
- Date: 2026-12-17

## Context
Ministry rules forbid storing student data on external platforms, so students and parents have no
accounts. Most users are blind and type the code with a screen reader.

## Decision
- A code is 10 random digits from `secrets`, typed once per device; the server stores the code
  holder's code id in the Django session (HttpOnly, Secure, SameSite=Lax cookie).
- Codes are stored **retrievable** (plain text, unique) so authorized staff can view and re-share
  them; they can also regenerate or revoke a code. The product owner rejected show-once hashing.
- Code entry is rate-limited strictly per client IP.
- Each request re-checks that the code is still active (revoked or expired codes end access).
- Scope: grades, general categories, or explicit full access (see ADR 0001).

## Alternatives
- **Hash and show once:** safer if the database leaks, but staff cannot re-share; rejected.
- **Reversible encryption:** needs an extra dependency (`cryptography`) for little gain.

## Consequences
- A database leak exposes codes, which only grant read access to non-personal textbook content.
- No personal data is collected for code holders; the label must not contain names.
