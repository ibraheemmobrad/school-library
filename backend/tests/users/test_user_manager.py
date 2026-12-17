import pytest
from django.core.exceptions import ValidationError

from apps.users.models import User
from tests.factories import UserFactory


@pytest.mark.django_db
def test_create_user_normalizes_email_and_hashes_password() -> None:
    user = User.objects.create_user(
        email="Staff@Example.COM", password="correct-horse-battery", full_name="مشرف"
    )

    assert user.email == "staff@example.com"
    assert user.check_password("correct-horse-battery")
    assert not user.is_staff
    assert not user.is_superuser


@pytest.mark.django_db
def test_create_superuser_sets_admin_flags() -> None:
    user = User.objects.create_superuser(
        email="admin@example.com", password="correct-horse-battery", full_name="مدير"
    )

    assert user.is_staff
    assert user.is_superuser


@pytest.mark.django_db
def test_create_user_rejects_duplicate_email_case_insensitively() -> None:
    UserFactory(email="staff@example.com")

    with pytest.raises(ValidationError):
        User.objects.create_user(email="STAFF@example.com", password="x", full_name="آخر")


def test_create_user_requires_email() -> None:
    with pytest.raises(ValueError, match="email"):
        User.objects.create_user(email="", password="x", full_name="بدون بريد")
