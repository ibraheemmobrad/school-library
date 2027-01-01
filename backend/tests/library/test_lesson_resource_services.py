import pytest
from django.core.exceptions import ValidationError

from apps.core.exceptions import ApplicationError
from apps.library.models import ResourceKind
from apps.library.selectors import lesson_resource_list
from apps.library.services import (
    lesson_delete,
    lesson_resource_create,
    lesson_resource_delete,
    lesson_resource_restore,
    lesson_resource_update,
)
from tests.factories import LessonFactory, LessonResourceFactory

DRIVE_URL = "https://drive.google.com/file/d/abc123/view"


@pytest.mark.django_db
def test_create_resource_link() -> None:
    resource = lesson_resource_create(
        lesson=LessonFactory(),
        kind=ResourceKind.VIDEO,
        title="شرح الدرس",
        url=DRIVE_URL,
        duration_seconds=300,
    )

    assert resource.pk is not None
    assert resource.duration_seconds == 300


@pytest.mark.django_db
@pytest.mark.parametrize(
    "url",
    [
        "https://drive.google.com/file/d/x/view",
        "https://www.youtube.com/watch?v=abc",
        "http://school.example.org/books/math.docx",
    ],
)
def test_any_http_host_is_accepted(url: str) -> None:
    resource = lesson_resource_create(
        lesson=LessonFactory(), kind=ResourceKind.DOCUMENT, title="كتاب", url=url
    )

    assert resource.url == url


@pytest.mark.django_db
@pytest.mark.parametrize(
    "url",
    ["javascript:alert(1)", "data:text/html,<script>alert(1)</script>", "ftp://example.com/a"],
)
def test_non_http_schemes_are_rejected(url: str) -> None:
    with pytest.raises(ValidationError) as error:
        lesson_resource_create(
            lesson=LessonFactory(), kind=ResourceKind.DOCUMENT, title="كتاب", url=url
        )

    assert "url" in error.value.message_dict


@pytest.mark.django_db
def test_documents_cannot_have_a_duration() -> None:
    with pytest.raises(ValidationError):
        lesson_resource_create(
            lesson=LessonFactory(),
            kind=ResourceKind.DOCUMENT,
            title="كتاب",
            url=DRIVE_URL,
            duration_seconds=60,
        )


@pytest.mark.django_db
def test_unknown_kind_is_rejected() -> None:
    with pytest.raises(ValidationError) as error:
        lesson_resource_create(lesson=LessonFactory(), kind="image", title="صورة", url=DRIVE_URL)

    assert "kind" in error.value.message_dict


@pytest.mark.django_db
def test_same_url_twice_in_one_lesson_is_rejected() -> None:
    lesson = LessonFactory()
    LessonResourceFactory(lesson=lesson, url=DRIVE_URL)

    with pytest.raises(ValidationError):
        lesson_resource_create(lesson=lesson, kind=ResourceKind.VIDEO, title="مكرر", url=DRIVE_URL)


@pytest.mark.django_db
def test_create_rejects_deleted_lesson() -> None:
    lesson = lesson_delete(lesson=LessonFactory())

    with pytest.raises(ApplicationError) as error:
        lesson_resource_create(lesson=lesson, kind=ResourceKind.VIDEO, title="x", url=DRIVE_URL)

    assert error.value.code == "lesson_deleted"


@pytest.mark.django_db
def test_update_changes_resource() -> None:
    resource = LessonResourceFactory()

    lesson_resource_update(
        resource=resource,
        kind=ResourceKind.AUDIO_CLIP,
        title="مقطع",
        url=DRIVE_URL,
        duration_seconds=45,
        sort_order=2,
    )

    resource.refresh_from_db()
    assert (resource.kind, resource.duration_seconds) == (ResourceKind.AUDIO_CLIP, 45)


@pytest.mark.django_db
def test_restore_requires_active_lesson() -> None:
    resource = lesson_resource_delete(resource=LessonResourceFactory())
    lesson_delete(lesson=resource.lesson)

    with pytest.raises(ApplicationError) as error:
        lesson_resource_restore(resource=resource)

    assert error.value.code == "lesson_deleted"


@pytest.mark.django_db
def test_resource_list_hides_deleted_resources_and_resources_of_deleted_lessons() -> None:
    lesson = LessonFactory()
    second = LessonResourceFactory(lesson=lesson, sort_order=2)
    first = LessonResourceFactory(lesson=lesson, sort_order=1)
    lesson_resource_delete(resource=LessonResourceFactory(lesson=lesson))

    assert list(lesson_resource_list(lesson=lesson)) == [first, second]

    lesson_delete(lesson=lesson)
    assert list(lesson_resource_list(lesson=lesson)) == []
