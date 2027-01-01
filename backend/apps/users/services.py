from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import ApplicationError
from apps.users.models import User


@transaction.atomic
def user_delete(*, user: User) -> User:
    """Soft delete: the account can no longer log in, but its audit references stay intact."""
    if user.deleted_at is not None:
        raise ApplicationError("already_deleted", "This user is already deleted.")
    user.deleted_at = timezone.now()
    user.is_active = False
    user.save(update_fields=["deleted_at", "is_active", "updated_at"])
    return user


@transaction.atomic
def user_restore(*, user: User) -> User:
    if user.deleted_at is None:
        raise ApplicationError("not_deleted", "This user is not deleted.")
    user.deleted_at = None
    user.is_active = True
    user.save(update_fields=["deleted_at", "is_active", "updated_at"])
    return user
