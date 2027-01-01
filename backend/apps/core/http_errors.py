"""Django-level error views: JSON in the API error shape under /api/, Django defaults elsewhere."""

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views import csrf, defaults

from apps.core.api_exceptions import error_payload

API_PREFIX = "/api/"


def _is_api(request: HttpRequest) -> bool:
    return request.path.startswith(API_PREFIX)


def not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    if _is_api(request):
        return JsonResponse(error_payload(code="not_found", message="Not found."), status=404)
    return defaults.page_not_found(request, exception)


def server_error(request: HttpRequest) -> HttpResponse:
    if _is_api(request):
        return JsonResponse(
            error_payload(code="server_error", message="An unexpected error occurred."),
            status=500,
        )
    return defaults.server_error(request)


def csrf_failure(request: HttpRequest, reason: str = "") -> HttpResponse:
    if _is_api(request):
        return JsonResponse(
            error_payload(code="csrf_failed", message="CSRF token missing or incorrect."),
            status=403,
        )
    return csrf.csrf_failure(request, reason=reason)
