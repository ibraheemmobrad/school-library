import pytest
from rest_framework.test import APIClient

from apps.users.models import User
from tests.factories import UserFactory

PASSWORD = "correct-horse-battery"


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def csrf_client() -> APIClient:
    """A client that, like a browser, must send the CSRF token on unsafe requests."""
    return APIClient(enforce_csrf_checks=True)


@pytest.fixture
def staff_user() -> User:
    return UserFactory(email="supervisor@example.com", role="supervisor")


def csrf_token_for(client: APIClient) -> str:
    client.get("/api/v1/auth/session/")
    return client.cookies["csrftoken"].value
