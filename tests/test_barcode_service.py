import pytest

from exceptions import ConflictError
from models.dto import ItemCreate, TransactionCreate, TransactionItemCreate
from services import item_service, transaction_service


def test_barcode_sale_and_refund() -> None:
    item = item_service.create_item(
        ItemCreate(id="barcode-abc", name="Milk", price=5, quantity=10)
    )
    sale = transaction_service.create_transaction(
        TransactionCreate(
            items=[TransactionItemCreate(itemId=item.id, quantity=2, salePrice=4)]
        )
    )
    assert sale.items[0].itemId == item.id
    assert item_service.get_item(item.id).quantity == 8
    transaction_service.cancel_transaction(sale.id)
    assert item_service.get_item(item.id).quantity == 10


def test_numeric_id_url_collision() -> None:
    item_service.create_item(ItemCreate(id="1", name="Milk", price=5, quantity=10))
    with pytest.raises(ConflictError):
        item_service.create_item(ItemCreate(id=1, name="Milk", price=5, quantity=10))
    generated = item_service.create_item(ItemCreate(name="Tea", price=5, quantity=10))
    assert generated.id != 1
    assert item_service.resolve_item_id("1") == "1"
