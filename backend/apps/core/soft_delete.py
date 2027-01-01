from apps.core.exceptions import ApplicationError
from apps.core.models import BaseModel


def require_not_deleted(instance: BaseModel) -> None:
    if instance.deleted_at is not None:
        raise ApplicationError("already_deleted", f"{instance} is already deleted.")


def require_deleted(instance: BaseModel) -> None:
    if instance.deleted_at is None:
        raise ApplicationError("not_deleted", f"{instance} is not deleted.")
