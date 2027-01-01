from typing import Any

import factory

from apps.access_codes.models import AccessCode
from apps.access_codes.services import access_code_create
from tests.factories.users import UserFactory


class AccessCodeFactory(factory.django.DjangoModelFactory):
    """Creates codes through the service so generation and scope rules always apply."""

    class Meta:
        model = AccessCode

    label = factory.Sequence(lambda number: f"مجموعة {number}")
    grants_full_access = True
    created_by = factory.SubFactory(UserFactory)

    @classmethod
    def _create(cls, model_class: type[AccessCode], *args: Any, **kwargs: Any) -> AccessCode:
        kwargs["actor"] = kwargs.pop("created_by")
        return access_code_create(**kwargs)
