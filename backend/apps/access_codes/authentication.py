from django.contrib.auth.models import AnonymousUser
from rest_framework import authentication
from rest_framework.request import Request

from apps.access_codes.models import AccessCode
from apps.access_codes.selectors import access_code_get_active_by_id
from apps.core.authentication import enforce_csrf

ACCESS_CODE_SESSION_KEY = "access_code_id"


class AccessCodeSessionAuthentication(authentication.BaseAuthentication):
    """Authenticates a code holder (student or parent) from the session.

    The code is re-checked on every request, so revoking or expiring it ends access at once.
    `request.user` stays anonymous; `request.auth` is the AccessCode.
    """

    def authenticate(self, request: Request) -> tuple[AnonymousUser, AccessCode] | None:
        session = getattr(request._request, "session", None)
        access_code_id = session.get(ACCESS_CODE_SESSION_KEY) if session is not None else None
        if access_code_id is None:
            return None
        access_code = access_code_get_active_by_id(access_code_id=access_code_id)
        if access_code is None:
            return None
        enforce_csrf(request)
        return AnonymousUser(), access_code

    def authenticate_header(self, request: Request) -> str:
        return 'Session realm="api"'
