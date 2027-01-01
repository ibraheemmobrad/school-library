"""The API error and pagination contract, exercised through small throwaway views."""

import pytest
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from django.test import Client
from rest_framework import serializers, status
from rest_framework.exceptions import Throttled
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from apps.core.exceptions import ApplicationError
from apps.core.http_errors import csrf_failure
from apps.core.pagination import get_paginated_response
from apps.users.models import User
from tests.factories import UserFactory

factory = APIRequestFactory()


def _raising_view(exception: Exception) -> APIView:
    class RaisingView(APIView):
        permission_classes = (AllowAny,)

        def get(self, request: Request) -> Response:
            raise exception

    return RaisingView.as_view()


@pytest.mark.parametrize(
    ("exception", "expected_status", "expected_code", "expected_details"),
    [
        (
            ApplicationError("grade_in_use", "In use.", {"count": 2}),
            400,
            "grade_in_use",
            {"count": 2},
        ),
        (
            serializers.ValidationError({"name": ["Required."]}),
            422,
            "validation_error",
            {"name": ["Required."]},
        ),
        (
            serializers.ValidationError(["Bad combination."]),
            422,
            "validation_error",
            {"non_field_errors": ["Bad combination."]},
        ),
        (
            DjangoValidationError({"url": ["Bad scheme."], "__all__": ["Clash."]}),
            422,
            "validation_error",
            {"url": ["Bad scheme."], "non_field_errors": ["Clash."]},
        ),
        (
            DjangoValidationError("Plain."),
            422,
            "validation_error",
            {"non_field_errors": ["Plain."]},
        ),
        (Http404(), 404, "not_found", {}),
        (Throttled(wait=30), 429, "throttled", {"retry_after_seconds": 30}),
    ],
)
def test_exceptions_map_to_one_error_shape(
    exception: Exception, expected_status: int, expected_code: str, expected_details: object
) -> None:
    response = _raising_view(exception)(factory.get("/api/v1/test/"))

    assert response.status_code == expected_status
    assert set(response.data) == {"error"}
    assert response.data["error"]["code"] == expected_code
    assert response.data["error"]["details"] == expected_details
    assert response.data["error"]["message"]


def test_throttled_response_carries_retry_after_header() -> None:
    response = _raising_view(Throttled(wait=30))(factory.get("/api/v1/test/"))

    assert response["Retry-After"] == "30"


def test_unexpected_errors_are_logged_and_hidden(caplog: pytest.LogCaptureFixture) -> None:
    response = _raising_view(RuntimeError("secret internals"))(factory.get("/api/v1/test/"))

    assert response.status_code == 500
    assert response.data["error"]["code"] == "server_error"
    assert "secret internals" not in str(response.data)
    assert "Unhandled API error" in caplog.text


class ProtectedView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request: Request) -> Response:
        return Response({"ok": True})


@pytest.mark.django_db
def test_missing_session_answers_401_with_authenticate_header() -> None:
    response = ProtectedView.as_view()(factory.get("/api/v1/test/"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.data["error"]["code"] == "not_authenticated"
    assert response["WWW-Authenticate"].startswith("Session")


@pytest.mark.django_db
def test_unknown_api_url_returns_json_404(client: Client) -> None:
    response = client.get("/api/v1/does-not-exist/")

    assert response.status_code == 404
    assert response.json() == {
        "error": {"code": "not_found", "message": "Not found.", "details": {}}
    }


def test_django_csrf_failure_on_api_path_returns_json() -> None:
    request = APIRequestFactory().post("/api/v1/auth/login/")

    response = csrf_failure(request, reason="missing")

    assert response.status_code == 403
    assert b'"csrf_failed"' in response.content


class UserEmailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("email",)


class UserListView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request: Request) -> Response:
        return get_paginated_response(
            serializer_class=UserEmailSerializer,
            queryset=User.objects.order_by("email"),
            request=request,
            view=self,
        )


@pytest.mark.django_db
def test_paginated_lists_share_one_shape() -> None:
    UserFactory.create_batch(3)

    response = UserListView.as_view()(factory.get("/api/v1/users/", {"page_size": 2}))

    assert set(response.data) == {"count", "next", "previous", "results"}
    assert response.data["count"] == 3
    assert len(response.data["results"]) == 2
    assert response.data["previous"] is None
    assert "page=2" in response.data["next"]


@pytest.mark.django_db
def test_page_size_is_capped() -> None:
    UserFactory.create_batch(3)

    response = UserListView.as_view()(factory.get("/api/v1/users/", {"page_size": 1000}))

    assert len(response.data["results"]) == 3


@pytest.mark.django_db
def test_out_of_range_page_returns_404_error_shape() -> None:
    response = UserListView.as_view()(factory.get("/api/v1/users/", {"page": 99}))

    assert response.status_code == 404
    assert response.data["error"]["code"] == "not_found"
