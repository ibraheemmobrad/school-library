"""Single source of truth for staff roles and what each role may do.

Server permission classes and the capabilities sent to the frontend both read this mapping.
"""

from enum import StrEnum

from django.db import models


class Role(models.TextChoices):
    PRINCIPAL = "principal", "Principal"
    ASSISTANT_PRINCIPAL = "assistant_principal", "Assistant principal"
    SUPERVISOR = "supervisor", "Supervisor"
    VOLUNTEER = "volunteer", "Volunteer"


class Capability(StrEnum):
    MANAGE_CATEGORIES = "manage_categories"  # grades and categories
    EDIT_LESSONS = "edit_lessons"  # create/edit lessons and resources (volunteers: drafts only)
    PUBLISH_LESSONS = "publish_lessons"  # publish, unpublish, delete lessons; edit published ones
    MANAGE_ACCESS_CODES = "manage_access_codes"
    MANAGE_STAFF = "manage_staff"  # staff accounts in the Django admin


CAPABILITY_VALUES: tuple[str, ...] = tuple(capability.value for capability in Capability)


_CONTENT_MANAGER = frozenset(
    {
        Capability.MANAGE_CATEGORIES,
        Capability.EDIT_LESSONS,
        Capability.PUBLISH_LESSONS,
        Capability.MANAGE_ACCESS_CODES,
    }
)

ROLE_CAPABILITIES: dict[str, frozenset[Capability]] = {
    Role.PRINCIPAL: _CONTENT_MANAGER | {Capability.MANAGE_STAFF},
    Role.ASSISTANT_PRINCIPAL: _CONTENT_MANAGER | {Capability.MANAGE_STAFF},
    Role.SUPERVISOR: _CONTENT_MANAGER,
    Role.VOLUNTEER: frozenset({Capability.EDIT_LESSONS}),
}


def role_has_capability(role: str, capability: Capability) -> bool:
    return capability in ROLE_CAPABILITIES.get(role, frozenset())


def capabilities_for(role: str) -> list[str]:
    return sorted(ROLE_CAPABILITIES.get(role, frozenset()))
