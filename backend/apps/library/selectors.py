from uuid import UUID

from django.db.models import QuerySet

from apps.library.models import Category, Grade


def grade_list() -> QuerySet[Grade]:
    return Grade.objects.filter(deleted_at__isnull=True).order_by("sort_order", "name")


def grade_get(*, public_id: UUID) -> Grade | None:
    return grade_list().filter(public_id=public_id).first()


def category_list() -> QuerySet[Category]:
    return (
        Category.objects.filter(deleted_at__isnull=True)
        .select_related("grade", "parent")
        .order_by("sort_order", "name")
    )


def category_get(*, public_id: UUID) -> Category | None:
    return category_list().filter(public_id=public_id).first()
