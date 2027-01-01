import pytest
from django.contrib.auth.models import AnonymousUser
from django.core.handlers.wsgi import WSGIRequest
from rest_framework.test import APIRequestFactory

from apps.core.permissions import (
    CanEditLessons,
    CanManageAccessCodes,
    CanManageCategories,
    CanPublishLessons,
    IsStaffMember,
)
from apps.core.roles import Capability, Role, capabilities_for
from apps.library.api.permissions import CanEditLessonObject
from apps.library.services import lesson_publish
from apps.users.services import user_delete
from tests.factories import LessonFactory, LessonResourceFactory, UserFactory

factory = APIRequestFactory()

# The CLAUDE.md role matrix, as data.
MATRIX = {
    CanManageCategories: {Role.PRINCIPAL, Role.ASSISTANT_PRINCIPAL, Role.SUPERVISOR},
    CanEditLessons: set(Role),
    CanPublishLessons: {Role.PRINCIPAL, Role.ASSISTANT_PRINCIPAL, Role.SUPERVISOR},
    CanManageAccessCodes: {Role.PRINCIPAL, Role.ASSISTANT_PRINCIPAL, Role.SUPERVISOR},
}


def _request_for(user: object) -> WSGIRequest:
    request = factory.get("/api/v1/")
    request.user = user
    return request


@pytest.mark.django_db
@pytest.mark.parametrize("permission_class", list(MATRIX))
@pytest.mark.parametrize("role", list(Role))
def test_role_matrix(permission_class: type, role: Role) -> None:
    user = UserFactory(role=role)

    allowed = permission_class().has_permission(_request_for(user), view=None)

    assert allowed is (role in MATRIX[permission_class])


@pytest.mark.django_db
@pytest.mark.parametrize("permission_class", [IsStaffMember, *MATRIX])
def test_anonymous_and_deleted_users_have_no_permissions(permission_class: type) -> None:
    deleted = user_delete(user=UserFactory(role=Role.PRINCIPAL))

    for user in (AnonymousUser(), deleted):
        assert not permission_class().has_permission(_request_for(user), view=None)


def test_only_principals_and_assistants_manage_staff() -> None:
    managers = {role for role in Role if Capability.MANAGE_STAFF in capabilities_for(role)}

    assert managers == {Role.PRINCIPAL, Role.ASSISTANT_PRINCIPAL}


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("role", "published", "allowed"),
    [
        (Role.VOLUNTEER, False, True),
        (Role.VOLUNTEER, True, False),
        (Role.SUPERVISOR, True, True),
        (Role.PRINCIPAL, True, True),
    ],
)
def test_volunteers_edit_drafts_only(role: Role, published: bool, allowed: bool) -> None:
    lesson = LessonFactory()
    if published:
        lesson_publish(lesson=lesson)
    resource = LessonResourceFactory(lesson=lesson)
    request = _request_for(UserFactory(role=role))
    permission = CanEditLessonObject()

    assert permission.has_object_permission(request, None, lesson) is allowed
    assert permission.has_object_permission(request, None, resource) is allowed
