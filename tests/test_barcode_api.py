import pytest

try:
    from fastapi.testclient import TestClient
except (ImportError, RuntimeError) as exc:
    if "httpx" not in str(exc).lower():
        raise
    pytest.skip(str(exc), allow_module_level=True)


def test_barcode_lifecycle(client: TestClient) -> None:
    payload = {"id": "barcode-abc", "name": "Milk", "price": 5, "quantity": 10}
    assert client.post("/items", json=payload).status_code == 201
    assert client.post("/items", json=payload).status_code == 409
    assert client.get("/items/barcode-abc").json()["id"] == "barcode-abc"
    assert client.get("/items/missing-abc").status_code == 404
    sale = {"items": [{"itemId": "barcode-abc", "quantity": 2, "salePrice": 4}]}
    response = client.post("/transactions", json=sale)
    assert response.status_code == 201
    assert response.json()["items"] == sale["items"]
    assert client.get("/items/barcode-abc").json()["quantity"] == 8
    tid = response.json()["id"]
    assert client.post(f"/transactions/{tid}/cancellation").status_code == 201
    assert client.get("/items/barcode-abc").json()["quantity"] == 10
    assert client.delete("/items/barcode-abc").status_code == 204
