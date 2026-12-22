import pytest

from exceptions import BadRequestError, ConflictError, NotFoundError
from models.dto import ItemCreate, ItemUpdate
from services import item_service

# =========================
# CREATE
# =========================


def test_create_item_success() -> None:
    item = ItemCreate(
        name="Milk",
        price=500,
        quantity=20,
    )

    result = item_service.create_item(item)

    assert result.id > 0
    assert result.name == "Milk"
    assert result.price == 500
    assert result.quantity == 20

    assert item_service.get_item(result.id) == result


def test_create_item_duplicate_id() -> None:
    item = ItemCreate(
        id=100,
        name="Milk",
        price=500,
        quantity=20,
    )

    item_service.create_item(item)

    with pytest.raises(ConflictError):
        item_service.create_item(item)

    assert len(item_service.list_items()) == 1


# =========================
# READ
# =========================


def test_get_item_success() -> None:
    item = item_service.create_item(
        ItemCreate(
            name="Bread",
            price=350,
            quantity=15,
        )
    )

    result = item_service.get_item(item.id)

    assert result == item


def test_get_item_not_found() -> None:
    with pytest.raises(NotFoundError):
        item_service.get_item(999999)


# =========================
# UPDATE
# =========================


def test_update_item_success() -> None:
    item = item_service.create_item(
        ItemCreate(
            name="Milk",
            price=500,
            quantity=20,
        )
    )

    updated = item_service.update_item(
        item.id,
        ItemUpdate(
            name="Fresh Milk",
            price=600,
            quantity=35,
        ),
    )

    assert updated.id == item.id
    assert updated.name == "Fresh Milk"
    assert updated.price == 600
    assert updated.quantity == 35

    assert item_service.get_item(item.id) == updated


def test_update_item_not_found() -> None:
    item = ItemUpdate(
        name="Milk",
        price=500,
        quantity=20,
    )

    with pytest.raises(NotFoundError):
        item_service.update_item(999999, item)


# =========================
# DELETE
# =========================


def test_delete_item_success() -> None:
    item = item_service.create_item(
        ItemCreate(
            name="Chocolate",
            price=800,
            quantity=30,
        )
    )

    item_service.delete_item(item.id)

    with pytest.raises(NotFoundError):
        item_service.get_item(item.id)


def test_delete_item_not_found() -> None:
    with pytest.raises(NotFoundError):
        item_service.delete_item(999999)


# =========================
# LIST AND FILTER
# =========================


def test_list_items_success() -> None:
    item_service.create_item(
        ItemCreate(
            name="Milk",
            price=500,
            quantity=20,
        )
    )

    item_service.create_item(
        ItemCreate(
            name="Bread",
            price=350,
            quantity=15,
        )
    )

    result = item_service.list_items()

    assert len(result) == 2


def test_filter_items_by_quantity() -> None:
    item_service.create_item(
        ItemCreate(
            name="Milk",
            price=500,
            quantity=20,
        )
    )

    item_service.create_item(
        ItemCreate(
            name="Bread",
            price=350,
            quantity=15,
        )
    )

    result = item_service.list_items(quantity=20)

    assert len(result) == 1
    assert result[0].name == "Milk"


def test_filter_items_no_match() -> None:
    result = item_service.list_items(quantity=999)

    assert result == []


def test_filter_items_negative_quantity() -> None:
    with pytest.raises(BadRequestError):
        item_service.list_items(quantity=-1)
