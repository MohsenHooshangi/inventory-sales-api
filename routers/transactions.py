from fastapi import APIRouter, status

from models.dto import (
    TransactionCreate,
    TransactionResponse,
)
from services import transaction_service

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


@router.get(
    "",
    response_model=list[TransactionResponse],
    operation_id="list_transactions",
)
def list_transactions(
    canceled: bool | None = None,
) -> list[TransactionResponse]:
    return transaction_service.list_transactions(canceled)


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse,
    operation_id="get_transaction",
)
def get_transaction(
    transaction_id: int,
) -> TransactionResponse:
    return transaction_service.get_transaction(transaction_id)


@router.post(
    "",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"description": "Invalid data or insufficient stock"},
        404: {"description": "Item or customer not found"},
    },
    operation_id="create_transaction",
)
def create_transaction(
    data: TransactionCreate,
) -> TransactionResponse:
    return transaction_service.create_transaction(data)


@router.post(
    "/{transaction_id}/cancellation",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        404: {"description": "Transaction not found"},
        409: {"description": "Transaction already canceled"},
    },
    operation_id="cancel_transaction",
)
def cancel_transaction(
    transaction_id: int,
) -> TransactionResponse:
    return transaction_service.cancel_transaction(transaction_id)
