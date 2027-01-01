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
