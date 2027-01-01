from typing import ClassVar

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.core.roles import Capability, role_has_capability


def is_staff_member(user: object) -> bool:
    return bool(
        getattr(user, "is_authenticated", False)
        and getattr(user, "is_active", False)
        and getattr(user, "deleted_at", None) is None
    )


def user_has_capability(user: object, capability: Capability) -> bool:
    return is_staff_member(user) and role_has_capability(getattr(user, "role", ""), capability)


class IsStaffMember(BasePermission):
    def has_permission(self, request: Request, view: APIView) -> bool:
        return is_staff_member(request.user)


class HasCapability(BasePermission):
    """Base class: subclasses name the capability from apps.core.roles."""

    capability: ClassVar[Capability]

    def has_permission(self, request: Request, view: APIView) -> bool:
        return user_has_capability(request.user, self.capability)


class CanManageCategories(HasCapability):
    capability = Capability.MANAGE_CATEGORIES


class CanEditLessons(HasCapability):
    capability = Capability.EDIT_LESSONS


class CanPublishLessons(HasCapability):
    capability = Capability.PUBLISH_LESSONS


class CanManageAccessCodes(HasCapability):
    capability = Capability.MANAGE_ACCESS_CODES
