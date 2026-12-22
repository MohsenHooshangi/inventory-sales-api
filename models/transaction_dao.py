import sqlite3

from models.dto import (
    ItemId,
    TransactionCreate,
    TransactionItemResponse,
    TransactionResponse,
)


def customer_exists(
    conn: sqlite3.Connection,
    customer_id: int,
) -> bool:
    row = conn.execute(
        "SELECT id FROM customers WHERE id = ?",
        (customer_id,),
    ).fetchone()

    return row is not None


def get_item_stock(
    conn: sqlite3.Connection,
    item_id: ItemId,
) -> int | None:
    row = conn.execute(
        "SELECT quantity FROM items WHERE id = ?",
        (item_id,),
    ).fetchone()

    if row is None:
        return None

    return int(row["quantity"])


def decrease_stock(
    conn: sqlite3.Connection,
    item_id: ItemId,
    quantity: int,
) -> bool:
    cursor = conn.execute(
        """
        UPDATE items
        SET quantity = quantity - ?
        WHERE id = ? AND quantity >= ?
        """,
        (quantity, item_id, quantity),
    )

    return cursor.rowcount == 1


def increase_stock(
    conn: sqlite3.Connection,
    item_id: ItemId,
    quantity: int,
) -> None:
    conn.execute(
        """
        UPDATE items
        SET quantity = quantity + ?
        WHERE id = ?
        """,
        (quantity, item_id),
    )


def create_transaction(
    conn: sqlite3.Connection,
    data: TransactionCreate,
    total_amount: float,
) -> int:
    cursor = conn.execute(
        """
        INSERT INTO transactions (
            customer_id,
            total_amount,
            canceled
        )
        VALUES (?, ?, 0)
        """,
        (data.customerId, total_amount),
    )

    transaction_id = cursor.lastrowid

    if transaction_id is None:
        raise RuntimeError("Failed to create transaction")

    for item in data.items:
        conn.execute(
            """
            INSERT INTO transaction_items (
                transaction_id,
                item_id,
                quantity,
                sale_price
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                transaction_id,
                item.itemId,
                item.quantity,
                item.salePrice,
            ),
        )

    return transaction_id


def row_to_transaction(
    conn: sqlite3.Connection,
    row: sqlite3.Row,
) -> TransactionResponse:
    item_rows = conn.execute(
        """
        SELECT item_id, quantity, sale_price
        FROM transaction_items
        WHERE transaction_id = ?
        ORDER BY id
        """,
        (row["id"],),
    ).fetchall()

    items = [
        TransactionItemResponse(
            itemId=item["item_id"],
            quantity=item["quantity"],
            salePrice=item["sale_price"],
        )
        for item in item_rows
    ]

    return TransactionResponse(
        id=row["id"],
        items=items,
        totalAmount=row["total_amount"],
        customerId=row["customer_id"],
        canceled=bool(row["canceled"]),
    )


def get_transaction(
    conn: sqlite3.Connection,
    transaction_id: int,
) -> TransactionResponse | None:
    row = conn.execute(
        "SELECT * FROM transactions WHERE id = ?",
        (transaction_id,),
    ).fetchone()

    if row is None:
        return None

    return row_to_transaction(conn, row)


def list_transactions(
    conn: sqlite3.Connection,
    canceled: bool | None = None,
) -> list[TransactionResponse]:
    if canceled is None:
        rows = conn.execute("SELECT * FROM transactions ORDER BY id").fetchall()
    else:
        rows = conn.execute(
            """
            SELECT * FROM transactions
            WHERE canceled = ?
            ORDER BY id
            """,
            (int(canceled),),
        ).fetchall()

    return [row_to_transaction(conn, row) for row in rows]


def mark_canceled(
    conn: sqlite3.Connection,
    transaction_id: int,
) -> None:
    conn.execute(
        """
        UPDATE transactions
        SET canceled = 1
        WHERE id = ?
        """,
        (transaction_id,),
    )


def get_restockable_items(
    conn: sqlite3.Connection,
    transaction_id: int,
) -> list[tuple[ItemId, int]]:
    rows = conn.execute(
        """
        SELECT ti.item_id, ti.quantity
        FROM transaction_items AS ti
        WHERE ti.transaction_id = ?
        AND NOT EXISTS (
            SELECT 1
            FROM deleted_sale_items AS d
            WHERE d.transaction_item_id = ti.id
        )
        """,
        (transaction_id,),
    ).fetchall()

    return [(row["item_id"], int(row["quantity"])) for row in rows]
