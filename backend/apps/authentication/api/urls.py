from django.urls import path

from apps.authentication.api.views import CodeLoginApi, LogoutApi, SessionApi, StaffLoginApi

urlpatterns = [
    path("session/", SessionApi.as_view(), name="auth-session"),
    path("login/", StaffLoginApi.as_view(), name="auth-login"),
    path("code-login/", CodeLoginApi.as_view(), name="auth-code-login"),
    path("logout/", LogoutApi.as_view(), name="auth-logout"),
]
