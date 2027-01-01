# 0006 — Django admin is read-only for library content

- Status: Accepted
- Date: 2027-01-01

## Context
Category `path` and inherited `grade`, lesson publishing and access-code generation are maintained
by services. Django admin add/change forms save models directly, which would bypass those rules
(for example, a category moved in the admin would leave its subtree with wrong paths). The brief
also forbids a second way of doing something the codebase already does one way.

## Decision
- Admin for Grade, Category, Lesson, LessonResource and AccessCode is **view-only**: no add, no
  change, no hard delete.
- Each of those admins offers **Soft delete** and **Restore** actions that call the model's
  services, so business rules (e.g. "category not empty", "grade in use") apply there too.
  Shared base classes: `apps.core.admin.SoftDeleteAdmin` and `ServiceOnlyAdmin`.
- Content is created and edited in the app (Phase 4), through the same services as the API.
- Staff accounts are the exception: they are managed in the admin (Django's `UserAdmin`), with
  soft delete/restore actions and no hard delete.

## Alternatives
- **Admin forms that call services**: possible (dry-run validation in the form, service call in
  `save_form`) but complex and easy to get subtly wrong; revisit if staff need admin editing.

## Consequences
- Until Phase 4 ships, content can only be created in code (tests, `manage.py shell`).
- One write path for content: services.
