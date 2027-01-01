from django.contrib import admin
from django.http import HttpRequest

from apps.core.admin import ServiceOnlyAdmin, SoftDeleteStatusFilter
from apps.library.models import Category, Grade, Lesson, LessonResource
from apps.library.services import (
    category_delete,
    category_restore,
    grade_delete,
    grade_restore,
    lesson_delete,
    lesson_resource_delete,
    lesson_resource_restore,
    lesson_restore,
)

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


@admin.register(Category)
class CategoryAdmin(ServiceOnlyAdmin):
    list_display = ("name", "parent", "grade", "sort_order", "created_at", "deleted_at")
    list_filter = (SoftDeleteStatusFilter, "grade")
    list_select_related = ("parent", "grade")
    search_fields = ("name", "description")
    readonly_fields = ("path", *AUDIT_FIELDS)

    def soft_delete_object(self, request: HttpRequest, obj: Category) -> None:
        category_delete(category=obj)

    def restore_object(self, request: HttpRequest, obj: Category) -> None:
        category_restore(category=obj)


class LessonResourceInline(admin.TabularInline):
    model = LessonResource
    fields = ("kind", "title", "url", "duration_seconds", "sort_order", "deleted_at")
    readonly_fields = fields
    extra = 0
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request: HttpRequest, obj: Lesson | None = None) -> bool:
        return False


@admin.register(Lesson)
class LessonAdmin(ServiceOnlyAdmin):
    list_display = ("title", "category", "is_published", "published_at", "created_by", "deleted_at")
    list_filter = (SoftDeleteStatusFilter, "is_published", "category__grade")
    list_select_related = ("category", "created_by")
    search_fields = ("title", "description", "category__name")
    readonly_fields = ("published_at", "created_by", *AUDIT_FIELDS)
    inlines = (LessonResourceInline,)

    def soft_delete_object(self, request: HttpRequest, obj: Lesson) -> None:
        lesson_delete(lesson=obj)

    def restore_object(self, request: HttpRequest, obj: Lesson) -> None:
        lesson_restore(lesson=obj)


@admin.register(LessonResource)
class LessonResourceAdmin(ServiceOnlyAdmin):
    list_display = ("title", "kind", "lesson", "sort_order", "deleted_at")
    list_filter = (SoftDeleteStatusFilter, "kind")
    list_select_related = ("lesson",)
    search_fields = ("title", "url", "lesson__title")
    readonly_fields = AUDIT_FIELDS

    def soft_delete_object(self, request: HttpRequest, obj: LessonResource) -> None:
        lesson_resource_delete(resource=obj)

    def restore_object(self, request: HttpRequest, obj: LessonResource) -> None:
        lesson_resource_restore(resource=obj)
