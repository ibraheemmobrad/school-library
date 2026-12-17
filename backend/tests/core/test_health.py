from unittest import mock

import pytest
from django.db import DatabaseError
from django.test import Client


@pytest.mark.django_db
def test_health_returns_ok_when_database_is_reachable(client: Client) -> None:
    response = client.get("/health/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.django_db
def test_health_returns_503_when_database_is_unreachable(client: Client) -> None:
    with mock.patch("apps.core.views.connection.cursor", side_effect=DatabaseError("down")):
        response = client.get("/health/")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}


@pytest.mark.django_db
def test_health_rejects_post(client: Client) -> None:
    response = client.post("/health/")

    assert response.status_code == 405
