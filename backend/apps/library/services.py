from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import ApplicationError
from apps.core.models import BaseModel
from apps.library.models import Grade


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
