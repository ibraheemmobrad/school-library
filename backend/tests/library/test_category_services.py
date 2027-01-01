import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from pytest_django.fixtures import DjangoAssertNumQueries

from apps.core.exceptions import ApplicationError
from apps.library.models import Category
from apps.library.selectors import category_get, category_list
from apps.library.services import (
    category_create,
    category_delete,
    category_move,
    category_restore,
    category_update,
    grade_delete,
)
from tests.factories import CategoryFactory, GradeFactory


def _reload(*categories: Category) -> None:
    for category in categories:
        category.refresh_from_db()


def _update(category: Category, **changes: object) -> Category:
    fields: dict[str, object] = {
        "name": category.name,
        "description": category.description,
        "sort_order": category.sort_order,
        "grade": category.grade,
    }
    fields.update(changes)
    return category_update(category=category, **fields)


# --- create ---


@pytest.mark.django_db
def test_create_builds_materialized_path() -> None:
    root = category_create(name="الكتب الدراسية")
    child = category_create(name="الرياضيات", parent=root)
    grandchild = category_create(name="الوحدة الأولى", parent=child)

    assert root.path == f"/{root.pk}/"
    assert child.path == f"/{root.pk}/{child.pk}/"
    assert grandchild.path == f"/{root.pk}/{child.pk}/{grandchild.pk}/"


@pytest.mark.django_db
def test_create_without_grade_is_general() -> None:
    assert category_create(name="القصص").is_general


@pytest.mark.django_db
def test_child_inherits_parent_grade() -> None:
    grade = GradeFactory()
    parent = CategoryFactory(grade=grade)

    child = category_create(name="العلوم", parent=parent)

    assert child.grade == grade


@pytest.mark.django_db
def test_child_cannot_have_a_different_grade_than_graded_parent() -> None:
    parent = CategoryFactory(grade=GradeFactory())

    with pytest.raises(ApplicationError) as error:
        category_create(name="العلوم", parent=parent, grade=GradeFactory())

    assert error.value.code == "grade_inherited"


@pytest.mark.django_db
def test_child_of_general_category_may_have_its_own_grade() -> None:
    grade = GradeFactory()
    parent = CategoryFactory()

    child = category_create(name="الصف الثالث", parent=parent, grade=grade)

    assert child.grade == grade


@pytest.mark.django_db
def test_create_rejects_deleted_parent_and_deleted_grade() -> None:
    parent = category_delete(category=CategoryFactory())
    grade = GradeFactory()
    grade_delete(grade=grade)

    with pytest.raises(ApplicationError) as parent_error:
        category_create(name="x", parent=parent)
    with pytest.raises(ApplicationError) as grade_error:
        category_create(name="y", grade=grade)

    assert parent_error.value.code == "parent_deleted"
    assert grade_error.value.code == "grade_deleted"


@pytest.mark.django_db
def test_sibling_names_are_unique_but_cousins_may_share_names() -> None:
    first_root = CategoryFactory(name="أ")
    second_root = CategoryFactory(name="ب")
    category_create(name="الرياضيات", parent=first_root)

    category_create(name="الرياضيات", parent=second_root)
    with pytest.raises(ValidationError):
        category_create(name="الرياضيات", parent=first_root)


@pytest.mark.django_db
def test_root_names_are_unique() -> None:
    CategoryFactory(name="القصص")

    with pytest.raises(ValidationError):
        category_create(name="القصص")


@pytest.mark.django_db
def test_database_rejects_duplicate_root_names() -> None:
    CategoryFactory(name="القصص")

    with pytest.raises(IntegrityError), transaction.atomic():
        Category.objects.create(name="القصص", path="/x/")


@pytest.mark.django_db
def test_database_rejects_category_as_its_own_parent() -> None:
    category = CategoryFactory()

    with pytest.raises(IntegrityError), transaction.atomic():
        Category.objects.filter(pk=category.pk).update(parent=category)


# --- update ---


@pytest.mark.django_db
def test_grade_change_applies_to_whole_subtree_including_deleted_nodes() -> None:
    root = CategoryFactory()
    child = CategoryFactory(parent=root)
    deleted_grandchild = category_delete(category=CategoryFactory(parent=child))
    grade = GradeFactory()

    _update(root, grade=grade)

    _reload(child, deleted_grandchild)
    assert child.grade == grade
    assert deleted_grandchild.grade == grade


@pytest.mark.django_db
def test_removing_grade_makes_subtree_general() -> None:
    root = CategoryFactory(grade=GradeFactory())
    child = CategoryFactory(parent=root)

    _update(root, grade=None)

    child.refresh_from_db()
    assert child.is_general


@pytest.mark.django_db
def test_update_rejects_grade_different_from_graded_parent() -> None:
    child = CategoryFactory(parent=CategoryFactory(grade=GradeFactory()))

    with pytest.raises(ApplicationError) as error:
        _update(child, grade=GradeFactory())

    assert error.value.code == "grade_inherited"


@pytest.mark.django_db
def test_update_rejects_deleted_category() -> None:
    category = category_delete(category=CategoryFactory())

    with pytest.raises(ApplicationError) as error:
        _update(category, name="جديد")

    assert error.value.code == "already_deleted"


