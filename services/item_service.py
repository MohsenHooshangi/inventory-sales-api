import sqlite3

from exceptions import BadRequestError, ConflictError, NotFoundError
from models import item_dao
from models.dto import ItemCreate, ItemId, ItemResponse, ItemUpdate


def list_items(
    quantity: int | None = None,
) -> list[ItemResponse]:
    if quantity is not None and quantity < 0:
        raise BadRequestError("Quantity cannot be negative")

    return item_dao.get_all_items(quantity)


def get_item(item_id: ItemId) -> ItemResponse:
    item = item_dao.get_item_by_id(item_id)

    if item is None:
        raise NotFoundError(f"Item {item_id} not found")

    return item


def create_item(item: ItemCreate) -> ItemResponse:
    try:
        return item_dao.create_item(item)

    except sqlite3.IntegrityError as error:
        if error.sqlite_errorname == "SQLITE_CONSTRAINT_PRIMARYKEY":
            raise ConflictError(f"Item with ID {item.id} already exists") from error

        raise


def update_item(
    item_id: ItemId,
    item: ItemUpdate,
) -> ItemResponse:
    updated_item = item_dao.update_item(item_id, item)

    if updated_item is None:
        raise NotFoundError(f"Item {item_id} not found")

    return updated_item


def delete_item(item_id: ItemId) -> None:
    deleted = item_dao.delete_item(item_id)

    if not deleted:
        raise NotFoundError(f"Item {item_id} not found")


def resolve_item_id(value: str) -> ItemId:
    if item_dao.get_item_by_id(value) is not None:
        return value
    if value.isascii() and value.isdecimal() and len(value) <= 19:
        number = int(value)
        if 0 < number <= 9223372036854775807 and str(number) == value:
            return number
    return value
