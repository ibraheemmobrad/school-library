from datetime import timedelta

import pytest
import time_machine
from django.utils import timezone
from pytest_django.fixtures import DjangoAssertNumQueries

from apps.access_codes.selectors import access_code_get, access_code_list
from apps.access_codes.services import (
    access_code_create,
    access_code_delete,
    access_code_regenerate,
    access_code_restore,
    access_code_revoke,
    access_code_update,
)
from apps.core.exceptions import ApplicationError
from apps.library.services import category_delete, grade_delete
from tests.factories import AccessCodeFactory, CategoryFactory, GradeFactory, UserFactory

NOW = "2027-03-01 09:00:00+03:00"


@pytest.mark.django_db
def test_create_generates_a_ten_digit_code_and_saves_scope() -> None:
    grade = GradeFactory()
    stories = CategoryFactory()
    actor = UserFactory()

    access_code = access_code_create(
        actor=actor, label="الصف الثالث", grades=[grade], categories=[stories]
    )

    assert access_code.code.isdigit()
    assert len(access_code.code) == 10
    assert list(access_code.grades.all()) == [grade]
    assert list(access_code.categories.all()) == [stories]
    assert access_code.created_by == actor


@pytest.mark.django_db
def test_generated_codes_are_unique() -> None:
    codes = {AccessCodeFactory().code for _ in range(20)}

    assert len(codes) == 20


@pytest.mark.django_db
def test_generation_retries_on_collision(monkeypatch: pytest.MonkeyPatch) -> None:
    existing = AccessCodeFactory()
    draws = iter([int(existing.code), 1234567890])
    monkeypatch.setattr("apps.access_codes.services.secrets.randbelow", lambda _: next(draws))

    assert AccessCodeFactory().code == "1234567890"


@pytest.mark.django_db
def test_codes_keep_leading_zeros(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("apps.access_codes.services.secrets.randbelow", lambda _: 42)

    assert AccessCodeFactory().code == "0000000042"


@pytest.mark.django_db
def test_generation_gives_up_after_repeated_collisions(monkeypatch: pytest.MonkeyPatch) -> None:
    existing = AccessCodeFactory()
    monkeypatch.setattr(
        "apps.access_codes.services.secrets.randbelow", lambda _: int(existing.code)
    )

    with pytest.raises(ApplicationError) as error:
        AccessCodeFactory()

    assert error.value.code == "code_generation_failed"


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("full_access", "with_grade", "expected_code"),
    [(False, False, "empty_scope"), (True, True, "scope_with_full_access")],
)
def test_scope_must_be_explicit(full_access: bool, with_grade: bool, expected_code: str) -> None:
    grades = [GradeFactory()] if with_grade else []

    with pytest.raises(ApplicationError) as error:
        access_code_create(
            actor=UserFactory(), label="x", grants_full_access=full_access, grades=grades
        )

    assert error.value.code == expected_code


@pytest.mark.django_db
def test_only_general_categories_can_be_selected() -> None:
    graded = CategoryFactory(grade=GradeFactory())

    with pytest.raises(ApplicationError) as error:
        access_code_create(actor=UserFactory(), label="x", categories=[graded])

    assert error.value.code == "category_not_general"


@pytest.mark.django_db
def test_deleted_grades_and_categories_cannot_be_selected() -> None:
    grade = grade_delete(grade=GradeFactory())
    category = category_delete(category=CategoryFactory())

    with pytest.raises(ApplicationError) as grade_error:
        access_code_create(actor=UserFactory(), label="x", grades=[grade])
    with pytest.raises(ApplicationError) as category_error:
        access_code_create(actor=UserFactory(), label="y", categories=[category])

    assert grade_error.value.code == "grade_deleted"
    assert category_error.value.code == "category_deleted"


@pytest.mark.django_db
@time_machine.travel(NOW, tick=False)
def test_expiry_must_be_in_the_future() -> None:
    with pytest.raises(ApplicationError) as error:
        AccessCodeFactory(expires_at=timezone.now())

    assert error.value.code == "expiry_in_past"


