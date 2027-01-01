from datetime import timedelta

import pytest
import time_machine
from django.utils import timezone
from rest_framework.test import APIClient

from apps.access_codes.services import access_code_delete, access_code_revoke
from apps.users.models import User
from tests.authentication.conftest import csrf_token_for
from tests.factories import AccessCodeFactory

CODE_LOGIN_URL = "/api/v1/auth/code-login/"
SESSION_URL = "/api/v1/auth/session/"
LOGOUT_URL = "/api/v1/auth/logout/"


def _to_arabic_indic(code: str) -> str:
    return code.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


@pytest.mark.django_db
def test_code_login_opens_the_library(api_client: APIClient) -> None:
    access_code = AccessCodeFactory(label="الصف الثالث")

    response = api_client.post(CODE_LOGIN_URL, {"code": access_code.code}, format="json")

    assert response.status_code == 200
    assert response.json() == {
        "kind": "code_holder",
        "user": None,
        "access_code": {"label": "الصف الثالث", "expires_at": None},
    }
    assert api_client.get(SESSION_URL).json()["kind"] == "code_holder"
    access_code.refresh_from_db()
    assert access_code.last_used_at is not None


@pytest.mark.django_db
def test_code_login_accepts_arabic_digits_spaces_and_dashes(api_client: APIClient) -> None:
    code = AccessCodeFactory().code
    typed = f"{_to_arabic_indic(code[:5])} - {code[5:]}"

    response = api_client.post(CODE_LOGIN_URL, {"code": typed}, format="json")

    assert response.status_code == 200


@pytest.mark.django_db
@pytest.mark.parametrize("code", ["12345", "abcdefghij", "12345678901", ""])
def test_malformed_code_returns_422(api_client: APIClient, code: str) -> None:
    response = api_client.post(CODE_LOGIN_URL, {"code": code}, format="json")

    assert response.status_code == 422
    assert "code" in response.json()["error"]["details"]


@pytest.mark.django_db
@pytest.mark.parametrize("state", ["unknown", "revoked", "deleted", "expired"])
def test_unusable_codes_are_rejected_with_one_generic_error(
    api_client: APIClient, state: str
) -> None:
    with time_machine.travel("2027-04-01 08:00:00+03:00", tick=False):
        access_code = AccessCodeFactory(expires_at=timezone.now() + timedelta(hours=1))
    code = "0000000000" if state == "unknown" else access_code.code
    if state == "revoked":
        access_code_revoke(access_code=access_code)
    elif state == "deleted":
        access_code_delete(access_code=access_code)
    travel_to = "2027-04-01 10:00:00+03:00" if state == "expired" else "2027-04-01 08:30:00+03:00"

    with time_machine.travel(travel_to, tick=False):
        response = api_client.post(CODE_LOGIN_URL, {"code": code}, format="json")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_code"


@pytest.mark.django_db
def test_revoking_a_code_ends_access_immediately(api_client: APIClient) -> None:
    access_code = AccessCodeFactory()
    api_client.post(CODE_LOGIN_URL, {"code": access_code.code}, format="json")

    access_code_revoke(access_code=access_code)

    assert api_client.get(SESSION_URL).json()["kind"] == "anonymous"
    assert api_client.post(LOGOUT_URL).status_code == 401


@pytest.mark.django_db
def test_code_login_rotates_session_and_ends_staff_session(
    api_client: APIClient, staff_user: User
) -> None:
    api_client.force_login(staff_user)
    old_session_key = api_client.cookies["sessionid"].value

    api_client.post(CODE_LOGIN_URL, {"code": AccessCodeFactory().code}, format="json")

    assert api_client.cookies["sessionid"].value != old_session_key
    session = api_client.get(SESSION_URL).json()
    assert session["kind"] == "code_holder"
    assert session["user"] is None


@pytest.mark.django_db
def test_code_login_is_throttled_per_ip(api_client: APIClient) -> None:
    statuses = [
        api_client.post(CODE_LOGIN_URL, {"code": "0000000000"}, format="json").status_code
        for _ in range(6)
    ]

    assert statuses == [400] * 5 + [429]


@pytest.mark.django_db
def test_code_login_requires_csrf_token(csrf_client: APIClient) -> None:
    code = AccessCodeFactory().code

    rejected = csrf_client.post(CODE_LOGIN_URL, {"code": code}, format="json")
    token = csrf_token_for(csrf_client)
    accepted = csrf_client.post(
        CODE_LOGIN_URL, {"code": code}, format="json", HTTP_X_CSRFTOKEN=token
    )

    assert rejected.status_code == 403
    assert rejected.json()["error"]["code"] == "csrf_failed"
    assert accepted.status_code == 200


@pytest.mark.django_db
def test_code_holder_logout(api_client: APIClient) -> None:
    api_client.post(CODE_LOGIN_URL, {"code": AccessCodeFactory().code}, format="json")

    response = api_client.post(LOGOUT_URL)

    assert response.status_code == 204
    assert api_client.get(SESSION_URL).json()["kind"] == "anonymous"


@pytest.mark.django_db
def test_code_holder_logout_requires_csrf_token(csrf_client: APIClient) -> None:
    code = AccessCodeFactory().code
    csrf_client.post(
        CODE_LOGIN_URL, {"code": code}, format="json", HTTP_X_CSRFTOKEN=csrf_token_for(csrf_client)
    )

    rejected = csrf_client.post(LOGOUT_URL)
    accepted = csrf_client.post(LOGOUT_URL, HTTP_X_CSRFTOKEN=csrf_client.cookies["csrftoken"].value)

    assert rejected.status_code == 403
    assert rejected.json()["error"]["code"] == "csrf_failed"
    assert accepted.status_code == 204
