from django.contrib import admin
from django.http import HttpRequest

from apps.core.admin import ServiceOnlyAdmin, SoftDeleteStatusFilter
from apps.library.models import Grade
from apps.library.services import grade_delete, grade_restore

AUDIT_FIELDS = ("public_id", "created_at", "updated_at", "deleted_at")


@admin.register(Grade)
class GradeAdmin(ServiceOnlyAdmin):
    list_display = ("name", "sort_order", "created_at", "deleted_at")
    list_filter = (SoftDeleteStatusFilter,)
    search_fields = ("name",)
    readonly_fields = AUDIT_FIELDS

    def soft_delete_object(self, request: HttpRequest, obj: Grade) -> None:
        grade_delete(grade=obj)

    def restore_object(self, request: HttpRequest, obj: Grade) -> None:
        grade_restore(grade=obj)
