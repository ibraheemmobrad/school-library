import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from apps.core.exceptions import ApplicationError
from apps.library.models import Grade
from apps.library.selectors import grade_get, grade_list
from apps.library.services import grade_create, grade_delete, grade_restore, grade_update
from tests.factories import GradeFactory


@pytest.mark.django_db
def test_grade_create_persists_grade() -> None:
    grade = grade_create(name="الصف الأول", sort_order=1)

    assert grade.pk is not None
    assert grade.name == "الصف الأول"


@pytest.mark.django_db
def test_grade_create_rejects_duplicate_active_name() -> None:
    GradeFactory(name="الصف الأول")

    with pytest.raises(ValidationError):
        grade_create(name="الصف الأول")


@pytest.mark.django_db
def test_grade_create_allows_name_of_deleted_grade() -> None:
    grade_delete(grade=GradeFactory(name="الصف الأول"))

    grade = grade_create(name="الصف الأول")

    assert grade.deleted_at is None


@pytest.mark.django_db
def test_grade_create_rejects_blank_name() -> None:
    with pytest.raises(ValidationError):
        grade_create(name="")


@pytest.mark.django_db
def test_grade_update_changes_fields() -> None:
    grade = GradeFactory()

    grade_update(grade=grade, name="الصف الثاني", sort_order=7)

    grade.refresh_from_db()
    assert (grade.name, grade.sort_order) == ("الصف الثاني", 7)


@pytest.mark.django_db
def test_grade_update_rejects_deleted_grade() -> None:
    grade = grade_delete(grade=GradeFactory())

    with pytest.raises(ApplicationError) as error:
        grade_update(grade=grade, name="x", sort_order=0)

    assert error.value.code == "already_deleted"


@pytest.mark.django_db
def test_grade_restore_rejects_name_taken_meanwhile() -> None:
    deleted = grade_delete(grade=GradeFactory(name="الصف الأول"))
    GradeFactory(name="الصف الأول")

    with pytest.raises(ValidationError):
        grade_restore(grade=deleted)


@pytest.mark.django_db
def test_grade_restore_reactivates_grade() -> None:
    grade = grade_delete(grade=GradeFactory())

    grade_restore(grade=grade)

    grade.refresh_from_db()
    assert grade.deleted_at is None


@pytest.mark.django_db
def test_grade_list_excludes_deleted_and_orders_by_sort_order() -> None:
    second = GradeFactory(sort_order=2)
    first = GradeFactory(sort_order=1)
    grade_delete(grade=GradeFactory(sort_order=0))

    assert list(grade_list()) == [first, second]


@pytest.mark.django_db
def test_grade_get_returns_none_for_deleted_grade() -> None:
    grade = grade_delete(grade=GradeFactory())

    assert grade_get(public_id=grade.public_id) is None


@pytest.mark.django_db
def test_database_enforces_unique_active_grade_name() -> None:
    GradeFactory(name="الصف الأول")

    with pytest.raises(IntegrityError), transaction.atomic():
        Grade.objects.create(name="الصف الأول")
