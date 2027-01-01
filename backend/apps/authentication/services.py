"""Session login/logout for staff (email + password) and code holders (access code)."""

from django.contrib.auth import authenticate, login, logout
from rest_framework.request import Request

from apps.access_codes.authentication import ACCESS_CODE_SESSION_KEY
from apps.access_codes.models import AccessCode
from apps.access_codes.selectors import access_code_get_active_by_code
from apps.access_codes.services import access_code_record_use
from apps.core.exceptions import ApplicationError
from apps.core.permissions import is_staff_member
from apps.users.models import User


def staff_login(*, request: Request, email: str, password: str) -> User:
    user = authenticate(request._request, email=email.strip().lower(), password=password)
    if user is None or not is_staff_member(user):
        raise ApplicationError("invalid_credentials", "The email or password is incorrect.")
    # A staff session must never keep a code holder's access.
    request.session.pop(ACCESS_CODE_SESSION_KEY, None)
    login(request._request, user)
    return user


def access_code_login(*, request: Request, code: str) -> AccessCode:
    access_code = access_code_get_active_by_code(code=code)
    if access_code is None:
        raise ApplicationError("invalid_code", "This access code is not valid.")
    # Ends any staff session and rotates the session key before granting access.
    logout(request._request)
    request.session[ACCESS_CODE_SESSION_KEY] = access_code.pk
    access_code_record_use(access_code=access_code)
    return access_code


def session_logout(*, request: Request) -> None:
    logout(request._request)
