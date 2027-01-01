# 0001 — Data model

- Status: Accepted; implemented in Phase 1
- Date: 2026-12-17

## Context

The library stores textbooks for blind students as Word documents, audio books, videos and audio
clips. Files are hosted on an external service (e.g. Google Drive); the platform stores **links
only**. Students and parents have no accounts (ministry rule: no student data on external
platforms). They open the library with an access code issued per grade.

## Decision

All domain models inherit `apps.core.models.BaseModel`
(`public_id` UUID exposed by the API, `created_at`, `updated_at`, `deleted_at` for soft delete).
Unique constraints are conditional on `deleted_at IS NULL` (SQLite and PostgreSQL support partial
indexes; see ADR 0002).

### User (`apps.users`)
| Field | Type | Notes |
|---|---|---|
| email | EmailField, unique | Login field, stored lower-case. Stays unique for soft-deleted users: restore, don't re-create. |
| full_name | CharField(150) | |
| role | CharField(choices), indexed | `principal`, `assistant_principal`, `supervisor`, `volunteer` (added in Phase 1). |
| is_active, is_staff, is_superuser | Boolean | Django auth flags. `is_staff` only grants Django admin. |

### Grade (`apps.library`)
| Field | Type | Notes |
|---|---|---|
| name | CharField(100) | e.g. "الصف الثالث". Unique among non-deleted rows. |
| sort_order | PositiveIntegerField, indexed | Display order. |

### Category (`apps.library`) — multi-level tree
| Field | Type | Notes |
|---|---|---|
| name | CharField(150) | |
| description | TextField, blank | |
| parent | FK → Category, null, `PROTECT` | A category with children cannot be removed without an explicit decision. |
| path | CharField(1024), indexed, not exposed | Materialized path of internal ids, e.g. `/1/5/12/`. Subtree = `path__startswith`. Maintained only by services, inside a transaction, including when a subtree moves. |
| grade | FK → Grade, null, `PROTECT` | `NULL` = general category (not tied to a grade). Inherited: a category under a graded parent always has the parent's grade (enforced and denormalized by services). Grades in use cannot be deleted. |
| sort_order | PositiveIntegerField | |

Constraints: unique `(parent, name)` and unique `name` among roots, both only for non-deleted rows;
check `parent_id <> id`. Cycles (moving a node under its own subtree) are rejected by the service.
Indexes: `(parent, sort_order)`, `path`, `grade`.

### Lesson (`apps.library`)
| Field | Type | Notes |
|---|---|---|
| category | FK → Category, `PROTECT` | Lessons are important content; moving them must be explicit. |
| title | CharField(200) | |
| description | TextField, blank | |
| sort_order | PositiveIntegerField | |
| is_published | Boolean, default False | Volunteers create drafts; supervisors and above publish. |
| published_at | DateTimeField, null | |
| created_by | FK → User, `PROTECT` | Audit trail; users are only soft-deleted. |

Constraints: unique `(category, title)` for non-deleted rows; check
`is_published = false OR published_at IS NOT NULL`. Index `(category, is_published, sort_order)`.

### LessonResource (`apps.library`)
| Field | Type | Notes |
|---|---|---|
| lesson | FK → Lesson, `CASCADE` | A resource has no meaning without its lesson; hard deletes are rare (soft delete). |
| kind | CharField(choices) | `document`, `audio_book`, `video`, `audio_clip`. |
| title | CharField(200) | |
| url | URLField | Any host is accepted (no domain allow-list). Only `http`/`https` schemes, to block `javascript:`/`data:` links. |
| duration_seconds | PositiveIntegerField, null | |
| sort_order | PositiveIntegerField | |

Constraints: unique `(lesson, url)` for non-deleted rows; check
`duration_seconds IS NULL OR kind <> 'document'`. Index `(lesson, sort_order)`.

### AccessCode (`apps.access_codes`) — see ADR 0003
| Field | Type | Notes |
|---|---|---|
| label | CharField(100) | e.g. "الصف الثالث 2026". The UI warns: never a student's name. |
| code | CharField(10), unique | 10 random digits (`secrets`), stored retrievable so staff can re-share it. |
| grants_full_access | Boolean, default False | Explicit flag so an empty scope never opens everything by accident. |
| grades | M2M → Grade | Opens every published lesson in categories of these grades. |
| categories | M2M → Category | General categories only (`grade IS NULL`, enforced by the service); opens their whole subtree. |
| expires_at | DateTimeField, null | |
| revoked_at | DateTimeField, null | |
| last_used_at | DateTimeField, null | |
| created_by | FK → User, `PROTECT` | |

A code must have `grants_full_access` or at least one grade or category (service rule: M2M cannot
be checked by the database). Index `(revoked_at, expires_at)`.

### Visibility rule for code holders
A published, non-deleted lesson is visible when the code is active (not revoked, not expired) and
`grants_full_access`, or the lesson's category grade is in `code.grades`, or the lesson's category
is in the subtree of one of `code.categories`.

```mermaid
erDiagram
    USER ||--o{ LESSON : "created_by"
    USER ||--o{ ACCESS_CODE : "created_by"
    GRADE ||--o{ CATEGORY : "grade (optional, inherited)"
    CATEGORY ||--o{ CATEGORY : "parent"
    CATEGORY ||--o{ LESSON : "contains"
    LESSON ||--o{ LESSON_RESOURCE : "has"
    ACCESS_CODE }o--o{ GRADE : "opens"
    ACCESS_CODE }o--o{ CATEGORY : "opens (general only)"
```

### Deletion rules (services)
- A grade cannot be deleted while active categories or active (not revoked) access codes use it.
- A category cannot be deleted while it has active subcategories or lessons, or while an active
  access code opens it.
- Deleting a lesson keeps its resources untouched; selectors hide resources of deleted lessons.
- Restores require an active parent (category, lesson) and re-check unique names.
- Users are soft-deleted (`deleted_at` set, `is_active` false); emails stay unique.

## Alternatives considered
- **Grade on Lesson** instead of Category: rejected by the product owner; grade belongs to the
  category tree so a whole branch maps to one grade.
- **Adjacency list only** (recursive queries): Django has no portable recursive CTE; the
  materialized path keeps subtree queries to one indexed query.
- **Four URL fields on Lesson**: a lesson can have several clips, so resources are rows.

## Consequences
- Services own `path` and inherited `grade`; any direct write bypassing services can corrupt the
  tree. Admin edits go through the same services.
- Moving a large subtree rewrites every descendant row (acceptable at school-library scale).
