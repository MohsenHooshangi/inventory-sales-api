from fastapi import APIRouter, status

from models.dto import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
)
from services import customer_service

router = APIRouter(
    prefix="/customers",
    tags=["Customers"],
)


@router.get(
    "",
    response_model=list[CustomerResponse],
    operation_id="list_customers",
)
def list_customers(
    name: str | None = None,
    email: str | None = None,
) -> list[CustomerResponse]:
    return customer_service.list_customers(
        name=name,
        email=email,
    )


@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
    operation_id="get_customer",
)
def get_customer(customer_id: int) -> CustomerResponse:
    return customer_service.get_customer(customer_id)


@router.post(
    "",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="create_customer",
)
def create_customer(
    data: CustomerCreate,
) -> CustomerResponse:
    return customer_service.create_customer(data)


@router.put(
    "/{customer_id}",
    response_model=CustomerResponse,
    responses={
        400: {"description": "Invalid customer data"},
        404: {"description": "Customer not found"},
    },
    operation_id="update_customer",
)
def update_customer(
    customer_id: int,
    data: CustomerUpdate,
) -> CustomerResponse:
    return customer_service.update_customer(
        customer_id,
        data,
    )
