from unittest.mock import patch

import pytest

from exceptions import ConflictError, NotFoundError
from models.dto import ItemCreate, ItemResponse, ItemUpdate
from services import item_service

pytestmark = pytest.mark.unit


def test_create_item_unit_success() -> None:
    data = ItemCreate(
        name="Milk",
        price=500,
        quantity=20,
    )

    expected = ItemResponse(
        id=1,
        name="Milk",
        price=500,
        quantity=20,
    )

    with patch.object(
        item_service.item_dao,
        "create_item",
        return_value=expected,
    ) as mock_create:
        result = item_service.create_item(data)

        assert result == expected
        mock_create.assert_called_once()


def test_create_item_unit_conflict() -> None:
    data = ItemCreate(
        id=1,
        name="Milk",
        price=500,
        quantity=20,
    )

    with (
        patch.object(
            item_service.item_dao,
            "create_item",
            side_effect=ConflictError("Item already exists"),
        ),
        pytest.raises(ConflictError),
    ):
        item_service.create_item(data)


def test_get_item_unit_success() -> None:
    expected = ItemResponse(
        id=1,
        name="Milk",
        price=500,
        quantity=20,
    )

    with patch.object(
        item_service.item_dao,
        "get_item_by_id",
        return_value=expected,
    ) as mock_get:
        result = item_service.get_item(1)

        assert result == expected
        mock_get.assert_called_once_with(1)


def test_get_item_unit_not_found() -> None:
    with (
        patch.object(
            item_service.item_dao,
            "get_item_by_id",
            return_value=None,
        ),
        pytest.raises(NotFoundError),
    ):
        item_service.get_item(999)


def test_update_item_unit_success() -> None:
    data = ItemUpdate(
        name="Updated Milk",
        price=600,
        quantity=30,
    )

    expected = ItemResponse(
        id=1,
        name="Updated Milk",
        price=600,
        quantity=30,
    )

    with patch.object(
        item_service.item_dao,
        "update_item",
        return_value=expected,
    ) as mock_update:
        result = item_service.update_item(1, data)

        assert result == expected
        mock_update.assert_called_once()


def test_update_item_unit_not_found() -> None:
    data = ItemUpdate(
        name="Milk",
        price=500,
        quantity=20,
    )

    with (
        patch.object(
            item_service.item_dao,
            "update_item",
            return_value=None,
        ),
        pytest.raises(NotFoundError),
    ):
        item_service.update_item(999, data)


def test_delete_item_unit_success() -> None:
    with patch.object(
        item_service.item_dao,
        "delete_item",
        return_value=True,
    ) as mock_delete:
        item_service.delete_item(1)

        mock_delete.assert_called_once_with(1)


def test_delete_item_unit_not_found() -> None:
    with (
        patch.object(
            item_service.item_dao,
            "delete_item",
            return_value=False,
        ),
        pytest.raises(NotFoundError),
    ):
        item_service.delete_item(999)
