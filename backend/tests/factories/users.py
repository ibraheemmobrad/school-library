import factory

from apps.core.roles import Role
from apps.users.models import User


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    email = factory.Sequence(lambda number: f"staff{number}@example.com")
    full_name = factory.Faker("name", locale="ar_SA")
    role = Role.VOLUNTEER
    password = factory.django.Password("correct-horse-battery")
