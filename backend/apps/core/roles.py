"""Single source of truth for staff roles. Permission classes (Phase 2) build on these sets."""

from django.db import models


class Role(models.TextChoices):
    PRINCIPAL = "principal", "Principal"
    ASSISTANT_PRINCIPAL = "assistant_principal", "Assistant principal"
    SUPERVISOR = "supervisor", "Supervisor"
    VOLUNTEER = "volunteer", "Volunteer"


CONTENT_MANAGER_ROLES = frozenset({Role.PRINCIPAL, Role.ASSISTANT_PRINCIPAL, Role.SUPERVISOR})
CONTENT_EDITOR_ROLES = CONTENT_MANAGER_ROLES | {Role.VOLUNTEER}
ACCESS_CODE_MANAGER_ROLES = CONTENT_MANAGER_ROLES
STAFF_ACCOUNT_MANAGER_ROLES = frozenset({Role.PRINCIPAL, Role.ASSISTANT_PRINCIPAL})
