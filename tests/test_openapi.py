import pytest

try:
    from fastapi.testclient import TestClient
except (ImportError, RuntimeError) as exc:
    if "httpx" not in str(exc).lower():
        raise

    pytest.skip(
        f"HTTP testing dependency unavailable: {exc}",
        allow_module_level=True,
    )


def test_openapi_available(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "paths" in response.json()


def test_openapi_no_422(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    for path in paths.values():
        for method, operation in path.items():
            if method in {
                "get",
                "post",
                "put",
                "delete",
                "patch",
            }:
                assert "422" not in operation["responses"]


def test_openapi_validation_error(
    client: TestClient,
) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    responses = paths["/items"]["post"]["responses"]

    assert "201" in responses
    assert "400" in responses
    assert "500" in responses
