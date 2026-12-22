from unittest.mock import patch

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

from app import app
from services import item_service


def create_item(client: TestClient) -> int:
    response = client.post(
        "/items",
        json={
            "name": "Milk",
            "price": 500,
            "quantity": 20,
        },
    )

    assert response.status_code == 201

    return int(response.json()["id"])


def test_api_create_item(client: TestClient) -> None:
    response = client.post(
        "/items",
        json={
            "name": "Milk",
            "price": 500,
            "quantity": 20,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["name"] == "Milk"
    assert data["price"] == 500
    assert data["quantity"] == 20


def test_api_create_item_custom_id(
    client: TestClient,
) -> None:
    response = client.post(
        "/items",
        json={
            "id": 100,
            "name": "Milk",
            "price": 500,
            "quantity": 20,
        },
    )

    assert response.status_code == 201
    assert response.json()["id"] == 100


def test_api_create_item_invalid(
    client: TestClient,
) -> None:
    response = client.post(
        "/items",
        json={
            "name": "",
            "price": -500,
            "quantity": -20,
        },
    )

    assert response.status_code == 400


def test_api_create_item_duplicate_id(
    client: TestClient,
) -> None:
    data = {
        "id": 100,
        "name": "Milk",
        "price": 500,
        "quantity": 20,
    }

    first = client.post("/items", json=data)
    second = client.post("/items", json=data)

    assert first.status_code == 201
    assert second.status_code == 409


def test_api_get_item(client: TestClient) -> None:
    item_id = create_item(client)

    response = client.get(f"/items/{item_id}")

    assert response.status_code == 200
    assert response.json()["id"] == item_id
    assert response.json()["name"] == "Milk"


def test_api_get_item_not_found(
    client: TestClient,
) -> None:
    response = client.get("/items/999999")

    assert response.status_code == 404


def test_api_list_items_empty(
    client: TestClient,
) -> None:
    response = client.get("/items")

    assert response.status_code == 200
    assert response.json() == []


def test_api_list_items(client: TestClient) -> None:
    create_item(client)
    create_item(client)

    response = client.get("/items")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_api_filter_items_by_quantity(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    second = client.post(
        "/items",
        json={
            "name": "Bread",
            "price": 300,
            "quantity": 5,
        },
    )

    assert second.status_code == 201

    response = client.get(
        "/items",
        params={"quantity": 20},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == item_id


def test_api_update_item(client: TestClient) -> None:
    item_id = create_item(client)

    response = client.put(
        f"/items/{item_id}",
        json={
            "name": "Updated Milk",
            "price": 600,
            "quantity": 30,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Milk"
    assert response.json()["price"] == 600
    assert response.json()["quantity"] == 30


def test_api_update_item_not_found(
    client: TestClient,
) -> None:
    response = client.put(
        "/items/999999",
        json={
            "name": "Milk",
            "price": 500,
            "quantity": 20,
        },
    )

    assert response.status_code == 404


def test_api_update_item_invalid(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    response = client.put(
        f"/items/{item_id}",
        json={
            "name": "Milk",
            "price": -500,
            "quantity": 20,
        },
    )

    assert response.status_code == 400


def test_api_delete_item(client: TestClient) -> None:
    item_id = create_item(client)

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert response.content == b""

    result = client.get(f"/items/{item_id}")

    assert result.status_code == 404


def test_api_delete_item_not_found(
    client: TestClient,
) -> None:
    response = client.delete("/items/999999")

    assert response.status_code == 404


def test_api_internal_server_error() -> None:
    with (
        patch.object(
            item_service,
            "list_items",
            side_effect=RuntimeError("Simulated failure"),
        ),
        TestClient(
            app,
            raise_server_exceptions=False,
        ) as client,
    ):
        response = client.get("/items")

    assert response.status_code == 500
    assert "Simulated failure" not in response.text
