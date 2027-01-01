# 0004 — Tooling version constraints

- Status: Accepted
- Date: 2026-12-17

## Context
The brief asks for the latest stable versions, pinned exactly. Some latest releases are not yet
compatible with each other.

## Decision
- **TypeScript 6.0.x** (not 7.x): `typescript-eslint` 8.x supports `<6.1`.
- **ESLint 9.x** (not 10.x): `eslint-plugin-jsx-a11y` supports up to ESLint 9, and it is the
  static accessibility check for a WCAG 2.2 AA product.
- **axe-core** used directly through a small helper (`src/test/axe.ts`) instead of `vitest-axe`,
  which has had no stable release since 2022.
- **Django 6.1**: latest stable; DRF and django-filter declare support. drf-spectacular and
  django-cors-headers declare up to 6.0; the test suite verifies behavior.
- In Docker, `uv` is installed from PyPI (`pip install uv==<pin>`) so builds only depend on PyPI,
  npm and Docker Hub.
- **openapi-typescript 7.13** declares a `typescript@^5` peer and is in maintenance mode; it
  generates correct types with TypeScript 6 (verified by `pnpm check:api-types` and `tsc`). It
  is a dev-only code generator, so a maintenance-mode release carries no runtime risk.
- **MSW 3**: `onUnhandledFrame: 'error'` (renamed from `onUnhandledRequest`) makes any unmocked
  request fail its test.
- **TanStack Query 5.109**: `queryClient.query({ ..., staleTime: 'static' })` replaces the
  deprecated `ensureQueryData`.
- Python types are not checked by a type checker (none in the approved list); type hints are still
  required on every function.

## Consequences
Re-evaluate on each dependency upgrade; lift the TypeScript and ESLint caps once the plugins
support the new majors.
