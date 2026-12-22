import sqlite3

import pytest

from exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
)
from models.dto import (
    CustomerCreate,
    ItemCreate,
    TransactionCreate,
    TransactionItemCreate,
)
from services import (
    customer_service,
    item_service,
    transaction_service,
)


def test_calculate_total_single_item() -> None:
    items = [
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=450,
        )
    ]

    total = transaction_service.calculate_total_amount(items)

    assert total == 1350


def test_calculate_total_multiple_items() -> None:
    items = [
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=450,
        ),
        TransactionItemCreate(
            itemId=2,
            quantity=2,
            salePrice=300,
        ),
        TransactionItemCreate(
            itemId=3,
            quantity=1,
            salePrice=250,
        ),
    ]

    total = transaction_service.calculate_total_amount(items)

    assert total == 2200


def test_calculate_total_empty_items() -> None:
    with pytest.raises(BadRequestError):
        transaction_service.calculate_total_amount([])


def test_calculate_total_decimal_prices() -> None:
    items = [
        TransactionItemCreate(
            itemId=1,
            quantity=1,
            salePrice=0.1,
        ),
        TransactionItemCreate(
            itemId=2,
            quantity=1,
            salePrice=0.2,
        ),
    ]

    total = transaction_service.calculate_total_amount(items)

    assert total == 0.3


def test_calculate_total_zero_price() -> None:
    items = [
        TransactionItemCreate(
            itemId=1,
            quantity=5,
            salePrice=0,
        )
    ]

    total = transaction_service.calculate_total_amount(items)

    assert total == 0


def create_test_item(
    name: str = "Milk",
    quantity: int = 20,
    price: float = 500,
) -> int:
    item = item_service.create_item(
        ItemCreate(
            name=name,
            price=price,
            quantity=quantity,
        )
    )

    return item.id


def test_create_transaction_success() -> None:
    item_id = create_test_item()

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=item_id,
                quantity=3,
                salePrice=450,
            )
        ]
    )

    transaction = transaction_service.create_transaction(data)

    assert transaction.id > 0
    assert transaction.totalAmount == 1350
    assert transaction.customerId is None
    assert transaction.canceled is False

    assert len(transaction.items) == 1
    assert transaction.items[0].itemId == item_id
    assert transaction.items[0].quantity == 3
    assert transaction.items[0].salePrice == 450

    item = item_service.get_item(item_id)

    assert item.quantity == 17


def test_create_transaction_multiple_items() -> None:
    milk_id = create_test_item(
        name="Milk",
        quantity=20,
    )

    bread_id = create_test_item(
        name="Bread",
        quantity=15,
    )

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=milk_id,
                quantity=3,
                salePrice=450,
            ),
            TransactionItemCreate(
                itemId=bread_id,
                quantity=2,
                salePrice=300,
            ),
        ]
    )

    transaction = transaction_service.create_transaction(data)

    assert transaction.totalAmount == 1950
    assert len(transaction.items) == 2

    assert item_service.get_item(milk_id).quantity == 17
    assert item_service.get_item(bread_id).quantity == 13


def test_create_transaction_with_customer() -> None:
    item_id = create_test_item()

    customer = customer_service.create_customer(
        CustomerCreate(
            name="John Smith",
            email="john@example.com",
            phoneNumber="+36301234567",
        )
    )

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=item_id,
                quantity=2,
                salePrice=450,
            )
        ],
        customerId=customer.id,
    )

    transaction = transaction_service.create_transaction(data)

    assert transaction.customerId == customer.id
    assert transaction.totalAmount == 900
    assert item_service.get_item(item_id).quantity == 18


def test_create_transaction_item_not_found() -> None:
    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=999999,
                quantity=3,
                salePrice=450,
            )
        ]
    )

    with pytest.raises(NotFoundError):
        transaction_service.create_transaction(data)

    assert transaction_service.list_transactions() == []


