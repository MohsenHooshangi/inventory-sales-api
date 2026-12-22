from unittest.mock import MagicMock, patch

import pytest

from exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
)
from models.dto import (
    TransactionCreate,
    TransactionItemCreate,
    TransactionItemResponse,
    TransactionResponse,
)
from services import transaction_service

pytestmark = pytest.mark.unit


@pytest.fixture
def mock_connection():
    connection = MagicMock()

    with patch.object(
        transaction_service,
        "get_connection",
        return_value=connection,
    ):
        yield connection


@pytest.fixture
def mock_dao():
    with patch.object(
        transaction_service,
        "transaction_dao",
    ) as dao:
        yield dao


def make_transaction_data() -> TransactionCreate:
    return TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=1,
                quantity=3,
                salePrice=450,
            )
        ]
    )


def make_transaction_response(
    canceled: bool = False,
) -> TransactionResponse:
    return TransactionResponse(
        id=1,
        items=[
            TransactionItemResponse(
                itemId=1,
                quantity=3,
                salePrice=450,
            )
        ],
        totalAmount=1350,
        customerId=None,
        canceled=canceled,
    )


# CREATE TRANSACTION TESTS


def test_create_transaction_unit_success(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    data = make_transaction_data()
    expected = make_transaction_response()

    mock_dao.get_item_stock.return_value = 20
    mock_dao.create_transaction.return_value = 1
    mock_dao.decrease_stock.return_value = True
    mock_dao.get_transaction.return_value = expected

    result = transaction_service.create_transaction(data)

    assert result == expected

    mock_connection.execute.assert_called_once_with("BEGIN IMMEDIATE")

    mock_dao.create_transaction.assert_called_once_with(mock_connection, data, 1350)

    mock_dao.decrease_stock.assert_called_once_with(mock_connection, 1, 3)

    mock_connection.close.assert_called_once()


def test_create_transaction_unit_missing_item(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    data = make_transaction_data()

    mock_dao.get_item_stock.return_value = None

    with pytest.raises(NotFoundError):
        transaction_service.create_transaction(data)

    mock_dao.create_transaction.assert_not_called()
    mock_dao.decrease_stock.assert_not_called()


def test_create_transaction_unit_insufficient_stock(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    data = make_transaction_data()

    mock_dao.get_item_stock.return_value = 2

    with pytest.raises(BadRequestError):
        transaction_service.create_transaction(data)

    mock_dao.create_transaction.assert_not_called()
    mock_dao.decrease_stock.assert_not_called()


def test_create_transaction_unit_missing_customer(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    data = make_transaction_data()
    data.customerId = 999

    mock_dao.customer_exists.return_value = False

    with pytest.raises(NotFoundError):
        transaction_service.create_transaction(data)

    mock_dao.customer_exists.assert_called_once_with(mock_connection, 999)

    mock_dao.create_transaction.assert_not_called()


def test_create_transaction_unit_stock_update_failure(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    data = make_transaction_data()

    mock_dao.get_item_stock.return_value = 20
    mock_dao.create_transaction.return_value = 1
    mock_dao.decrease_stock.return_value = False

    with pytest.raises(BadRequestError):
        transaction_service.create_transaction(data)

    mock_dao.get_transaction.assert_not_called()


def test_create_transaction_unit_retrieval_failure(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    data = make_transaction_data()

    mock_dao.get_item_stock.return_value = 20
    mock_dao.create_transaction.return_value = 1
    mock_dao.decrease_stock.return_value = True
    mock_dao.get_transaction.return_value = None

    with pytest.raises(RuntimeError):
        transaction_service.create_transaction(data)


# CANCEL TRANSACTION TESTS


def test_cancel_transaction_unit_success(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    mock_dao.get_transaction.return_value = make_transaction_response()

    mock_dao.get_restockable_items.return_value = [(1, 3)]

    result = transaction_service.cancel_transaction(1)

    assert result.canceled is True

    mock_dao.increase_stock.assert_called_once_with(mock_connection, 1, 3)

    mock_dao.mark_canceled.assert_called_once_with(mock_connection, 1)


def test_cancel_transaction_unit_not_found(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    mock_dao.get_transaction.return_value = None

    with pytest.raises(NotFoundError):
        transaction_service.cancel_transaction(999)

    mock_dao.increase_stock.assert_not_called()
    mock_dao.mark_canceled.assert_not_called()


def test_cancel_transaction_unit_already_canceled(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    mock_dao.get_transaction.return_value = make_transaction_response(canceled=True)

    with pytest.raises(ConflictError):
        transaction_service.cancel_transaction(1)

    mock_dao.increase_stock.assert_not_called()
    mock_dao.mark_canceled.assert_not_called()


def test_cancel_transaction_unit_deleted_items(
    mock_connection: MagicMock,
    mock_dao: MagicMock,
) -> None:
    mock_dao.get_transaction.return_value = make_transaction_response()

    mock_dao.get_restockable_items.return_value = []

    result = transaction_service.cancel_transaction(1)

    assert result.canceled is True

    mock_dao.increase_stock.assert_not_called()

    mock_dao.mark_canceled.assert_called_once_with(mock_connection, 1)
