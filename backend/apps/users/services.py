from django.db import transaction
from django.utils import timezone

from apps.core.soft_delete import require_deleted, require_not_deleted
from apps.users.models import User


@transaction.atomic
def user_delete(*, user: User) -> User:
    """Soft delete: the account can no longer log in, but its audit references stay intact."""
    require_not_deleted(user)
    user.deleted_at = timezone.now()
    user.is_active = False
    user.save(update_fields=["deleted_at", "is_active", "updated_at"])
    return user


@transaction.atomic
def user_restore(*, user: User) -> User:
    require_deleted(user)
    user.deleted_at = None
    user.is_active = True
    user.save(update_fields=["deleted_at", "is_active", "updated_at"])
    return user
