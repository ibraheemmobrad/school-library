import pytest
import time_machine
from django.utils import timezone

from apps.core.exceptions import ApplicationError
from apps.core.roles import Role
from apps.users.models import User
from apps.users.services import user_delete, user_restore
from tests.factories import UserFactory


@pytest.mark.django_db
@time_machine.travel("2027-01-10 09:00:00+03:00", tick=False)
def test_user_delete_soft_deletes_and_deactivates() -> None:
    user = UserFactory()

    user_delete(user=user)

    user.refresh_from_db()
    assert user.deleted_at == timezone.now()
    assert not user.is_active


@pytest.mark.django_db
def test_user_delete_rejects_already_deleted_user() -> None:
    user = UserFactory()
    user_delete(user=user)

    with pytest.raises(ApplicationError) as error:
        user_delete(user=user)

    assert error.value.code == "already_deleted"


@pytest.mark.django_db
def test_user_restore_reactivates_user() -> None:
    user = UserFactory()
    user_delete(user=user)

    user_restore(user=user)

    user.refresh_from_db()
    assert user.deleted_at is None
    assert user.is_active


@pytest.mark.django_db
def test_user_restore_rejects_active_user() -> None:
    with pytest.raises(ApplicationError) as error:
        user_restore(user=UserFactory())

    assert error.value.code == "not_deleted"


@pytest.mark.django_db
def test_new_users_default_to_least_privileged_role() -> None:
    user = User.objects.create_user(email="new@example.com", password="x", full_name="جديد")

    assert user.role == Role.VOLUNTEER


@pytest.mark.django_db
def test_superuser_defaults_to_principal_role() -> None:
    user = User.objects.create_superuser(email="root@example.com", password="x", full_name="مدير")

    assert user.role == Role.PRINCIPAL
