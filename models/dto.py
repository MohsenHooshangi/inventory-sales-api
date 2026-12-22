import re
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

ItemId = Annotated[int, Field(gt=0, le=9223372036854775807, strict=True)] | Annotated[
    str, Field(min_length=1)
]


class ItemBase(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        allow_inf_nan=False,
    )

    name: str = Field(min_length=1)
    price: float = Field(ge=0)
    quantity: int = Field(ge=0, strict=True)


class ItemCreate(ItemBase):
    id: ItemId | None = None


class ItemUpdate(ItemBase):
    pass


class ItemResponse(ItemBase):
    id: ItemId


# =========================
# CUSTOMER DTOs
# =========================


class CustomerBase(BaseModel):
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    phoneNumber: str = Field(min_length=1)

    @field_validator("name", "phoneNumber")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty")

        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip()

        pattern = r"[^@\s]+@[^@\s]+\.[^@\s]+"

        if re.fullmatch(pattern, value) is None:
            raise ValueError("Invalid email address")

        return value


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    id: int


# =========================
# TRANSACTION DTOs
# =========================


class TransactionItemCreate(BaseModel):
    itemId: ItemId
    quantity: int = Field(gt=0)
    salePrice: float = Field(ge=0, allow_inf_nan=False)


class TransactionCreate(BaseModel):
    items: list[TransactionItemCreate] = Field(min_length=1)
    customerId: int | None = Field(default=None, gt=0)


class TransactionItemResponse(BaseModel):
    itemId: ItemId
    quantity: int
    salePrice: float


class TransactionResponse(BaseModel):
    id: int
    items: list[TransactionItemResponse]
    totalAmount: float
    customerId: int | None = None
    canceled: bool
