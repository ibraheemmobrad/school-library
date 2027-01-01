from django.contrib import admin
from django.http import HttpRequest

from apps.access_codes.models import AccessCode
from apps.access_codes.services import access_code_delete, access_code_restore
from apps.core.admin import ServiceOnlyAdmin, SoftDeleteStatusFilter


@admin.register(AccessCode)
class AccessCodeAdmin(ServiceOnlyAdmin):
    list_display = (
        "label",
        "code",
        "grants_full_access",
        "expires_at",
        "revoked_at",
        "last_used_at",
        "deleted_at",
    )
    list_filter = (SoftDeleteStatusFilter, "grants_full_access", "grades")
    list_select_related = ("created_by",)
    search_fields = ("label", "code")
    readonly_fields = ("code", "created_by", "public_id", "created_at", "updated_at", "deleted_at")

    def soft_delete_object(self, request: HttpRequest, obj: AccessCode) -> None:
        access_code_delete(access_code=obj)

    def restore_object(self, request: HttpRequest, obj: AccessCode) -> None:
        access_code_restore(access_code=obj)
