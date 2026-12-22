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


def create_transaction(
    client: TestClient,
    item_id: int,
) -> int:
    response = client.post(
        "/transactions",
        json={
            "items": [
                {
                    "itemId": item_id,
                    "quantity": 3,
                    "salePrice": 450,
                }
            ]
        },
    )

    assert response.status_code == 201

    return int(response.json()["id"])


def test_api_create_transaction(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    response = client.post(
        "/transactions",
        json={
            "items": [
                {
                    "itemId": item_id,
                    "quantity": 3,
                    "salePrice": 450,
                }
            ]
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["totalAmount"] == 1350
    assert data["customerId"] is None
    assert data["canceled"] is False

    assert len(data["items"]) == 1
    assert data["items"][0]["itemId"] == item_id
    assert data["items"][0]["quantity"] == 3
    assert data["items"][0]["salePrice"] == 450

    item = client.get(f"/items/{item_id}")

    assert item.status_code == 200
    assert item.json()["quantity"] == 17


def test_api_create_transaction_invalid(
    client: TestClient,
) -> None:
    response = client.post(
        "/transactions",
        json={"items": []},
    )

    assert response.status_code == 400


def test_api_create_transaction_missing_item(
    client: TestClient,
) -> None:
    response = client.post(
        "/transactions",
        json={
            "items": [
                {
                    "itemId": 999999,
                    "quantity": 3,
                    "salePrice": 450,
                }
            ]
        },
    )

    assert response.status_code == 404


def test_api_create_transaction_missing_customer(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    response = client.post(
        "/transactions",
        json={
            "items": [
                {
                    "itemId": item_id,
                    "quantity": 3,
                    "salePrice": 450,
                }
            ],
            "customerId": 999999,
        },
    )

    assert response.status_code == 404


def test_api_transaction_insufficient_stock(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    response = client.post(
        "/transactions",
        json={
            "items": [
                {
                    "itemId": item_id,
                    "quantity": 100,
                    "salePrice": 450,
                }
            ]
        },
    )

    assert response.status_code == 400

    item = client.get(f"/items/{item_id}")

    assert item.json()["quantity"] == 20

    transactions = client.get("/transactions")

    assert transactions.json() == []


def test_api_get_transaction(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    transaction_id = create_transaction(client, item_id)

    response = client.get(f"/transactions/{transaction_id}")

    assert response.status_code == 200
    assert response.json()["id"] == transaction_id
    assert response.json()["totalAmount"] == 1350


def test_api_get_transaction_not_found(
    client: TestClient,
) -> None:
    response = client.get("/transactions/999999")

    assert response.status_code == 404


def test_api_list_transactions_empty(
    client: TestClient,
) -> None:
    response = client.get("/transactions")

    assert response.status_code == 200
    assert response.json() == []


def test_api_list_transactions(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    create_transaction(client, item_id)
    create_transaction(client, item_id)

    response = client.get("/transactions")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_api_cancel_transaction(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    transaction_id = create_transaction(client, item_id)

    response = client.post(f"/transactions/{transaction_id}/cancellation")

    assert response.status_code == 201
    assert response.json()["canceled"] is True

    item = client.get(f"/items/{item_id}")

    assert item.json()["quantity"] == 20


def test_api_cancel_transaction_twice(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    transaction_id = create_transaction(client, item_id)

    url = f"/transactions/{transaction_id}/cancellation"

    first = client.post(url)
    second = client.post(url)

    assert first.status_code == 201
    assert second.status_code == 409

    item = client.get(f"/items/{item_id}")

    assert item.json()["quantity"] == 20


def test_api_cancel_transaction_not_found(
    client: TestClient,
) -> None:
    response = client.post("/transactions/999999/cancellation")

    assert response.status_code == 404


def test_api_filter_canceled_transactions(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    first_id = create_transaction(client, item_id)
    create_transaction(client, item_id)

    cancellation = client.post(f"/transactions/{first_id}/cancellation")

    assert cancellation.status_code == 201

    response = client.get(
        "/transactions",
        params={"canceled": "true"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == first_id
    assert response.json()[0]["canceled"] is True


def test_api_filter_active_transactions(
    client: TestClient,
) -> None:
    item_id = create_item(client)

    first_id = create_transaction(client, item_id)
    second_id = create_transaction(client, item_id)

    cancellation = client.post(f"/transactions/{first_id}/cancellation")

    assert cancellation.status_code == 201

    response = client.get(
        "/transactions",
        params={"canceled": "false"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == second_id
    assert response.json()[0]["canceled"] is False
