from uuid import UUID

from django.db.models import QuerySet

from apps.library.models import Grade


def grade_list() -> QuerySet[Grade]:
    return Grade.objects.filter(deleted_at__isnull=True).order_by("sort_order", "name")


def grade_get(*, public_id: UUID) -> Grade | None:
    return grade_list().filter(public_id=public_id).first()
