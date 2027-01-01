from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.http import HttpRequest

from apps.core.admin import SoftDeleteAdmin, SoftDeleteStatusFilter
from apps.users.models import User
from apps.users.services import user_delete, user_restore


@admin.register(User)
class UserAdmin(SoftDeleteAdmin, DjangoUserAdmin):
    ordering = ("full_name",)
    list_display = ("email", "full_name", "role", "is_active", "is_staff", "deleted_at")
    list_filter = (SoftDeleteStatusFilter, "role", "is_active", "is_staff", "is_superuser")
    search_fields = ("email", "full_name")
    readonly_fields = ("public_id", "created_at", "updated_at", "deleted_at", "last_login")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profile", {"fields": ("full_name", "role")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups")}),
        (
            "Audit",
            {"fields": ("public_id", "last_login", "created_at", "updated_at", "deleted_at")},
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "full_name", "role", "password1", "password2"),
            },
        ),
    )

    def soft_delete_object(self, request: HttpRequest, obj: User) -> None:
        user_delete(user=obj)

    def restore_object(self, request: HttpRequest, obj: User) -> None:
        user_restore(user=obj)
