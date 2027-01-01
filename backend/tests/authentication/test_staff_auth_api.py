import pytest
from rest_framework.test import APIClient

from apps.users.models import User
from apps.users.services import user_delete
from tests.authentication.conftest import PASSWORD, csrf_token_for
from tests.factories import AccessCodeFactory

LOGIN_URL = "/api/v1/auth/login/"
SESSION_URL = "/api/v1/auth/session/"
LOGOUT_URL = "/api/v1/auth/logout/"


@pytest.mark.django_db
def test_session_for_anonymous_visitor_sets_csrf_cookie(api_client: APIClient) -> None:
    response = api_client.get(SESSION_URL)

    assert response.status_code == 200
    assert response.json() == {"kind": "anonymous", "user": None, "access_code": None}
    assert "csrftoken" in response.cookies


@pytest.mark.django_db
def test_staff_login_starts_a_session_with_capabilities(
    api_client: APIClient, staff_user: User
) -> None:
    response = api_client.post(
        LOGIN_URL, {"email": "Supervisor@Example.com", "password": PASSWORD}, format="json"
    )

    assert response.status_code == 200
    body = response.json()
    assert body["kind"] == "staff"
    assert body["user"]["public_id"] == str(staff_user.public_id)
    assert body["user"]["role"] == "supervisor"
    assert "manage_access_codes" in body["user"]["capabilities"]
    assert "manage_staff" not in body["user"]["capabilities"]
    assert "id" not in body["user"]
    assert api_client.get(SESSION_URL).json()["kind"] == "staff"


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("email", "password"),
    [("supervisor@example.com", "wrong-password"), ("nobody@example.com", PASSWORD)],
)
def test_wrong_credentials_give_one_generic_error(
    api_client: APIClient, staff_user: User, email: str, password: str
) -> None:
    response = api_client.post(LOGIN_URL, {"email": email, "password": password}, format="json")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_credentials"


@pytest.mark.django_db
def test_deleted_staff_cannot_log_in(api_client: APIClient, staff_user: User) -> None:
    user_delete(user=staff_user)

    response = api_client.post(
        LOGIN_URL, {"email": staff_user.email, "password": PASSWORD}, format="json"
    )

    assert response.status_code == 400


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("payload", "field"),
    [({"email": "not-an-email", "password": "x"}, "email"), ({"email": "a@b.co"}, "password")],
)
def test_login_invalid_input_returns_422_with_field_details(
    api_client: APIClient, payload: dict[str, str], field: str
) -> None:
    response = api_client.post(LOGIN_URL, payload, format="json")

    assert response.status_code == 422
    assert field in response.json()["error"]["details"]


@pytest.mark.django_db
def test_login_requires_csrf_token(csrf_client: APIClient, staff_user: User) -> None:
    credentials = {"email": staff_user.email, "password": PASSWORD}

    rejected = csrf_client.post(LOGIN_URL, credentials, format="json")
    token = csrf_token_for(csrf_client)
    accepted = csrf_client.post(LOGIN_URL, credentials, format="json", HTTP_X_CSRFTOKEN=token)

    assert rejected.status_code == 403
    assert rejected.json()["error"]["code"] == "csrf_failed"
    assert accepted.status_code == 200


@pytest.mark.django_db
def test_login_is_throttled_per_ip(api_client: APIClient, staff_user: User) -> None:
    payload = {"email": staff_user.email, "password": "wrong-password"}
    statuses = [api_client.post(LOGIN_URL, payload, format="json").status_code for _ in range(6)]

    assert statuses == [400] * 5 + [429]
    assert api_client.post(LOGIN_URL, payload, format="json").json()["error"]["code"] == "throttled"


@pytest.mark.django_db
def test_forged_forwarded_for_header_does_not_bypass_throttle(
    api_client: APIClient, staff_user: User
) -> None:
    payload = {"email": staff_user.email, "password": "wrong-password"}
    statuses = [
        api_client.post(
            LOGIN_URL, payload, format="json", HTTP_X_FORWARDED_FOR=f"10.0.0.{attempt}"
        ).status_code
        for attempt in range(6)
    ]

    assert statuses[-1] == 429


@pytest.mark.django_db
def test_staff_login_ends_code_holder_access(api_client: APIClient, staff_user: User) -> None:
    api_client.post("/api/v1/auth/code-login/", {"code": AccessCodeFactory().code}, format="json")

    api_client.post(LOGIN_URL, {"email": staff_user.email, "password": PASSWORD}, format="json")

    session = api_client.get(SESSION_URL).json()
    assert session["kind"] == "staff"
    assert session["access_code"] is None


@pytest.mark.django_db
def test_staff_logout_ends_session(api_client: APIClient, staff_user: User) -> None:
    api_client.force_login(staff_user)

    response = api_client.post(LOGOUT_URL)

    assert response.status_code == 204
    assert api_client.get(SESSION_URL).json()["kind"] == "anonymous"


@pytest.mark.django_db
def test_logout_requires_authentication(api_client: APIClient) -> None:
    response = api_client.post(LOGOUT_URL)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


@pytest.mark.django_db
def test_staff_logout_requires_csrf_token(csrf_client: APIClient, staff_user: User) -> None:
    csrf_client.force_login(staff_user)

    response = csrf_client.post(LOGOUT_URL)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"
