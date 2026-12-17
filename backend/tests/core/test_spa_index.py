from pathlib import Path

import pytest
from django.test import Client
from django.urls import Resolver404, resolve
from pytest_django.fixtures import Settings


def test_spa_index_serves_built_frontend_for_client_routes(
    client: Client, settings: Settings, tmp_path: Path
) -> None:
    index_file = tmp_path / "index.html"
    index_file.write_text('<html lang="ar" dir="rtl"></html>', encoding="utf-8")
    settings.FRONTEND_INDEX_FILE = index_file

    response = client.get("/library/some/deep/route")

    assert response.status_code == 200
    assert b'dir="rtl"' in b"".join(response.streaming_content)


def test_spa_index_returns_404_when_frontend_is_not_built(
    client: Client, settings: Settings, tmp_path: Path
) -> None:
    settings.FRONTEND_INDEX_FILE = tmp_path / "missing.html"

    response = client.get("/")

    assert response.status_code == 404


@pytest.mark.parametrize("path", ["/api/v1/unknown/", "/static/missing.js", "/health/extra/"])
def test_spa_catch_all_does_not_shadow_backend_routes(path: str) -> None:
    with pytest.raises(Resolver404):
        resolve(path)
