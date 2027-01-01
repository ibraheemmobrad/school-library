from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.core.permissions import user_has_capability
from apps.core.roles import Capability
from apps.library.models import Lesson, LessonResource


class CanEditLessonObject(BasePermission):
    """Editors may change drafts; only roles that can publish may change published lessons."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return user_has_capability(request.user, Capability.EDIT_LESSONS)

    def has_object_permission(
        self, request: Request, view: APIView, obj: Lesson | LessonResource
    ) -> bool:
        lesson = obj.lesson if isinstance(obj, LessonResource) else obj
        if user_has_capability(request.user, Capability.PUBLISH_LESSONS):
            return True
        return not lesson.is_published
