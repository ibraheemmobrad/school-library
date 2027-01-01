import pytest
from django.db.models import Model
from django.test import Client

from tests.factories import (
    AccessCodeFactory,
    CategoryFactory,
    GradeFactory,
    LessonFactory,
    LessonResourceFactory,
    UserFactory,
)

ADMIN_CASES = [
    pytest.param(GradeFactory, "/admin/library/grade/", id="grade"),
    pytest.param(CategoryFactory, "/admin/library/category/", id="category"),
    pytest.param(LessonFactory, "/admin/library/lesson/", id="lesson"),
    pytest.param(LessonResourceFactory, "/admin/library/lessonresource/", id="lesson-resource"),
    pytest.param(AccessCodeFactory, "/admin/access_codes/accesscode/", id="access-code"),
]


@pytest.fixture
def superuser_client(client: Client) -> Client:
    client.force_login(UserFactory(is_staff=True, is_superuser=True))
    return client


@pytest.mark.django_db
@pytest.mark.parametrize(("factory", "url"), ADMIN_CASES)
def test_changelist_and_detail_load(superuser_client: Client, factory: type, url: str) -> None:
    obj: Model = factory()

    assert superuser_client.get(url).status_code == 200
    assert superuser_client.get(f"{url}?status=deleted").status_code == 200
    assert superuser_client.get(f"{url}{obj.pk}/change/").status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize(("factory", "url"), ADMIN_CASES)
def test_content_cannot_be_added_or_hard_deleted(
    superuser_client: Client, factory: type, url: str
) -> None:
    obj: Model = factory()

    assert superuser_client.get(f"{url}add/").status_code == 403
    assert superuser_client.get(f"{url}{obj.pk}/delete/").status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize(("factory", "url"), ADMIN_CASES)
def test_soft_delete_then_restore_actions(
    superuser_client: Client, factory: type, url: str
) -> None:
    obj: Model = factory()

    superuser_client.post(url, {"action": "soft_delete_selected", "_selected_action": [obj.pk]})
    obj.refresh_from_db()
    assert obj.deleted_at is not None

    superuser_client.post(url, {"action": "restore_selected", "_selected_action": [obj.pk]})
    obj.refresh_from_db()
    assert obj.deleted_at is None
