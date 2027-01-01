from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.access_codes.api.permissions import HasLibraryAccess, is_code_holder
from apps.access_codes.models import AccessCode
from apps.authentication.api.serializers import (
    CodeLoginInputSerializer,
    SessionOutputSerializer,
    StaffLoginInputSerializer,
)
from apps.authentication.services import access_code_login, session_logout, staff_login
from apps.core.openapi import error_responses
from apps.core.permissions import is_staff_member
from apps.core.throttling import (
    CodeLoginBurstThrottle,
    CodeLoginSustainedThrottle,
    LoginBurstThrottle,
    LoginSustainedThrottle,
)
from apps.users.models import User

TAGS = ["auth"]


def _session_response(
    *, user: User | None = None, access_code: AccessCode | None = None
) -> Response:
    if user is not None:
        payload = {"kind": "staff", "user": user, "access_code": None}
    elif access_code is not None:
        payload = {"kind": "code_holder", "user": None, "access_code": access_code}
    else:
        payload = {"kind": "anonymous", "user": None, "access_code": None}
    return Response(SessionOutputSerializer(payload).data)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class SessionApi(APIView):
    permission_classes = (AllowAny,)

    @extend_schema(
        tags=TAGS,
        summary="Current session (also sets the CSRF cookie)",
        responses={200: SessionOutputSerializer},
    )
    def get(self, request: Request) -> Response:
        if is_staff_member(request.user):
            return _session_response(user=request.user)
        if is_code_holder(request):
            return _session_response(access_code=request.auth)
        return _session_response()


@method_decorator(csrf_protect, name="dispatch")
class StaffLoginApi(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (LoginBurstThrottle, LoginSustainedThrottle)

    @extend_schema(
        tags=TAGS,
        summary="Staff login with email and password",
        request=StaffLoginInputSerializer,
        responses={200: SessionOutputSerializer, **error_responses(400, 403, 422, 429)},
    )
    def post(self, request: Request) -> Response:
        serializer = StaffLoginInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = staff_login(request=request, **serializer.validated_data)
        return _session_response(user=user)


@method_decorator(csrf_protect, name="dispatch")
class CodeLoginApi(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (CodeLoginBurstThrottle, CodeLoginSustainedThrottle)

    @extend_schema(
        tags=TAGS,
        summary="Open the library with an access code (students and parents)",
        request=CodeLoginInputSerializer,
        responses={200: SessionOutputSerializer, **error_responses(400, 403, 422, 429)},
    )
    def post(self, request: Request) -> Response:
        serializer = CodeLoginInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        access_code = access_code_login(request=request, **serializer.validated_data)
        return _session_response(access_code=access_code)


class LogoutApi(APIView):
    permission_classes = (HasLibraryAccess,)

    @extend_schema(
        tags=TAGS,
        summary="End the current staff or code-holder session",
        request=None,
        responses={204: OpenApiResponse(description="Logged out."), **error_responses(401, 403)},
    )
    def post(self, request: Request) -> Response:
        session_logout(request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)
