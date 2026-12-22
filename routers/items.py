from fastapi import APIRouter, Response, status

from models.dto import ItemCreate, ItemResponse, ItemUpdate
from services import item_service

router = APIRouter(
    prefix="/items",
    tags=["Items"],
)


@router.get(
    "",
    response_model=list[ItemResponse],
    operation_id="list_items",
)
def list_items(
    quantity: int | None = None,
) -> list[ItemResponse]:
    return item_service.list_items(quantity)


@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    responses={
        404: {"description": "Item not found"},
    },
    operation_id="get_item",
)
def get_item(item_id: str) -> ItemResponse:
    return item_service.get_item(item_service.resolve_item_id(item_id))


@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"description": "Invalid item data"},
        409: {"description": "Item ID already exists"},
    },
    operation_id="create_item",
)
def create_item(item: ItemCreate) -> ItemResponse:
    return item_service.create_item(item)


@router.put(
    "/{item_id}",
    response_model=ItemResponse,
    responses={
        400: {"description": "Invalid item data"},
        404: {"description": "Item not found"},
    },
    operation_id="update_item",
)
def update_item(
    item_id: str,
    item: ItemUpdate,
) -> ItemResponse:
    return item_service.update_item(item_service.resolve_item_id(item_id), item)


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"description": "Item not found"},
    },
    operation_id="delete_item",
)
def delete_item(item_id: str) -> Response:
    item_service.delete_item(item_service.resolve_item_id(item_id))

    return Response(status_code=status.HTTP_204_NO_CONTENT)
