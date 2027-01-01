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
