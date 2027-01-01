from uuid import UUID

from django.db.models import Q, QuerySet
from django.utils import timezone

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


def _active_access_codes() -> QuerySet[AccessCode]:
    return AccessCode.objects.filter(
        Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now()),
        deleted_at__isnull=True,
        revoked_at__isnull=True,
    )


def access_code_get_active_by_code(*, code: str) -> AccessCode | None:
    return _active_access_codes().filter(code=code).first()


def access_code_get_active_by_id(*, access_code_id: int) -> AccessCode | None:
    return _active_access_codes().filter(pk=access_code_id).first()
