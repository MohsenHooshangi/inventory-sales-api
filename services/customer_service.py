from exceptions import NotFoundError
from models import customer_dao
from models.dto import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
)


def create_customer(data: CustomerCreate) -> CustomerResponse:
    return customer_dao.create_customer(data)


def get_customer(customer_id: int) -> CustomerResponse:
    customer = customer_dao.get_customer(customer_id)

    if customer is None:
        raise NotFoundError(f"Customer {customer_id} not found")

    return customer


def list_customers(
    name: str | None = None,
    email: str | None = None,
) -> list[CustomerResponse]:
    return customer_dao.list_customers(
        name=name,
        email=email,
    )


def update_customer(
    customer_id: int,
    data: CustomerUpdate,
) -> CustomerResponse:
    customer = customer_dao.update_customer(
        customer_id,
        data,
    )

    if customer is None:
        raise NotFoundError(f"Customer {customer_id} not found")

    return customer
