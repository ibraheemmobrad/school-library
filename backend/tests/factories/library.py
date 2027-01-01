import factory

from apps.library.models import Grade


class GradeFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Grade

    name = factory.Sequence(lambda number: f"الصف {number}")
    sort_order = factory.Sequence(lambda number: number)
