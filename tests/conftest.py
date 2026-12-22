from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from app import app
from database import init_db

if TYPE_CHECKING:
    from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def setup_test_database(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    request: pytest.FixtureRequest,
) -> None:
    database_path = tmp_path / "test.sqlite3"

    monkeypatch.setenv(
        "DATABASE_PATH",
        str(database_path),
    )

    if request.node.get_closest_marker("unit") is not None:
        return

    init_db()


@pytest.fixture
def client() -> Iterator["TestClient"]:
    try:
        from fastapi.testclient import TestClient
    except (ImportError, RuntimeError) as exc:
        if "httpx" not in str(exc).lower():
            raise

        pytest.skip(f"HTTP testing dependency unavailable: {exc}")

    with TestClient(app) as test_client:
        yield test_client
