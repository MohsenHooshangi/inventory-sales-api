import pytest

from exceptions import NotFoundError
from models.dto import CustomerCreate, CustomerUpdate
from services import customer_service

# =========================
# CREATE CUSTOMER
# =========================


def test_create_customer_success() -> None:
    data = CustomerCreate(
        name="John Smith",
        email="john@example.com",
        phoneNumber="+36301234567",
    )

    customer = customer_service.create_customer(data)

    assert customer.id > 0
    assert customer.name == "John Smith"
    assert customer.email == "john@example.com"
    assert customer.phoneNumber == "+36301234567"


def test_create_customer_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_create(data: CustomerCreate) -> None:
        raise RuntimeError("Database failure")

    monkeypatch.setattr(
        customer_service.customer_dao,
        "create_customer",
        fail_create,
    )

    data = CustomerCreate(
        name="John Smith",
        email="john@example.com",
        phoneNumber="+36301234567",
    )

    with pytest.raises(RuntimeError, match="Database failure"):
        customer_service.create_customer(data)


# =========================
# GET CUSTOMER
# =========================


def test_get_customer_success() -> None:
    created = customer_service.create_customer(
        CustomerCreate(
            name="Alice Brown",
            email="alice@example.com",
            phoneNumber="+36307654321",
        )
    )

    customer = customer_service.get_customer(created.id)

    assert customer == created


def test_get_customer_not_found() -> None:
    with pytest.raises(NotFoundError):
        customer_service.get_customer(999999)


# =========================
# UPDATE CUSTOMER
# =========================


def test_update_customer_success() -> None:
    created = customer_service.create_customer(
        CustomerCreate(
            name="John Smith",
            email="john@example.com",
            phoneNumber="+36301234567",
        )
    )

    updated = customer_service.update_customer(
        created.id,
        CustomerUpdate(
            name="John Updated",
            email="updated@example.com",
            phoneNumber="+36309999999",
        ),
    )

    assert updated.id == created.id
    assert updated.name == "John Updated"
    assert updated.email == "updated@example.com"
    assert updated.phoneNumber == "+36309999999"

    saved = customer_service.get_customer(created.id)

    assert saved == updated


def test_update_customer_not_found() -> None:
    data = CustomerUpdate(
        name="Unknown Customer",
        email="unknown@example.com",
        phoneNumber="+36301234567",
    )

    with pytest.raises(NotFoundError):
        customer_service.update_customer(999999, data)


# =========================
# LIST CUSTOMERS
# =========================


def test_list_customers_success() -> None:
    first = customer_service.create_customer(
        CustomerCreate(
            name="John Smith",
            email="john@example.com",
            phoneNumber="+36301234567",
        )
    )

    second = customer_service.create_customer(
        CustomerCreate(
            name="Alice Brown",
            email="alice@example.com",
            phoneNumber="+36307654321",
        )
    )

    customers = customer_service.list_customers()

    assert len(customers) == 2
    assert first in customers
    assert second in customers


def test_list_customers_empty() -> None:
    customers = customer_service.list_customers()

    assert customers == []


# =========================
# FILTER CUSTOMERS
# =========================


def test_filter_customers_by_name() -> None:
    customer_service.create_customer(
        CustomerCreate(
            name="John Smith",
            email="john@example.com",
            phoneNumber="+36301234567",
        )
    )

    customer_service.create_customer(
        CustomerCreate(
            name="Alice Brown",
            email="alice@example.com",
            phoneNumber="+36307654321",
        )
    )

    customers = customer_service.list_customers(name="John")

    assert len(customers) == 1
    assert customers[0].name == "John Smith"


def test_filter_customers_by_email() -> None:
    customer_service.create_customer(
        CustomerCreate(
            name="John Smith",
            email="john@gmail.com",
            phoneNumber="+36301234567",
        )
    )

    customer_service.create_customer(
        CustomerCreate(
            name="Alice Brown",
            email="alice@example.com",
            phoneNumber="+36307654321",
        )
    )

    customers = customer_service.list_customers(email="gmail.com")

    assert len(customers) == 1
    assert customers[0].email == "john@gmail.com"


def test_filter_customers_no_match() -> None:
    customer_service.create_customer(
        CustomerCreate(
            name="John Smith",
            email="john@example.com",
            phoneNumber="+36301234567",
        )
    )

    customers = customer_service.list_customers(name="Unknown")

    assert customers == []


def test_filter_customers_by_name_and_email() -> None:
    customer_service.create_customer(
        CustomerCreate(
            name="John Smith",
            email="john@gmail.com",
            phoneNumber="+36301234567",
        )
    )

    customer_service.create_customer(
        CustomerCreate(
            name="John Miller",
            email="miller@example.com",
            phoneNumber="+36307654321",
        )
    )

    customers = customer_service.list_customers(
        name="John",
        email="gmail.com",
    )

    assert len(customers) == 1
    assert customers[0].name == "John Smith"
