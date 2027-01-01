from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModel
from apps.library.models import Category, Grade

CODE_LENGTH = 10


class AccessCode(BaseModel):
    """Opens the library for students and parents without accounts (see ADR 0003).

    The code is stored retrievable so staff can re-share it. `label` must never contain
    personal data such as a student's name.
    """

    label = models.CharField(max_length=100)
    code = models.CharField(
        max_length=CODE_LENGTH,
        unique=True,
        editable=False,
        validators=[RegexValidator(rf"^\d{{{CODE_LENGTH}}}$", "The code must be 10 digits.")],
    )
    grants_full_access = models.BooleanField(default=False)
    grades = models.ManyToManyField(Grade, blank=True, related_name="access_codes")
    categories = models.ManyToManyField(Category, blank=True, related_name="access_codes")
    expires_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_access_codes"
    )

    class Meta:
        ordering = ("-created_at",)
        indexes = (
            models.Index(fields=("revoked_at", "expires_at"), name="access_code_validity_idx"),
        )

    def __str__(self) -> str:
        return self.label

    @property
    def is_active(self) -> bool:
        return (
            self.deleted_at is None
            and self.revoked_at is None
            and (self.expires_at is None or self.expires_at > timezone.now())
        )
