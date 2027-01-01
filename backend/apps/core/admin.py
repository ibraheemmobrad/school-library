from collections.abc import Callable

from django.contrib import admin, messages
from django.db.models import Model, QuerySet
from django.http import HttpRequest

from apps.core.exceptions import ApplicationError


class SoftDeleteStatusFilter(admin.SimpleListFilter):
    title = "status"
    parameter_name = "status"

    def lookups(self, request: HttpRequest, model_admin: admin.ModelAdmin) -> list[tuple[str, str]]:
        return [("active", "Active"), ("deleted", "Deleted")]

    def queryset(self, request: HttpRequest, queryset: QuerySet) -> QuerySet:
        if self.value() == "active":
            return queryset.filter(deleted_at__isnull=True)
        if self.value() == "deleted":
            return queryset.filter(deleted_at__isnull=False)
        return queryset


class SoftDeleteAdmin(admin.ModelAdmin):
    """Admin for soft-deletable models.

    Rows are never hard-deleted from the admin. "Soft delete" and "Restore" actions call the
    model's services, so business rules are enforced exactly as in the API. Subclasses implement
    `soft_delete_object` and `restore_object`; users need the model's delete permission.
    """

    actions = ("soft_delete_selected", "restore_selected")

    def soft_delete_object(self, request: HttpRequest, obj: Model) -> None:
        raise NotImplementedError

    def restore_object(self, request: HttpRequest, obj: Model) -> None:
        raise NotImplementedError

    def has_delete_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False

    def has_soft_delete_permission(self, request: HttpRequest) -> bool:
        opts = self.opts
        return request.user.has_perm(f"{opts.app_label}.delete_{opts.model_name}")

    @admin.action(description="Soft delete selected", permissions=["soft_delete"])
    def soft_delete_selected(self, request: HttpRequest, queryset: QuerySet) -> None:
        self._apply(request, queryset.filter(deleted_at__isnull=True), self.soft_delete_object)

    @admin.action(description="Restore selected", permissions=["soft_delete"])
    def restore_selected(self, request: HttpRequest, queryset: QuerySet) -> None:
        self._apply(request, queryset.filter(deleted_at__isnull=False), self.restore_object)

    def _apply(
        self,
        request: HttpRequest,
        queryset: QuerySet,
        operation: Callable[[HttpRequest, Model], None],
    ) -> None:
        succeeded = 0
        for obj in queryset:
            try:
                operation(request, obj)
            except ApplicationError as error:
                self.message_user(request, f"{obj}: {error.message}", messages.ERROR)
            else:
                succeeded += 1
        if succeeded:
            self.message_user(request, f"{succeeded} item(s) updated.", messages.SUCCESS)


class ServiceOnlyAdmin(SoftDeleteAdmin):
    """Read-only admin: content is created and edited through the app, which uses services.

    See docs/decisions/0006-admin-read-only-for-content.md.
    """

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False
