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


def create_customer(client: TestClient) -> int:
    response = client.post(
        "/customers",
        json={
            "name": "John Smith",
            "email": "john@example.com",
            "phoneNumber": "+36301234567",
        },
    )

    assert response.status_code == 201

    return int(response.json()["id"])


def test_api_create_customer(
    client: TestClient,
) -> None:
    response = client.post(
        "/customers",
        json={
            "name": "John Smith",
            "email": "john@example.com",
            "phoneNumber": "+36301234567",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["name"] == "John Smith"
    assert data["email"] == "john@example.com"
    assert data["phoneNumber"] == "+36301234567"


def test_api_create_customer_invalid_email(
    client: TestClient,
) -> None:
    response = client.post(
        "/customers",
        json={
            "name": "John Smith",
            "email": "invalid-email",
            "phoneNumber": "+36301234567",
        },
    )

    assert response.status_code == 400


def test_api_get_customer(
    client: TestClient,
) -> None:
    customer_id = create_customer(client)

    response = client.get(f"/customers/{customer_id}")

    assert response.status_code == 200
    assert response.json()["id"] == customer_id


def test_api_get_customer_not_found(
    client: TestClient,
) -> None:
    response = client.get("/customers/999999")

    assert response.status_code == 404


def test_api_list_customers_empty(
    client: TestClient,
) -> None:
    response = client.get("/customers")

    assert response.status_code == 200
    assert response.json() == []


def test_api_list_customers(
    client: TestClient,
) -> None:
    create_customer(client)
    create_customer(client)

    response = client.get("/customers")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_api_filter_customers_by_name(
    client: TestClient,
) -> None:
    customer_id = create_customer(client)

    second = client.post(
        "/customers",
        json={
            "name": "Alice Brown",
            "email": "alice@gmail.com",
            "phoneNumber": "+36307654321",
        },
    )

    assert second.status_code == 201

    response = client.get(
        "/customers",
        params={"name": "John"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == customer_id


def test_api_filter_customers_by_email(
    client: TestClient,
) -> None:
    customer_id = create_customer(client)

    response = client.get(
        "/customers",
        params={"email": "john@example.com"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == customer_id


def test_api_update_customer(
    client: TestClient,
) -> None:
    customer_id = create_customer(client)

    response = client.put(
        f"/customers/{customer_id}",
        json={
            "name": "Updated John",
            "email": "updated@example.com",
            "phoneNumber": "+36309999999",
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated John"
    assert response.json()["email"] == "updated@example.com"
    assert response.json()["phoneNumber"] == "+36309999999"


def test_api_update_customer_not_found(
    client: TestClient,
) -> None:
    response = client.put(
        "/customers/999999",
        json={
            "name": "John Smith",
            "email": "john@example.com",
            "phoneNumber": "+36301234567",
        },
    )

    assert response.status_code == 404


def test_api_update_customer_invalid(
    client: TestClient,
) -> None:
    customer_id = create_customer(client)

    response = client.put(
        f"/customers/{customer_id}",
        json={
            "name": "John Smith",
            "email": "invalid-email",
            "phoneNumber": "+36301234567",
        },
    )

    assert response.status_code == 400
