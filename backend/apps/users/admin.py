from typing import Any

from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.http import HttpRequest

from apps.core.admin import SoftDeleteAdmin, SoftDeleteStatusFilter
from apps.core.exceptions import ApplicationError
from apps.core.permissions import user_has_capability
from apps.core.roles import Capability, Role
from apps.users.models import User
from apps.users.services import user_delete, user_restore

PROTECTED_ROLES = frozenset({Role.PRINCIPAL})


def _is_principal_level(user: User) -> bool:
    return user.is_superuser or user.role in PROTECTED_ROLES


@admin.register(User)
class UserAdmin(SoftDeleteAdmin, DjangoUserAdmin):
    """Staff accounts. Access follows the role matrix (Capability.MANAGE_STAFF):
    principals and assistant principals manage staff, but only principals (or superusers)
    may change principal or superuser accounts or grant the principal role.
    """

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

    # --- who may manage staff ---

    def _can_manage_staff(self, request: HttpRequest) -> bool:
        return request.user.is_superuser or user_has_capability(
            request.user, Capability.MANAGE_STAFF
        )

    def _can_manage_account(self, request: HttpRequest, target: User) -> bool:
        if not self._can_manage_staff(request):
            return False
        if _is_principal_level(target):
            return _is_principal_level(request.user)
        return True

    def has_module_permission(self, request: HttpRequest) -> bool:
        return self._can_manage_staff(request)

    def has_view_permission(self, request: HttpRequest, obj: User | None = None) -> bool:
        return self._can_manage_staff(request)

    def has_add_permission(self, request: HttpRequest) -> bool:
        return self._can_manage_staff(request)

    def has_change_permission(self, request: HttpRequest, obj: User | None = None) -> bool:
        if obj is None:
            return self._can_manage_staff(request)
        return self._can_manage_account(request, obj)

    def has_soft_delete_permission(self, request: HttpRequest) -> bool:
        return self._can_manage_staff(request)

    # --- no privilege escalation through the form ---

    def get_readonly_fields(self, request: HttpRequest, obj: User | None = None) -> tuple[str, ...]:
        readonly = tuple(super().get_readonly_fields(request, obj))
        if not request.user.is_superuser:
            readonly += ("is_superuser", "groups")
        return readonly

    def get_form(
        self, request: HttpRequest, obj: User | None = None, change: bool = False, **kwargs: Any
    ) -> type[forms.ModelForm]:
        form = super().get_form(request, obj, change=change, **kwargs)
        role_field = form.base_fields.get("role")
        if role_field is not None and not _is_principal_level(request.user):
            role_field.choices = [
                choice for choice in role_field.choices if choice[0] not in PROTECTED_ROLES
            ]
        return form

    # --- soft delete ---

    def soft_delete_object(self, request: HttpRequest, obj: User) -> None:
        if obj.pk == request.user.pk:
            raise ApplicationError("cannot_delete_self", "You cannot delete your own account.")
        if not self._can_manage_account(request, obj):
            raise ApplicationError("forbidden", "You cannot manage this account.")
        user_delete(user=obj)

    def restore_object(self, request: HttpRequest, obj: User) -> None:
        if not self._can_manage_account(request, obj):
            raise ApplicationError("forbidden", "You cannot manage this account.")
        user_restore(user=obj)
