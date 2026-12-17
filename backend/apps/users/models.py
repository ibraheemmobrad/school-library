from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import models

from apps.core.models import BaseModel
from apps.users.managers import UserManager


class User(BaseModel, AbstractBaseUser, PermissionsMixin):
    """Staff account. Students and parents never get accounts (they use access codes).

    Email stays unique even for soft-deleted users: a returning staff member is restored,
    not re-created.
    """

    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ("full_name",)

    class Meta:
        ordering = ("full_name",)

    def __str__(self) -> str:
        return self.email
