"""OpenAPI helpers so every endpoint documents the shared error shape."""

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from drf_spectacular.utils import OpenApiResponse, inline_serializer
from rest_framework import serializers

ErrorResponseSerializer = inline_serializer(
    name="ErrorResponse",
    fields={
        "error": inline_serializer(
            name="ErrorBody",
            fields={
                "code": serializers.CharField(),
                "message": serializers.CharField(),
                "details": serializers.DictField(child=serializers.JSONField()),
            },
        )
    },
)

_DESCRIPTIONS = {
    400: "Business rule violated (`error.code` names the rule).",
    401: "Not authenticated.",
    403: "Not allowed, or CSRF token missing (`csrf_failed`).",
    404: "Not found.",
    422: "Validation error; `error.details` maps field names to messages.",
    429: "Too many requests; retry after `error.details.retry_after_seconds`.",
}


def error_responses(*status_codes: int) -> dict[int, OpenApiResponse]:
    return {
        code: OpenApiResponse(response=ErrorResponseSerializer, description=_DESCRIPTIONS[code])
        for code in status_codes
    }


class StaffSessionScheme(OpenApiAuthenticationExtension):
    target_class = "apps.core.authentication.StaffSessionAuthentication"
    name = "staffSession"

    def get_security_definition(self, auto_schema: object) -> dict[str, str]:
        return {"type": "apiKey", "in": "cookie", "name": "sessionid"}
