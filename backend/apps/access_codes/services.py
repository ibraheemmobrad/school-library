import secrets
from collections.abc import Sequence
from datetime import datetime

from django.db import transaction
from django.utils import timezone

from apps.access_codes.models import CODE_LENGTH, AccessCode
from apps.core.exceptions import ApplicationError
from apps.core.soft_delete import require_deleted, require_not_deleted
from apps.library.models import Category, Grade
from apps.users.models import User

_MAX_GENERATION_ATTEMPTS = 10


def _generate_unique_code() -> str:
    for _ in range(_MAX_GENERATION_ATTEMPTS):
        code = f"{secrets.randbelow(10**CODE_LENGTH):0{CODE_LENGTH}d}"
        if not AccessCode.objects.filter(code=code).exists():
            return code
    raise ApplicationError("code_generation_failed", "Could not generate a unique code.")


def _validate_scope(
    *, grants_full_access: bool, grades: Sequence[Grade], categories: Sequence[Category]
) -> None:
    if grants_full_access and (grades or categories):
        raise ApplicationError(
            "scope_with_full_access",
            "A full-access code cannot also be limited to grades or categories.",
        )
    if not grants_full_access and not grades and not categories:
        raise ApplicationError(
            "empty_scope", "Choose at least one grade or general category, or full access."
        )
    if any(grade.deleted_at is not None for grade in grades):
        raise ApplicationError("grade_deleted", "A selected grade is deleted.")
    if any(category.deleted_at is not None for category in categories):
        raise ApplicationError("category_deleted", "A selected category is deleted.")
    if any(not category.is_general for category in categories):
        raise ApplicationError(
            "category_not_general",
            "Only general categories can be selected; graded ones are opened through their grade.",
        )


def _validate_expiry(expires_at: datetime | None) -> None:
    if expires_at is not None and expires_at <= timezone.now():
        raise ApplicationError("expiry_in_past", "The expiry date must be in the future.")


def _require_usable(access_code: AccessCode) -> None:
    require_not_deleted(access_code)
    if access_code.revoked_at is not None:
        raise ApplicationError("code_revoked", "This access code is revoked.")


@transaction.atomic
def access_code_create(
    *,
    actor: User,
    label: str,
    grants_full_access: bool = False,
    grades: Sequence[Grade] = (),
    categories: Sequence[Category] = (),
    expires_at: datetime | None = None,
) -> AccessCode:
    _validate_scope(grants_full_access=grants_full_access, grades=grades, categories=categories)
    _validate_expiry(expires_at)
    access_code = AccessCode(
        label=label,
        code=_generate_unique_code(),
        grants_full_access=grants_full_access,
        expires_at=expires_at,
        created_by=actor,
    )
    access_code.full_clean()
    access_code.save()
    access_code.grades.set(grades)
    access_code.categories.set(categories)
    return access_code


@transaction.atomic
def access_code_update(
    *,
    access_code: AccessCode,
    label: str,
    grants_full_access: bool,
    grades: Sequence[Grade],
    categories: Sequence[Category],
    expires_at: datetime | None,
) -> AccessCode:
    _require_usable(access_code)
    _validate_scope(grants_full_access=grants_full_access, grades=grades, categories=categories)
    _validate_expiry(expires_at)
    access_code.label = label
    access_code.grants_full_access = grants_full_access
    access_code.expires_at = expires_at
    access_code.full_clean()
    access_code.save()
    access_code.grades.set(grades)
    access_code.categories.set(categories)
    return access_code


@transaction.atomic
def access_code_regenerate(*, access_code: AccessCode) -> AccessCode:
    """Replace the code (e.g. after it leaked); the old code stops working immediately."""
    _require_usable(access_code)
    access_code.code = _generate_unique_code()
    access_code.save(update_fields=["code", "updated_at"])
    return access_code


@transaction.atomic
def access_code_revoke(*, access_code: AccessCode) -> AccessCode:
    _require_usable(access_code)
    access_code.revoked_at = timezone.now()
    access_code.save(update_fields=["revoked_at", "updated_at"])
    return access_code


@transaction.atomic
def access_code_delete(*, access_code: AccessCode) -> AccessCode:
    require_not_deleted(access_code)
    access_code.deleted_at = timezone.now()
    access_code.save(update_fields=["deleted_at", "updated_at"])
    return access_code


@transaction.atomic
def access_code_restore(*, access_code: AccessCode) -> AccessCode:
    require_deleted(access_code)
    access_code.deleted_at = None
    access_code.save(update_fields=["deleted_at", "updated_at"])
    return access_code


def access_code_record_use(*, access_code: AccessCode) -> AccessCode:
    access_code.last_used_at = timezone.now()
    access_code.save(update_fields=["last_used_at", "updated_at"])
    return access_code
