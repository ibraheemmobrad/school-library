from typing import Any

import factory

from apps.library.models import Category, Grade, Lesson, LessonResource, ResourceKind
from apps.library.services import category_create
from tests.factories.users import UserFactory


class GradeFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Grade

    name = factory.Sequence(lambda number: f"الصف {number}")
    sort_order = factory.Sequence(lambda number: number)


class CategoryFactory(factory.django.DjangoModelFactory):
    """Creates categories through the service so `path` and inherited grade stay consistent."""

    class Meta:
        model = Category

    name = factory.Sequence(lambda number: f"تصنيف {number}")
    parent = None
    grade = None
    description = ""
    sort_order = 0

    @classmethod
    def _create(cls, model_class: type[Category], *args: Any, **kwargs: Any) -> Category:
        return category_create(**kwargs)


class LessonFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Lesson

    category = factory.SubFactory(CategoryFactory)
    title = factory.Sequence(lambda number: f"الدرس {number}")
    description = ""
    sort_order = 0
    created_by = factory.SubFactory(UserFactory)


class LessonResourceFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = LessonResource

    lesson = factory.SubFactory(LessonFactory)
    kind = ResourceKind.AUDIO_BOOK
    title = factory.Sequence(lambda number: f"ملف {number}")
    url = factory.Sequence(lambda number: f"https://drive.google.com/file/d/file-{number}/view")
    duration_seconds = None
    sort_order = 0
