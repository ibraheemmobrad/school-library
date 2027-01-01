from pathlib import Path

import pytest
from django.conf import settings
from django.core.management import call_command

# The frontend generates its API types from this committed snapshot.
SCHEMA_SNAPSHOT = settings.REPO_ROOT / "frontend" / "openapi.yml"
REGENERATE = (
    "cd backend && uv run python manage.py spectacular --settings=config.settings.test "
    "--file ../frontend/openapi.yml && cd ../frontend && pnpm gen:api"
)


@pytest.mark.django_db
def test_openapi_schema_generates_without_warnings(tmp_path: Path) -> None:
    call_command("spectacular", "--validate", "--fail-on-warn", "--file", str(tmp_path / "s.yml"))


@pytest.mark.django_db
def test_frontend_schema_snapshot_is_up_to_date(tmp_path: Path) -> None:
    current = tmp_path / "schema.yml"
    call_command("spectacular", "--file", str(current))

    assert current.read_text() == SCHEMA_SNAPSHOT.read_text(), f"Schema changed; run: {REGENERATE}"
