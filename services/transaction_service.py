from contextlib import closing
from decimal import Decimal
from math import isfinite

from database import get_connection
from exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
)
from models import transaction_dao
from models.dto import (
    ItemId,
    TransactionCreate,
    TransactionItemCreate,
    TransactionResponse,
)


def calculate_total_amount(
    items: list[TransactionItemCreate],
) -> float:
    if not items:
        raise BadRequestError("Transaction must contain at least one item")

    total = sum(
        (Decimal(str(item.salePrice)) * item.quantity for item in items),
        Decimal(0),
    )

    result = float(total)

    if not isfinite(result):
        raise BadRequestError("Total amount is too large")

    return result


def aggregate_quantities(
    items: list[TransactionItemCreate],
) -> dict[ItemId, int]:
    quantities: dict[ItemId, int] = {}

    for item in items:
        quantities[item.itemId] = quantities.get(item.itemId, 0) + item.quantity

    return quantities


def create_transaction(
    data: TransactionCreate,
) -> TransactionResponse:
    total_amount = calculate_total_amount(data.items)
    quantities = aggregate_quantities(data.items)

    with closing(get_connection()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")

        if data.customerId is not None and not transaction_dao.customer_exists(
            conn, data.customerId
        ):
            raise NotFoundError(f"Customer {data.customerId} not found")

        for item_id, quantity in quantities.items():
            stock = transaction_dao.get_item_stock(conn, item_id)

            if stock is None:
                raise NotFoundError(f"Item {item_id} not found")

            if stock < quantity:
                raise BadRequestError(f"Insufficient stock for item {item_id}")

        transaction_id = transaction_dao.create_transaction(conn, data, total_amount)

        for item_id, quantity in quantities.items():
            updated = transaction_dao.decrease_stock(conn, item_id, quantity)

            if not updated:
                raise BadRequestError(f"Insufficient stock for item {item_id}")

        transaction = transaction_dao.get_transaction(conn, transaction_id)

        if transaction is None:
            raise RuntimeError("Failed to retrieve transaction")

        return transaction


def get_transaction(
    transaction_id: int,
) -> TransactionResponse:
    with closing(get_connection()) as conn:
        transaction = transaction_dao.get_transaction(conn, transaction_id)

        if transaction is None:
            raise NotFoundError(f"Transaction {transaction_id} not found")

        return transaction


def list_transactions(
    canceled: bool | None = None,
) -> list[TransactionResponse]:
    with closing(get_connection()) as conn:
        return transaction_dao.list_transactions(conn, canceled)


def cancel_transaction(
    transaction_id: int,
) -> TransactionResponse:
    with closing(get_connection()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")

        transaction = transaction_dao.get_transaction(conn, transaction_id)

        if transaction is None:
            raise NotFoundError(f"Transaction {transaction_id} not found")

        if transaction.canceled:
            raise ConflictError("Transaction is already canceled")

        restockable_items = transaction_dao.get_restockable_items(conn, transaction_id)

        for item_id, quantity in restockable_items:
            transaction_dao.increase_stock(conn, item_id, quantity)

        transaction_dao.mark_canceled(conn, transaction_id)

        transaction.canceled = True

        return transaction
