from django.apps import AppConfig


class AccessCodesConfig(AppConfig):
    name = "apps.access_codes"
    label = "access_codes"

    def ready(self) -> None:
        from apps.access_codes import openapi  # noqa: F401 - registers the OpenAPI extension
