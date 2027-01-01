from django.db import transaction
from django.db.models import QuerySet, Value
from django.db.models.functions import Concat, Substr
from django.utils import timezone

from apps.core.exceptions import ApplicationError
from apps.core.models import BaseModel
from apps.library.models import Category, Grade


def _require_not_deleted(instance: BaseModel) -> None:
    if instance.deleted_at is not None:
        raise ApplicationError("already_deleted", f"{instance} is already deleted.")


def _require_deleted(instance: BaseModel) -> None:
    if instance.deleted_at is None:
        raise ApplicationError("not_deleted", f"{instance} is not deleted.")


# --- Grade ---


@transaction.atomic
def grade_create(*, name: str, sort_order: int = 0) -> Grade:
    grade = Grade(name=name, sort_order=sort_order)
    grade.full_clean()
    grade.save()
    return grade


@transaction.atomic
def grade_update(*, grade: Grade, name: str, sort_order: int) -> Grade:
    _require_not_deleted(grade)
    grade.name = name
    grade.sort_order = sort_order
    grade.full_clean()
    grade.save()
    return grade


@transaction.atomic
def grade_delete(*, grade: Grade) -> Grade:
    _require_not_deleted(grade)
    if grade.categories.filter(deleted_at__isnull=True).exists():
        raise ApplicationError("grade_in_use", "Categories still use this grade.")
    grade.deleted_at = timezone.now()
    grade.save(update_fields=["deleted_at", "updated_at"])
    return grade


@transaction.atomic
def grade_restore(*, grade: Grade) -> Grade:
    _require_deleted(grade)
    grade.deleted_at = None
    grade.full_clean()
    grade.save(update_fields=["deleted_at", "updated_at"])
    return grade


# --- Category ---


def _require_active_grade(grade: Grade | None) -> None:
    if grade is not None and grade.deleted_at is not None:
        raise ApplicationError("grade_deleted", "The selected grade is deleted.")


def _require_active_parent(parent: Category | None) -> None:
    if parent is not None and parent.deleted_at is not None:
        raise ApplicationError("parent_deleted", "The parent category is deleted.")


def _inherited_grade(*, parent: Category | None, grade: Grade | None) -> Grade | None:
    """Return the grade a category must have under `parent`."""
    if parent is None or parent.grade_id is None:
        return grade
    if grade is not None and grade.pk != parent.grade_id:
        raise ApplicationError(
            "grade_inherited",
            "A category under a graded category always has its parent's grade.",
        )
    return parent.grade


def _category_path(*, parent: Category | None, category_id: int) -> str:
    prefix = parent.path if parent is not None else "/"
    return f"{prefix}{category_id}/"


def _require_path_fits(path_length: int) -> None:
    if path_length > Category.PATH_MAX_LENGTH:
        raise ApplicationError("category_too_deep", "The category tree is too deep.")


def _descendants(category: Category, *, path: str | None = None) -> QuerySet[Category]:
    """All descendants, deleted ones included, so restores find a consistent tree."""
    prefix = path if path is not None else category.path
    return Category.objects.filter(path__startswith=prefix).exclude(pk=category.pk)


def _apply_grade_to_descendants(category: Category) -> None:
    _descendants(category).update(grade=category.grade, updated_at=timezone.now())


@transaction.atomic
def category_create(
    *,
    name: str,
    parent: Category | None = None,
    grade: Grade | None = None,
    description: str = "",
    sort_order: int = 0,
) -> Category:
    _require_active_parent(parent)
    _require_active_grade(grade)
    category = Category(
        name=name,
        parent=parent,
        grade=_inherited_grade(parent=parent, grade=grade),
        description=description,
        sort_order=sort_order,
    )
    category.full_clean(exclude=["path"])
    category.save()
    category.path = _category_path(parent=parent, category_id=category.pk)
    _require_path_fits(len(category.path))
    category.save(update_fields=["path"])
    return category


@transaction.atomic
def category_update(
    *,
    category: Category,
    name: str,
    description: str,
    sort_order: int,
    grade: Grade | None,
) -> Category:
    """Update a category; a grade change is applied to the whole subtree."""
    _require_not_deleted(category)
    _require_active_grade(grade)
    new_grade = _inherited_grade(parent=category.parent, grade=grade)
    grade_changed = category.grade_id != (new_grade.pk if new_grade else None)
    category.name = name
    category.description = description
    category.sort_order = sort_order
    category.grade = new_grade
    category.full_clean(exclude=["path"])
    category.save()
    if grade_changed:
        _apply_grade_to_descendants(category)
    return category


@transaction.atomic
def category_move(*, category: Category, parent: Category | None) -> Category:
    """Move a category with its subtree under `parent` (None = root)."""
    _require_not_deleted(category)
    _require_active_parent(parent)
    if parent is not None and parent.path.startswith(category.path):
        raise ApplicationError("category_cycle", "A category cannot move under its own subtree.")

    old_path = category.path
    new_path = _category_path(parent=parent, category_id=category.pk)
    deepest = max(
        (len(path) for path in _descendants(category).values_list("path", flat=True)),
        default=len(old_path),
    )
    _require_path_fits(deepest - len(old_path) + len(new_path))

    previous_grade_id = category.grade_id
    category.parent = parent
    if parent is not None and parent.grade_id is not None:
        category.grade = parent.grade
    category.full_clean(exclude=["path"])
    category.path = new_path
    category.save()

    _descendants(category, path=old_path).update(
        path=Concat(Value(new_path), Substr("path", len(old_path) + 1)),
        updated_at=timezone.now(),
    )
    if category.grade_id != previous_grade_id:
        _apply_grade_to_descendants(category)
    return category


@transaction.atomic
def category_delete(*, category: Category) -> Category:
    _require_not_deleted(category)
    if category.children.filter(deleted_at__isnull=True).exists():
        raise ApplicationError("category_not_empty", "Delete or move the subcategories first.")
    category.deleted_at = timezone.now()
    category.save(update_fields=["deleted_at", "updated_at"])
    return category


@transaction.atomic
def category_restore(*, category: Category) -> Category:
    _require_deleted(category)
    _require_active_parent(category.parent)
    _require_active_grade(category.grade)
    category.deleted_at = None
    category.full_clean(exclude=["path"])
    category.save(update_fields=["deleted_at", "updated_at"])
    return category
