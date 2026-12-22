import pytest
from pydantic import ValidationError

from models.dto import (
    CustomerCreate,
    CustomerUpdate,
    ItemCreate,
    ItemUpdate,
    TransactionCreate,
    TransactionItemCreate,
)


def test_valid_item() -> None:
    item = ItemCreate(
        name="Milk",
        price=500,
        quantity=20,
    )

    assert item.name == "Milk"
    assert item.price == 500
    assert item.quantity == 20
    assert item.id is None


def test_valid_custom_id() -> None:
    item = ItemCreate(
        id=12345,
        name="Milk",
        price=500,
        quantity=20,
    )

    assert item.id == 12345


def test_invalid_negative_price() -> None:
    with pytest.raises(ValidationError):
        ItemCreate(
            name="Milk",
            price=-500,
            quantity=20,
        )


def test_invalid_negative_quantity() -> None:
    with pytest.raises(ValidationError):
        ItemCreate(
            name="Milk",
            price=500,
            quantity=-20,
        )


def test_invalid_empty_name() -> None:
    with pytest.raises(ValidationError):
        ItemCreate(
            name="",
            price=500,
            quantity=20,
        )


def test_invalid_whitespace_name() -> None:
    with pytest.raises(ValidationError):
        ItemCreate(
            name="   ",
            price=500,
            quantity=20,
        )


def test_invalid_custom_id() -> None:
    with pytest.raises(ValidationError):
        ItemCreate(
            id=-1,
            name="Milk",
            price=500,
            quantity=20,
        )


def test_name_whitespace_removed() -> None:
    item = ItemCreate(
        name="   Milk   ",
        price=500,
        quantity=20,
    )

    assert item.name == "Milk"


def test_zero_price_and_quantity() -> None:
    item = ItemCreate(
        name="Milk",
        price=0,
        quantity=0,
    )

    assert item.price == 0
    assert item.quantity == 0


def test_valid_item_update() -> None:
    item = ItemUpdate(
        name="Fresh Milk",
        price=600,
        quantity=35,
    )

    assert item.name == "Fresh Milk"
    assert item.quantity == 35


def test_invalid_item_update() -> None:
    with pytest.raises(ValidationError):
        ItemUpdate(
            name="Milk",
            price=-100,
            quantity=20,
        )


# =========================
# CUSTOMER VALIDATION TESTS
# =========================


def test_valid_customer() -> None:
    customer = CustomerCreate(
        name="John Smith",
        email="john@example.com",
        phoneNumber="+36301234567",
    )

    assert customer.name == "John Smith"
    assert customer.email == "john@example.com"
    assert customer.phoneNumber == "+36301234567"


def test_invalid_customer_email() -> None:
    with pytest.raises(ValidationError):
        CustomerCreate(
            name="John Smith",
            email="invalid-email",
            phoneNumber="+36301234567",
        )


def test_invalid_customer_name() -> None:
    with pytest.raises(ValidationError):
        CustomerCreate(
            name="",
            email="john@example.com",
            phoneNumber="+36301234567",
        )


def test_customer_whitespace_name() -> None:
    with pytest.raises(ValidationError):
        CustomerCreate(
            name="   ",
            email="john@example.com",
            phoneNumber="+36301234567",
        )


def test_invalid_customer_phone() -> None:
    with pytest.raises(ValidationError):
        CustomerCreate(
            name="John Smith",
            email="john@example.com",
            phoneNumber="",
        )


def test_customer_whitespace_phone() -> None:
    with pytest.raises(ValidationError):
        CustomerCreate(
            name="John Smith",
            email="john@example.com",
            phoneNumber="   ",
        )


def test_customer_whitespace_removed() -> None:
    customer = CustomerCreate(
        name="   John Smith   ",
        email="john@example.com",
        phoneNumber="  +36301234567  ",
    )

    assert customer.name == "John Smith"
    assert customer.phoneNumber == "+36301234567"


def test_valid_customer_update() -> None:
    customer = CustomerUpdate(
        name="John Updated",
        email="updated@example.com",
        phoneNumber="+36309999999",
    )

    assert customer.name == "John Updated"
    assert customer.email == "updated@example.com"


def test_invalid_customer_update() -> None:
    with pytest.raises(ValidationError):
        CustomerUpdate(
            name="John Smith",
            email="invalid-email",
            phoneNumber="+36301234567",
        )


# =========================
# TRANSACTION VALIDATION TESTS
# =========================


def test_valid_transaction_item() -> None:
    item = TransactionItemCreate(
        itemId=1,
        quantity=3,
        salePrice=450,
    )

    assert item.itemId == 1
    assert item.quantity == 3
    assert item.salePrice == 450


def test_invalid_transaction_item_id() -> None:
    with pytest.raises(ValidationError):
        TransactionItemCreate(
            itemId=-1,
            quantity=3,
            salePrice=450,
        )


def test_zero_transaction_quantity() -> None:
    with pytest.raises(ValidationError):
        TransactionItemCreate(
            itemId=1,
            quantity=0,
            salePrice=450,
        )


def test_negative_transaction_quantity() -> None:
    with pytest.raises(ValidationError):
        TransactionItemCreate(
            itemId=1,
            quantity=-3,
            salePrice=450,
        )


def test_negative_sale_price() -> None:
    with pytest.raises(ValidationError):
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=-450,
        )


def test_zero_sale_price() -> None:
    item = TransactionItemCreate(
        itemId=1,
        quantity=3,
        salePrice=0,
    )

    assert item.salePrice == 0


def test_infinite_sale_price() -> None:
    with pytest.raises(ValidationError):
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=float("inf"),
        )


def test_nan_sale_price() -> None:
    with pytest.raises(ValidationError):
        TransactionItemCreate(
            itemId=1,
            quantity=3,
            salePrice=float("nan"),
        )


def test_valid_transaction_with_customer() -> None:
    transaction = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=1,
                quantity=3,
                salePrice=450,
            )
        ],
        customerId=1,
    )

    assert len(transaction.items) == 1
    assert transaction.customerId == 1


def test_valid_transaction_without_customer() -> None:
    transaction = TransactionCreate(
        items=[
            TransactionItemCreate(
                itemId=1,
                quantity=3,
                salePrice=450,
            )
        ]
    )

    assert transaction.customerId is None


def test_empty_transaction_items() -> None:
    with pytest.raises(ValidationError):
        TransactionCreate(items=[])


def test_invalid_transaction_customer_id() -> None:
    with pytest.raises(ValidationError):
        TransactionCreate(
            items=[
                TransactionItemCreate(
                    itemId=1,
                    quantity=3,
                    salePrice=450,
                )
            ],
            customerId=-1,
        )