def test_create_transaction_customer_not_found() -> None:
    item_id = create_test_item()

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=item_id,
                quantity=3,
                salePrice=450,
            )
        ],
        customerId=999999,
    )

    with pytest.raises(NotFoundError):
        transaction_service.create_transaction(data)

    assert item_service.get_item(item_id).quantity == 20
    assert transaction_service.list_transactions() == []


def test_create_transaction_insufficient_stock() -> None:
    item_id = create_test_item(quantity=5)

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=item_id,
                quantity=10,
                salePrice=450,
            )
        ]
    )

    with pytest.raises(BadRequestError):
        transaction_service.create_transaction(data)

    assert item_service.get_item(item_id).quantity == 5
    assert transaction_service.list_transactions() == []


def test_create_transaction_exact_stock() -> None:
    item_id = create_test_item(quantity=5)

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=item_id,
                quantity=5,
                salePrice=450,
            )
        ]
    )

    transaction = transaction_service.create_transaction(data)

    assert transaction.totalAmount == 2250
    assert item_service.get_item(item_id).quantity == 0


def test_create_transaction_duplicate_items() -> None:
    item_id = create_test_item(quantity=20)

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=item_id,
                quantity=3,
                salePrice=500,
            ),
            TransactionItemCreate(
                itemId=item_id,
                quantity=4,
                salePrice=450,
            ),
        ]
    )

    transaction = transaction_service.create_transaction(data)

    assert transaction.totalAmount == 3300
    assert len(transaction.items) == 2
    assert item_service.get_item(item_id).quantity == 13


def test_duplicate_items_insufficient_stock() -> None:
    item_id = create_test_item(quantity=20)

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=item_id,
                quantity=12,
                salePrice=500,
            ),
            TransactionItemCreate(
                itemId=item_id,
                quantity=15,
                salePrice=450,
            ),
        ]
    )

    with pytest.raises(BadRequestError):
        transaction_service.create_transaction(data)

    assert item_service.get_item(item_id).quantity == 20
    assert transaction_service.list_transactions() == []


def create_test_transaction(item_id: int) -> int:
    transaction = transaction_service.create_transaction(
        TransactionCreate(
            items=[
                TransactionItemCreate(
                    itemId=item_id,
                    quantity=3,
                    salePrice=450,
                )
            ]
        )
    )

    return transaction.id


def test_get_transaction_success() -> None:
    item_id = create_test_item()
    transaction_id = create_test_transaction(item_id)

    transaction = transaction_service.get_transaction(transaction_id)

    assert transaction.id == transaction_id
    assert transaction.totalAmount == 1350
    assert transaction.canceled is False


def test_get_transaction_not_found() -> None:
    with pytest.raises(NotFoundError):
        transaction_service.get_transaction(999999)


def test_list_transactions_empty() -> None:
    assert transaction_service.list_transactions() == []


def test_list_transactions_success() -> None:
    item_id = create_test_item()

    first_id = create_test_transaction(item_id)
    second_id = create_test_transaction(item_id)

    transactions = transaction_service.list_transactions()

    assert len(transactions) == 2

    ids = [transaction.id for transaction in transactions]

    assert first_id in ids
    assert second_id in ids


def test_filter_canceled_transactions() -> None:
    item_id = create_test_item()

    first_id = create_test_transaction(item_id)
    create_test_transaction(item_id)

    transaction_service.cancel_transaction(first_id)

    transactions = transaction_service.list_transactions(canceled=True)

    assert len(transactions) == 1
    assert transactions[0].id == first_id
    assert transactions[0].canceled is True


def test_filter_active_transactions() -> None:
    item_id = create_test_item()

    first_id = create_test_transaction(item_id)
    second_id = create_test_transaction(item_id)

    transaction_service.cancel_transaction(first_id)

    transactions = transaction_service.list_transactions(canceled=False)

    assert len(transactions) == 1
    assert transactions[0].id == second_id
    assert transactions[0].canceled is False


