from uuid import UUID

from django.db.models import QuerySet

from apps.access_codes.models import AccessCode


def access_code_list() -> QuerySet[AccessCode]:
    return (
        AccessCode.objects.filter(deleted_at__isnull=True)
        .select_related("created_by")
        .prefetch_related("grades", "categories")
        .order_by("-created_at")
    )


def access_code_get(*, public_id: UUID) -> AccessCode | None:
    return access_code_list().filter(public_id=public_id).first()
