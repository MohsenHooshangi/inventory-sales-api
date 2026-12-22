from unittest.mock import patch

import pytest

from exceptions import NotFoundError
from models.dto import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
)
from services import customer_service

pytestmark = pytest.mark.unit


def test_create_customer_unit_success() -> None:
    data = CustomerCreate(
        name="John Smith",
        email="john@example.com",
        phoneNumber="+36301234567",
    )

    expected = CustomerResponse(
        id=1,
        name=data.name,
        email=data.email,
        phoneNumber=data.phoneNumber,
    )

    with patch.object(
        customer_service.customer_dao,
        "create_customer",
        return_value=expected,
    ) as mock_create:
        result = customer_service.create_customer(data)

        assert result == expected
        mock_create.assert_called_once_with(data)


def test_create_customer_unit_failure() -> None:
    data = CustomerCreate(
        name="John Smith",
        email="john@example.com",
        phoneNumber="+36301234567",
    )

    with (
        patch.object(
            customer_service.customer_dao,
            "create_customer",
            side_effect=RuntimeError("Database failure"),
        ),
        pytest.raises(
            RuntimeError,
            match="Database failure",
        ),
    ):
        customer_service.create_customer(data)


def test_get_customer_unit_success() -> None:
    expected = CustomerResponse(
        id=1,
        name="John Smith",
        email="john@example.com",
        phoneNumber="+36301234567",
    )

    with patch.object(
        customer_service.customer_dao,
        "get_customer",
        return_value=expected,
    ) as mock_get:
        result = customer_service.get_customer(1)

        assert result == expected
        mock_get.assert_called_once_with(1)


def test_get_customer_unit_not_found() -> None:
    with (
        patch.object(
            customer_service.customer_dao,
            "get_customer",
            return_value=None,
        ),
        pytest.raises(NotFoundError),
    ):
        customer_service.get_customer(999)


def test_update_customer_unit_success() -> None:
    data = CustomerUpdate(
        name="Updated John",
        email="updated@example.com",
        phoneNumber="+36309999999",
    )

    expected = CustomerResponse(
        id=1,
        name=data.name,
        email=data.email,
        phoneNumber=data.phoneNumber,
    )

    with patch.object(
        customer_service.customer_dao,
        "update_customer",
        return_value=expected,
    ) as mock_update:
        result = customer_service.update_customer(1, data)

        assert result == expected
        mock_update.assert_called_once_with(1, data)


def test_update_customer_unit_not_found() -> None:
    data = CustomerUpdate(
        name="John Smith",
        email="john@example.com",
        phoneNumber="+36301234567",
    )

    with (
        patch.object(
            customer_service.customer_dao,
            "update_customer",
            return_value=None,
        ),
        pytest.raises(NotFoundError),
    ):
        customer_service.update_customer(999, data)