def test_cancel_transaction_success() -> None:
    item_id = create_test_item()
    transaction_id = create_test_transaction(item_id)

    assert item_service.get_item(item_id).quantity == 17

    transaction = transaction_service.cancel_transaction(transaction_id)

    assert transaction.id == transaction_id
    assert transaction.canceled is True
    assert transaction.totalAmount == 1350

    assert item_service.get_item(item_id).quantity == 20

    saved = transaction_service.get_transaction(transaction_id)

    assert saved.canceled is True


def test_cancel_transaction_twice() -> None:
    item_id = create_test_item()
    transaction_id = create_test_transaction(item_id)

    transaction_service.cancel_transaction(transaction_id)

    with pytest.raises(ConflictError):
        transaction_service.cancel_transaction(transaction_id)

    assert item_service.get_item(item_id).quantity == 20


def test_cancel_transaction_not_found() -> None:
    with pytest.raises(NotFoundError):
        transaction_service.cancel_transaction(999999)


def test_cancel_transaction_deleted_item() -> None:
    item_id = create_test_item()
    transaction_id = create_test_transaction(item_id)

    item_service.delete_item(item_id)

    transaction = transaction_service.cancel_transaction(transaction_id)

    assert transaction.canceled is True
    assert transaction.items[0].itemId == item_id

    with pytest.raises(NotFoundError):
        item_service.get_item(item_id)


def test_cancel_transaction_reused_item_id() -> None:
    item_id = create_test_item(name="Milk")
    transaction_id = create_test_transaction(item_id)

    item_service.delete_item(item_id)

    new_item = item_service.create_item(
        ItemCreate(
            id=item_id,
            name="Chocolate",
            price=800,
            quantity=10,
        )
    )

    transaction = transaction_service.cancel_transaction(transaction_id)

    assert transaction.canceled is True

    saved_item = item_service.get_item(new_item.id)

    assert saved_item.name == "Chocolate"
    assert saved_item.quantity == 10


def test_transaction_atomicity() -> None:
    first_id = create_test_item(
        name="Milk",
        quantity=20,
    )

    second_id = create_test_item(
        name="Bread",
        quantity=2,
    )

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=first_id,
                quantity=3,
                salePrice=450,
            ),
            TransactionItemCreate(
                itemId=second_id,
                quantity=5,
                salePrice=300,
            ),
        ]
    )

    with pytest.raises(BadRequestError):
        transaction_service.create_transaction(data)

    assert item_service.get_item(first_id).quantity == 20
    assert item_service.get_item(second_id).quantity == 2
    assert transaction_service.list_transactions() == []


def test_create_transaction_rollback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    item_id = create_test_item(quantity=20)

    original_decrease = transaction_service.transaction_dao.decrease_stock

    def failing_decrease(
        conn: sqlite3.Connection,
        item_id: int,
        quantity: int,
    ) -> bool:
        original_decrease(conn, item_id, quantity)

        raise RuntimeError("Simulated database failure")

    monkeypatch.setattr(
        transaction_service.transaction_dao,
        "decrease_stock",
        failing_decrease,
    )

    data = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=item_id,
                quantity=3,
                salePrice=450,
            )
        ]
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated database failure",
    ):
        transaction_service.create_transaction(data)

    assert item_service.get_item(item_id).quantity == 20
    assert transaction_service.list_transactions() == []


def test_cancel_transaction_rollback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    item_id = create_test_item()
    transaction_id = create_test_transaction(item_id)

    original_mark_canceled = transaction_service.transaction_dao.mark_canceled

    def failing_mark_canceled(
        conn: sqlite3.Connection,
        transaction_id: int,
    ) -> None:
        original_mark_canceled(conn, transaction_id)

        raise RuntimeError("Simulated cancellation failure")

    monkeypatch.setattr(
        transaction_service.transaction_dao,
        "mark_canceled",
        failing_mark_canceled,
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated cancellation failure",
    ):
        transaction_service.cancel_transaction(transaction_id)

    transaction = transaction_service.get_transaction(transaction_id)

    assert transaction.canceled is False
    assert item_service.get_item(item_id).quantity == 17
