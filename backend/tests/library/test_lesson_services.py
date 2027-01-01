import pytest
import time_machine
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from pytest_django.fixtures import DjangoAssertNumQueries

from apps.core.exceptions import ApplicationError
from apps.library.models import Lesson
from apps.library.selectors import lesson_get, lesson_list
from apps.library.services import (
    category_delete,
    lesson_create,
    lesson_delete,
    lesson_publish,
    lesson_restore,
    lesson_unpublish,
    lesson_update,
)
from tests.factories import CategoryFactory, LessonFactory, UserFactory


@pytest.mark.django_db
def test_lesson_create_makes_a_draft_owned_by_actor() -> None:
    actor = UserFactory()

    lesson = lesson_create(actor=actor, category=CategoryFactory(), title="الكسور")

    assert not lesson.is_published
    assert lesson.published_at is None
    assert lesson.created_by == actor


@pytest.mark.django_db
def test_lesson_create_rejects_deleted_category() -> None:
    category = category_delete(category=CategoryFactory())

    with pytest.raises(ApplicationError) as error:
        lesson_create(actor=UserFactory(), category=category, title="الكسور")

    assert error.value.code == "category_deleted"


@pytest.mark.django_db
def test_lesson_titles_are_unique_per_category() -> None:
    category = CategoryFactory()
    LessonFactory(category=category, title="الكسور")

    lesson_create(actor=UserFactory(), category=CategoryFactory(), title="الكسور")
    with pytest.raises(ValidationError):
        lesson_create(actor=UserFactory(), category=category, title="الكسور")


@pytest.mark.django_db
def test_lesson_update_can_move_lesson_to_another_category() -> None:
    lesson = LessonFactory()
    target = CategoryFactory()

    lesson_update(lesson=lesson, category=target, title="جديد", description="وصف", sort_order=3)

    lesson.refresh_from_db()
    assert (lesson.category, lesson.title, lesson.sort_order) == (target, "جديد", 3)


@pytest.mark.django_db
@time_machine.travel("2027-02-01 08:00:00+03:00", tick=False)
def test_publish_sets_published_at() -> None:
    lesson = lesson_publish(lesson=LessonFactory())

    assert lesson.is_published
    assert lesson.published_at == timezone.now()


@pytest.mark.django_db
def test_publish_twice_is_rejected() -> None:
    lesson = lesson_publish(lesson=LessonFactory())

    with pytest.raises(ApplicationError) as error:
        lesson_publish(lesson=lesson)

    assert error.value.code == "already_published"


@pytest.mark.django_db
def test_unpublish_clears_published_state() -> None:
    lesson = lesson_unpublish(lesson=lesson_publish(lesson=LessonFactory()))

    assert not lesson.is_published
    assert lesson.published_at is None


@pytest.mark.django_db
def test_unpublish_draft_is_rejected() -> None:
    with pytest.raises(ApplicationError) as error:
        lesson_unpublish(lesson=LessonFactory())

    assert error.value.code == "not_published"


@pytest.mark.django_db
def test_database_rejects_published_lesson_without_date() -> None:
    lesson = LessonFactory()

    with pytest.raises(IntegrityError), transaction.atomic():
        Lesson.objects.filter(pk=lesson.pk).update(is_published=True)


@pytest.mark.django_db
def test_category_with_active_lessons_cannot_be_deleted() -> None:
    lesson = LessonFactory()

    with pytest.raises(ApplicationError) as error:
        category_delete(category=lesson.category)

    assert error.value.code == "category_not_empty"


@pytest.mark.django_db
def test_lesson_restore_requires_active_category() -> None:
    lesson = lesson_delete(lesson=LessonFactory())
    category_delete(category=lesson.category)

    with pytest.raises(ApplicationError) as error:
        lesson_restore(lesson=lesson)

    assert error.value.code == "category_deleted"


@pytest.mark.django_db
def test_lesson_restore_reactivates_lesson() -> None:
    lesson = lesson_delete(lesson=LessonFactory())

    lesson_restore(lesson=lesson)

    lesson.refresh_from_db()
    assert lesson.deleted_at is None


@pytest.mark.django_db
def test_lesson_list_filters_by_category_without_extra_queries(
    django_assert_num_queries: DjangoAssertNumQueries,
) -> None:
    category = CategoryFactory()
    kept = LessonFactory.create_batch(3, category=category)
    lesson_delete(lesson=LessonFactory(category=category))
    LessonFactory()

    with django_assert_num_queries(1):
        lessons = list(lesson_list(category=category))
        labels = [(lesson.category.name, lesson.created_by.email) for lesson in lessons]

    assert set(lessons) == set(kept)
    assert len(labels) == 3


@pytest.mark.django_db
def test_lesson_get_returns_drafts_for_staff() -> None:
    lesson = LessonFactory()

    assert lesson_get(public_id=lesson.public_id) == lesson
