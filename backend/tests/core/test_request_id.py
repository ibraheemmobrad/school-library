import pytest
from django.test import Client


@pytest.mark.django_db
def test_response_carries_generated_request_id(client: Client) -> None:
    response = client.get("/health/")

    assert len(response["X-Request-ID"]) == 32


@pytest.mark.django_db
def test_valid_incoming_request_id_is_reused(client: Client) -> None:
    response = client.get("/health/", headers={"X-Request-ID": "abc-12345678"})

    assert response["X-Request-ID"] == "abc-12345678"


@pytest.mark.django_db
def test_unsafe_incoming_request_id_is_replaced(client: Client) -> None:
    response = client.get("/health/", headers={"X-Request-ID": "bad id\nforged log line"})

    assert response["X-Request-ID"] != "bad id\nforged log line"
    assert len(response["X-Request-ID"]) == 32