@pytest.mark.django_db
def test_is_active_follows_expiry_revocation_and_deletion() -> None:
    with time_machine.travel(NOW, tick=False):
        expiring = AccessCodeFactory(expires_at=timezone.now() + timedelta(days=1))
        revoked = access_code_revoke(access_code=AccessCodeFactory())
        deleted = access_code_delete(access_code=AccessCodeFactory())
        assert expiring.is_active
        assert not revoked.is_active
        assert not deleted.is_active

    with time_machine.travel("2027-03-02 09:00:01+03:00", tick=False):
        assert not expiring.is_active


@pytest.mark.django_db
def test_update_replaces_scope() -> None:
    access_code = AccessCodeFactory()
    grade = GradeFactory()

    access_code_update(
        access_code=access_code,
        label="جديد",
        grants_full_access=False,
        grades=[grade],
        categories=[],
        expires_at=None,
    )

    access_code.refresh_from_db()
    assert access_code.label == "جديد"
    assert not access_code.grants_full_access
    assert list(access_code.grades.all()) == [grade]


@pytest.mark.django_db
def test_regenerate_changes_the_code() -> None:
    access_code = AccessCodeFactory()
    old_code = access_code.code

    access_code_regenerate(access_code=access_code)

    access_code.refresh_from_db()
    assert access_code.code != old_code


@pytest.mark.django_db
@pytest.mark.parametrize("operation", ["update", "regenerate", "revoke"])
def test_revoked_codes_cannot_be_changed(operation: str) -> None:
    access_code = access_code_revoke(access_code=AccessCodeFactory())

    with pytest.raises(ApplicationError) as error:
        if operation == "update":
            access_code_update(
                access_code=access_code,
                label="x",
                grants_full_access=True,
                grades=[],
                categories=[],
                expires_at=None,
            )
        elif operation == "regenerate":
            access_code_regenerate(access_code=access_code)
        else:
            access_code_revoke(access_code=access_code)

    assert error.value.code == "code_revoked"


@pytest.mark.django_db
def test_delete_and_restore() -> None:
    access_code = access_code_delete(access_code=AccessCodeFactory())

    with pytest.raises(ApplicationError):
        access_code_delete(access_code=access_code)
    access_code_restore(access_code=access_code)

    assert access_code.deleted_at is None


@pytest.mark.django_db
def test_grade_opened_by_an_active_code_cannot_be_deleted() -> None:
    grade = GradeFactory()
    access_code = access_code_create(actor=UserFactory(), label="x", grades=[grade])

    with pytest.raises(ApplicationError) as error:
        grade_delete(grade=grade)
    assert error.value.code == "grade_in_use"

    access_code_revoke(access_code=access_code)
    grade_delete(grade=grade)


@pytest.mark.django_db
def test_category_opened_by_an_active_code_cannot_be_deleted() -> None:
    category = CategoryFactory()
    access_code_create(actor=UserFactory(), label="x", categories=[category])

    with pytest.raises(ApplicationError) as error:
        category_delete(category=category)

    assert error.value.code == "category_in_use"


@pytest.mark.django_db
def test_access_code_list_prefetches_scope(
    django_assert_num_queries: DjangoAssertNumQueries,
) -> None:
    for _ in range(3):
        access_code_create(
            actor=UserFactory(), label="x", grades=[GradeFactory()], categories=[CategoryFactory()]
        )
    access_code_delete(access_code=AccessCodeFactory())

    with django_assert_num_queries(3):
        access_codes = list(access_code_list())
        for access_code in access_codes:
            _ = access_code.created_by.email
            _ = [grade.name for grade in access_code.grades.all()]
            _ = [category.name for category in access_code.categories.all()]

    assert len(access_codes) == 3


@pytest.mark.django_db
def test_access_code_get_hides_deleted_codes() -> None:
    access_code = access_code_delete(access_code=AccessCodeFactory())

    assert access_code_get(public_id=access_code.public_id) is None
