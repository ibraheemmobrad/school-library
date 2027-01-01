from uuid import UUID

from django.db.models import QuerySet

from apps.library.models import Category, Grade, Lesson, LessonResource


def grade_list() -> QuerySet[Grade]:
    return Grade.objects.filter(deleted_at__isnull=True).order_by("sort_order", "name")


def grade_get(*, public_id: UUID) -> Grade | None:
    return grade_list().filter(public_id=public_id).first()


def category_list() -> QuerySet[Category]:
    return (
        Category.objects.filter(deleted_at__isnull=True)
        .select_related("grade", "parent")
        .order_by("sort_order", "name")
    )


def category_get(*, public_id: UUID) -> Category | None:
    return category_list().filter(public_id=public_id).first()


def lesson_list(*, category: Category | None = None) -> QuerySet[Lesson]:
    """Staff view: drafts included; lessons in deleted categories excluded."""
    lessons = Lesson.objects.filter(
        deleted_at__isnull=True, category__deleted_at__isnull=True
    ).select_related("category", "created_by")
    if category is not None:
        lessons = lessons.filter(category=category)
    return lessons.order_by("sort_order", "title")


def lesson_get(*, public_id: UUID) -> Lesson | None:
    return lesson_list().filter(public_id=public_id).first()


def lesson_resource_list(*, lesson: Lesson) -> QuerySet[LessonResource]:
    return LessonResource.objects.filter(
        lesson=lesson, deleted_at__isnull=True, lesson__deleted_at__isnull=True
    ).order_by("sort_order", "title")
