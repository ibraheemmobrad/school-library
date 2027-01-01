"""The single place that turns exceptions into the API error shape.

{"error": {"code": "...", "message": "...", "details": {...}}}
"""

import logging

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import set_rollback

from apps.core.exceptions import ApplicationError

logger = logging.getLogger(__name__)

VALIDATION_ERROR_STATUS = status.HTTP_422_UNPROCESSABLE_ENTITY
NON_FIELD_ERRORS_KEY = "non_field_errors"


def error_payload(*, code: str, message: str, details: object = None) -> dict[str, object]:
    return {"error": {"code": code, "message": message, "details": details or {}}}


def _validation_details(detail: object) -> dict[str, object]:
    if isinstance(detail, dict):
        return detail
    if isinstance(detail, list):
        return {NON_FIELD_ERRORS_KEY: detail}
    return {NON_FIELD_ERRORS_KEY: [detail]}


def _django_validation_details(error: DjangoValidationError) -> dict[str, object]:
    if hasattr(error, "error_dict"):
        details = dict(error.message_dict)
        if "__all__" in details:
            details[NON_FIELD_ERRORS_KEY] = details.pop("__all__")
        return details
    return {NON_FIELD_ERRORS_KEY: error.messages}


def _response(status_code: int, payload: dict[str, object], exc: Exception) -> Response:
    response = Response(payload, status=status_code)
    if isinstance(exc, exceptions.Throttled) and exc.wait is not None:
        response["Retry-After"] = str(int(exc.wait))
    if isinstance(exc, exceptions.APIException):
        auth_header = getattr(exc, "auth_header", None)
        if auth_header:
            response["WWW-Authenticate"] = auth_header
    return response


def api_exception_handler(exc: Exception, context: dict[str, object]) -> Response:
    set_rollback()

    if isinstance(exc, ApplicationError):
        return _response(
            status.HTTP_400_BAD_REQUEST,
            error_payload(code=exc.code, message=exc.message, details=exc.details),
            exc,
        )
    if isinstance(exc, DjangoValidationError):
        return _response(
            VALIDATION_ERROR_STATUS,
            error_payload(
                code="validation_error",
                message="The submitted data is not valid.",
                details=_django_validation_details(exc),
            ),
            exc,
        )
    if isinstance(exc, exceptions.ValidationError):
        return _response(
            VALIDATION_ERROR_STATUS,
            error_payload(
                code="validation_error",
                message="The submitted data is not valid.",
                details=_validation_details(exc.detail),
            ),
            exc,
        )
    if isinstance(exc, Http404):
        exc = exceptions.NotFound()
    elif isinstance(exc, DjangoPermissionDenied):
        exc = exceptions.PermissionDenied()

    if isinstance(exc, exceptions.APIException):
        details: dict[str, object] = {}
        if isinstance(exc, exceptions.Throttled) and exc.wait is not None:
            details = {"retry_after_seconds": int(exc.wait)}
        return _response(
            exc.status_code,
            error_payload(code=exc.default_code, message=str(exc.detail), details=details),
            exc,
        )

    view = context.get("view")
    logger.exception("Unhandled API error", extra={"view": type(view).__name__})
    return _response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_payload(code="server_error", message="An unexpected error occurred."),
        exc,
    )
