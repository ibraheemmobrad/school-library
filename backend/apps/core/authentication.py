from rest_framework import authentication, exceptions
from rest_framework.request import Request


class CsrfFailed(exceptions.PermissionDenied):
    default_code = "csrf_failed"
    default_detail = "CSRF token missing or incorrect."


def enforce_csrf(request: Request) -> None:
    """Run Django's CSRF check for a DRF request (used by every session-based authenticator)."""
    authenticator = authentication.SessionAuthentication()
    try:
        authenticator.enforce_csrf(request)
    except exceptions.PermissionDenied as error:
        raise CsrfFailed from error


class StaffSessionAuthentication(authentication.SessionAuthentication):
    """Session auth for staff that answers 401 (not 403) when credentials are missing."""

    def authenticate_header(self, request: Request) -> str:
        return 'Session realm="api"'

    def enforce_csrf(self, request: Request) -> None:
        enforce_csrf(request)
