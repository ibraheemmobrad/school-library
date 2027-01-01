from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.access_codes.models import AccessCode
from apps.core.permissions import is_staff_member


def is_code_holder(request: Request) -> bool:
    return isinstance(request.auth, AccessCode)


class HasLibraryAccess(BasePermission):
    """Staff, or a student/parent holding an active access code."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return is_staff_member(request.user) or is_code_holder(request)