# --- move ---


@pytest.mark.django_db
def test_move_rewrites_paths_of_the_whole_subtree() -> None:
    old_root = CategoryFactory()
    new_root = CategoryFactory()
    moved = CategoryFactory(parent=old_root)
    child = CategoryFactory(parent=moved)
    grandchild = CategoryFactory(parent=child)
    untouched = CategoryFactory(parent=old_root)

    category_move(category=moved, parent=new_root)

    _reload(moved, child, grandchild, untouched)
    assert moved.path == f"{new_root.path}{moved.pk}/"
    assert child.path == f"{moved.path}{child.pk}/"
    assert grandchild.path == f"{child.path}{grandchild.pk}/"
    assert untouched.path == f"{old_root.path}{untouched.pk}/"


@pytest.mark.django_db
def test_move_to_root() -> None:
    moved = CategoryFactory(parent=CategoryFactory())
    child = CategoryFactory(parent=moved)

    category_move(category=moved, parent=None)

    _reload(moved, child)
    assert moved.parent is None
    assert moved.path == f"/{moved.pk}/"
    assert child.path == f"/{moved.pk}/{child.pk}/"


@pytest.mark.django_db
def test_move_under_graded_parent_applies_its_grade_to_subtree() -> None:
    grade = GradeFactory()
    target = CategoryFactory(grade=grade)
    moved = CategoryFactory()
    child = CategoryFactory(parent=moved)

    category_move(category=moved, parent=target)

    _reload(moved, child)
    assert moved.grade == grade
    assert child.grade == grade


@pytest.mark.django_db
def test_move_under_general_parent_keeps_own_grade() -> None:
    grade = GradeFactory()
    moved = CategoryFactory(grade=grade)

    category_move(category=moved, parent=CategoryFactory())

    moved.refresh_from_db()
    assert moved.grade == grade


@pytest.mark.django_db
@pytest.mark.parametrize("target", ["self", "descendant"])
def test_move_rejects_cycles(target: str) -> None:
    moved = CategoryFactory()
    descendant = CategoryFactory(parent=CategoryFactory(parent=moved))
    new_parent = moved if target == "self" else descendant

    with pytest.raises(ApplicationError) as error:
        category_move(category=moved, parent=new_parent)

    assert error.value.code == "category_cycle"


@pytest.mark.django_db
def test_move_rejects_name_clash_with_new_siblings() -> None:
    target = CategoryFactory()
    CategoryFactory(name="الرياضيات", parent=target)
    moved = CategoryFactory(name="الرياضيات")

    with pytest.raises(ValidationError):
        category_move(category=moved, parent=target)


@pytest.mark.django_db
def test_move_rejects_trees_deeper_than_path_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    root = CategoryFactory()
    moved = CategoryFactory()
    CategoryFactory(parent=moved)
    monkeypatch.setattr(Category, "PATH_MAX_LENGTH", len(root.path) + 2)

    with pytest.raises(ApplicationError) as error:
        category_move(category=moved, parent=root)

    assert error.value.code == "category_too_deep"


# --- delete / restore ---


@pytest.mark.django_db
def test_delete_rejects_category_with_active_children() -> None:
    parent = CategoryFactory()
    CategoryFactory(parent=parent)

    with pytest.raises(ApplicationError) as error:
        category_delete(category=parent)

    assert error.value.code == "category_not_empty"


@pytest.mark.django_db
def test_delete_allowed_when_children_are_deleted() -> None:
    parent = CategoryFactory()
    category_delete(category=CategoryFactory(parent=parent))

    category_delete(category=parent)

    assert parent.deleted_at is not None


@pytest.mark.django_db
def test_restore_requires_active_parent() -> None:
    parent = CategoryFactory()
    child = category_delete(category=CategoryFactory(parent=parent))
    category_delete(category=parent)

    with pytest.raises(ApplicationError) as error:
        category_restore(category=child)

    assert error.value.code == "parent_deleted"


@pytest.mark.django_db
def test_restore_rejects_name_taken_meanwhile() -> None:
    deleted = category_delete(category=CategoryFactory(name="القصص"))
    CategoryFactory(name="القصص")

    with pytest.raises(ValidationError):
        category_restore(category=deleted)


@pytest.mark.django_db
def test_grade_in_use_by_active_category_cannot_be_deleted() -> None:
    grade = GradeFactory()
    CategoryFactory(grade=grade)

    with pytest.raises(ApplicationError) as error:
        grade_delete(grade=grade)

    assert error.value.code == "grade_in_use"


# --- selectors ---


@pytest.mark.django_db
def test_category_list_excludes_deleted(
    django_assert_num_queries: DjangoAssertNumQueries,
) -> None:
    kept = CategoryFactory(grade=GradeFactory())
    category_delete(category=CategoryFactory())

    with django_assert_num_queries(1):
        categories = list(category_list())
        grade_names = [category.grade.name for category in categories if category.grade]

    assert categories == [kept]
    assert grade_names == [kept.grade.name]


@pytest.mark.django_db
def test_category_get_by_public_id() -> None:
    category = CategoryFactory()

    assert category_get(public_id=category.public_id) == category
