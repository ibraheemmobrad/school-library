import pytest
from django.test import Client

from apps.users.models import User
from tests.factories import UserFactory


@pytest.fixture
def superuser_client(client: Client) -> Client:
    client.force_login(UserFactory(is_staff=True, is_superuser=True))
    return client


@pytest.mark.django_db
def test_user_changelist_loads(superuser_client: Client) -> None:
    UserFactory.create_batch(3)

    response = superuser_client.get("/admin/users/user/")

    assert response.status_code == 200


@pytest.mark.django_db
def test_soft_delete_action_keeps_the_row(superuser_client: Client) -> None:
    target = UserFactory()

    response = superuser_client.post(
        "/admin/users/user/",
        {"action": "soft_delete_selected", "_selected_action": [target.pk]},
    )

    assert response.status_code == 302
    target.refresh_from_db()
    assert target.deleted_at is not None
    assert User.objects.filter(pk=target.pk).exists()


@pytest.mark.django_db
def test_hard_delete_is_not_offered(superuser_client: Client) -> None:
    target = UserFactory()

    response = superuser_client.get(f"/admin/users/user/{target.pk}/delete/")

    assert response.status_code == 403
