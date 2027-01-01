from django.db.models import QuerySet
from rest_framework.pagination import PageNumberPagination
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer
from rest_framework.views import APIView


class StandardPagination(PageNumberPagination):
    """`{"count", "next", "previous", "results"}` for every list endpoint."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


def get_paginated_response(
    *,
    serializer_class: type[BaseSerializer],
    queryset: QuerySet,
    request: Request,
    view: APIView,
    pagination_class: type[PageNumberPagination] = StandardPagination,
) -> Response:
    paginator = pagination_class()
    page = paginator.paginate_queryset(queryset, request, view=view)
    serializer = serializer_class(page, many=True)
    return paginator.get_paginated_response(serializer.data)
