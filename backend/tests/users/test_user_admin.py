import pytest
from django.test import Client

from apps.core.roles import Role
from apps.users.models import User
from tests.factories import UserFactory

CHANGELIST = "/admin/users/user/"


def _admin_client(client: Client, **user_fields: object) -> Client:
    client.force_login(UserFactory(is_staff=True, **user_fields))
    return client


def _change_payload(target: User, **overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "email": target.email,
        "full_name": target.full_name,
        "role": target.role,
        "is_active": "on",
        "is_staff": "on" if target.is_staff else "",
    }
    payload.update(overrides)
    return {key: value for key, value in payload.items() if value != ""}


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("role", "expected_status"),
    [
        (Role.PRINCIPAL, 200),
        (Role.ASSISTANT_PRINCIPAL, 200),
        (Role.SUPERVISOR, 403),
        (Role.VOLUNTEER, 403),
    ],
)
def test_only_staff_managers_open_user_admin(
    client: Client, role: Role, expected_status: int
) -> None:
    response = _admin_client(client, role=role).get(CHANGELIST)

    assert response.status_code == expected_status


@pytest.mark.django_db
def test_assistant_can_change_a_supervisor(client: Client) -> None:
    target = UserFactory(role=Role.SUPERVISOR)
    admin_client = _admin_client(client, role=Role.ASSISTANT_PRINCIPAL)

    response = admin_client.post(
        f"{CHANGELIST}{target.pk}/change/", _change_payload(target, full_name="اسم جديد")
    )

    assert response.status_code == 302
    target.refresh_from_db()
    assert target.full_name == "اسم جديد"


@pytest.mark.django_db
@pytest.mark.parametrize("target_fields", [{"role": Role.PRINCIPAL}, {"is_superuser": True}])
def test_assistant_cannot_change_principal_level_accounts(
    client: Client, target_fields: dict[str, object]
) -> None:
    target = UserFactory(**target_fields)
    admin_client = _admin_client(client, role=Role.ASSISTANT_PRINCIPAL)

    change = admin_client.post(
        f"{CHANGELIST}{target.pk}/change/", _change_payload(target, full_name="مخترق")
    )
    password = admin_client.get(f"{CHANGELIST}{target.pk}/password/")

    assert change.status_code == 403
    assert password.status_code == 403
    target.refresh_from_db()
    assert target.full_name != "مخترق"


@pytest.mark.django_db
def test_assistant_cannot_grant_the_principal_role(client: Client) -> None:
    target = UserFactory(role=Role.SUPERVISOR)
    admin_client = _admin_client(client, role=Role.ASSISTANT_PRINCIPAL)

    response = admin_client.post(
        f"{CHANGELIST}{target.pk}/change/", _change_payload(target, role=Role.PRINCIPAL)
    )

    assert response.status_code == 200  # form redisplayed with an error
    target.refresh_from_db()
    assert target.role == Role.SUPERVISOR


@pytest.mark.django_db
def test_assistant_cannot_make_anyone_superuser(client: Client) -> None:
    target = UserFactory(role=Role.SUPERVISOR)
    admin_client = _admin_client(client, role=Role.ASSISTANT_PRINCIPAL)

    admin_client.post(
        f"{CHANGELIST}{target.pk}/change/", _change_payload(target, is_superuser="on")
    )

    target.refresh_from_db()
    assert not target.is_superuser


@pytest.mark.django_db
def test_principal_can_change_another_principal(client: Client) -> None:
    target = UserFactory(role=Role.PRINCIPAL)
    admin_client = _admin_client(client, role=Role.PRINCIPAL)

    response = admin_client.post(
        f"{CHANGELIST}{target.pk}/change/", _change_payload(target, full_name="مدير آخر")
    )

    assert response.status_code == 302


@pytest.mark.django_db
def test_assistant_soft_delete_skips_principal(client: Client) -> None:
    principal = UserFactory(role=Role.PRINCIPAL)
    volunteer = UserFactory(role=Role.VOLUNTEER)
    admin_client = _admin_client(client, role=Role.ASSISTANT_PRINCIPAL)

    admin_client.post(
        CHANGELIST,
        {"action": "soft_delete_selected", "_selected_action": [principal.pk, volunteer.pk]},
    )

    principal.refresh_from_db()
    volunteer.refresh_from_db()
    assert principal.deleted_at is None
    assert volunteer.deleted_at is not None


@pytest.mark.django_db
def test_nobody_can_soft_delete_their_own_account(client: Client) -> None:
    me = UserFactory(is_staff=True, is_superuser=True)
    client.force_login(me)

    client.post(CHANGELIST, {"action": "soft_delete_selected", "_selected_action": [me.pk]})

    me.refresh_from_db()
    assert me.deleted_at is None


@pytest.mark.django_db
def test_soft_delete_action_keeps_the_row(client: Client) -> None:
    target = UserFactory()
    admin_client = _admin_client(client, is_superuser=True)

    response = admin_client.post(
        CHANGELIST, {"action": "soft_delete_selected", "_selected_action": [target.pk]}
    )

    assert response.status_code == 302
    target.refresh_from_db()
    assert target.deleted_at is not None
    assert User.objects.filter(pk=target.pk).exists()


@pytest.mark.django_db
def test_hard_delete_is_not_offered(client: Client) -> None:
    target = UserFactory()

    response = _admin_client(client, is_superuser=True).get(f"{CHANGELIST}{target.pk}/delete/")

    assert response.status_code == 403
