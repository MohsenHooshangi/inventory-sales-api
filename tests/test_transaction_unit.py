import pytest

from exceptions import BadRequestError
from models.dto import TransactionItemCreate
from services import transaction_service

pytestmark = pytest.mark.unit


def test_aggregate_quantities_single_item() -> None:
    items = [
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=450,
        )
    ]

    result = transaction_service.aggregate_quantities(items)

    assert result == {1: 3}


def test_aggregate_quantities_multiple_items() -> None:
    items = [
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=450,
        ),
        TransactionItemCreate(
            itemId=2,
            quantity=5,
            salePrice=300,
        ),
    ]

    result = transaction_service.aggregate_quantities(items)

    assert result == {1: 3, 2: 5}


def test_aggregate_quantities_duplicate_items() -> None:
    items = [
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=450,
        ),
        TransactionItemCreate(
            itemId=1,
            quantity=5,
            salePrice=400,
        ),
    ]

    result = transaction_service.aggregate_quantities(items)

    assert result == {1: 8}


def test_aggregate_quantities_empty() -> None:
    result = transaction_service.aggregate_quantities([])

    assert result == {}


def test_calculate_total_unit_success() -> None:
    items = [
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=450,
        )
    ]

    result = transaction_service.calculate_total_amount(items)

    assert result == 1350


def test_calculate_total_unit_failure() -> None:
    with pytest.raises(BadRequestError):
        transaction_service.calculate_total_amount([])
