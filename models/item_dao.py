from database import get_connection
from exceptions import ConflictError
from models.dto import ItemCreate, ItemId, ItemResponse, ItemUpdate


def get_all_items(
    quantity: int | None = None,
) -> list[ItemResponse]:
    connection = get_connection()

    try:
        if quantity is None:
            rows = connection.execute(
                "SELECT id, name, price, quantity FROM items"
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT id, name, price, quantity
                FROM items
                WHERE quantity = ?
                """,
                (quantity,),
            ).fetchall()

        return [ItemResponse(**dict(row)) for row in rows]

    finally:
        connection.close()


def get_item_by_id(item_id: ItemId) -> ItemResponse | None:
    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT id, name, price, quantity FROM items WHERE id = ?",
            (item_id,),
        ).fetchone()

        if row is None:
            return None

        return ItemResponse(**dict(row))

    finally:
        connection.close()


def create_item(item: ItemCreate) -> ItemResponse:
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")
        item_id = item.id
        if item_id is None:
            while True:
                item_id = connection.execute(
                    "INSERT INTO item_id_sequence DEFAULT VALUES"
                ).lastrowid
                if item_id is None:
                    raise RuntimeError("Failed to generate item ID")
                if connection.execute(
                    "SELECT 1 FROM items WHERE id = ? OR id = ?",
                    (item_id, str(item_id)),
                ).fetchone() is None:
                    break
        alternate: ItemId
        if isinstance(item_id, int):
            alternate = str(item_id)
        else:
            alternate = item_id
            if item_id.isascii() and item_id.isdecimal() and len(item_id) <= 19:
                number = int(item_id)
                if 0 < number <= 9223372036854775807 and str(number) == item_id:
                    alternate = number
        if connection.execute(
            "SELECT 1 FROM items WHERE id = ?", (alternate,)
        ).fetchone() is not None:
            raise ConflictError(f"Item with ID {item_id} already exists")
        connection.execute(
            """
            INSERT INTO items (id, name, price, quantity)
            VALUES (?, ?, ?, ?)
            """,
            (item_id, item.name, item.price, item.quantity),
        )

        connection.commit()

        return ItemResponse(
            id=item_id,
            name=item.name,
            price=item.price,
            quantity=item.quantity,
        )

    finally:
        connection.close()


def update_item(
    item_id: ItemId,
    item: ItemUpdate,
) -> ItemResponse | None:
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE items
            SET name = ?, price = ?, quantity = ?
            WHERE id = ?
            """,
            (item.name, item.price, item.quantity, item_id),
        )

        if cursor.rowcount == 0:
            return None

        connection.commit()

        return ItemResponse(
            id=item_id,
            name=item.name,
            price=item.price,
            quantity=item.quantity,
        )

    finally:
        connection.close()


def delete_item(item_id: ItemId) -> bool:
    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM items WHERE id = ?",
            (item_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
