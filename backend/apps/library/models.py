from django.conf import settings
from django.core.validators import URLValidator
from django.db import models

from apps.core.models import BaseModel

ACTIVE = models.Q(deleted_at__isnull=True)


class Grade(BaseModel):
    name = models.CharField(max_length=100)
    sort_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ("sort_order", "name")
        constraints = (
            models.UniqueConstraint(fields=("name",), condition=ACTIVE, name="grade_name_unique"),
        )

    def __str__(self) -> str:
        return self.name


class Category(BaseModel):
    """Node of a multi-level tree. `path` and inherited `grade` are maintained by services only.

    `path` holds internal ids from the root, e.g. "/1/5/12/", so a subtree is one prefix query.
    `grade` is NULL for a general category; under a graded parent it always equals the parent's.
    """

    PATH_MAX_LENGTH = 1024

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.PROTECT, related_name="children"
    )
    path = models.CharField(max_length=PATH_MAX_LENGTH, editable=False, db_index=True)
    grade = models.ForeignKey(
        Grade, null=True, blank=True, on_delete=models.PROTECT, related_name="categories"
    )
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ("sort_order", "name")
        indexes = (models.Index(fields=("parent", "sort_order"), name="category_parent_order_idx"),)
        constraints = (
            models.UniqueConstraint(
                fields=("parent", "name"), condition=ACTIVE, name="category_name_unique_in_parent"
            ),
            models.UniqueConstraint(
                fields=("name",),
                condition=ACTIVE & models.Q(parent__isnull=True),
                name="category_root_name_unique",
            ),
            models.CheckConstraint(
                condition=~models.Q(parent=models.F("id")), name="category_not_own_parent"
            ),
        )

    def __str__(self) -> str:
        return self.name

    @property
    def is_general(self) -> bool:
        return self.grade_id is None


class Lesson(BaseModel):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="lessons")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_lessons"
    )

    class Meta:
        ordering = ("sort_order", "title")
        indexes = (
            models.Index(
                fields=("category", "is_published", "sort_order"),
                name="lesson_category_published_idx",
            ),
        )
        constraints = (
            models.UniqueConstraint(
                fields=("category", "title"),
                condition=ACTIVE,
                name="lesson_title_unique_in_category",
            ),
            models.CheckConstraint(
                condition=models.Q(is_published=False) | models.Q(published_at__isnull=False),
                name="lesson_published_has_date",
            ),
        )

    def __str__(self) -> str:
        return self.title


class ResourceKind(models.TextChoices):
    DOCUMENT = "document", "Document"
    AUDIO_BOOK = "audio_book", "Audio book"
    VIDEO = "video", "Video"
    AUDIO_CLIP = "audio_clip", "Audio clip"


class LessonResource(BaseModel):
    """A link to a file hosted outside the platform (e.g. Google Drive). Nothing is uploaded."""

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="resources")
    kind = models.CharField(max_length=20, choices=ResourceKind.choices)
    title = models.CharField(max_length=200)
    # Any host is allowed; only http(s) so links can never run script (javascript:, data:).
    url = models.URLField(max_length=2000, validators=[URLValidator(schemes=["http", "https"])])
    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "title")
        indexes = (models.Index(fields=("lesson", "sort_order"), name="resource_lesson_order_idx"),)
        constraints = (
            models.UniqueConstraint(
                fields=("lesson", "url"), condition=ACTIVE, name="resource_url_unique_in_lesson"
            ),
            models.CheckConstraint(
                condition=models.Q(kind__in=ResourceKind.values), name="resource_kind_valid"
            ),
            models.CheckConstraint(
                condition=models.Q(duration_seconds__isnull=True)
                | ~models.Q(kind=ResourceKind.DOCUMENT),
                name="resource_document_has_no_duration",
            ),
        )

    def __str__(self) -> str:
        return self.title
