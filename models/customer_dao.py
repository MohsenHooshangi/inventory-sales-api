import sqlite3
from contextlib import closing

from database import get_connection
from models.dto import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
)


def row_to_customer(row: sqlite3.Row) -> CustomerResponse:
    return CustomerResponse(
        id=row["id"],
        name=row["name"],
        email=row["email"],
        phoneNumber=row["phone_number"],
    )


def create_customer(data: CustomerCreate) -> CustomerResponse:
    with closing(get_connection()) as conn, conn:
        cursor = conn.execute(
            """
                INSERT INTO customers (name, email, phone_number)
                VALUES (?, ?, ?)
                """,
            (data.name, data.email, data.phoneNumber),
        )

        customer_id = cursor.lastrowid

        if customer_id is None:
            raise RuntimeError("Failed to create customer")

        return CustomerResponse(
            id=customer_id,
            name=data.name,
            email=data.email,
            phoneNumber=data.phoneNumber,
        )


def get_customer(customer_id: int) -> CustomerResponse | None:
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT * FROM customers WHERE id = ?",
            (customer_id,),
        ).fetchone()

        if row is None:
            return None

        return row_to_customer(row)


def list_customers(
    name: str | None = None,
    email: str | None = None,
) -> list[CustomerResponse]:
    query = "SELECT * FROM customers WHERE 1 = 1"
    params: list[str] = []

    if name is not None:
        query += " AND name LIKE ?"
        params.append(f"%{name}%")

    if email is not None:
        query += " AND email LIKE ?"
        params.append(f"%{email}%")

    query += " ORDER BY id"

    with closing(get_connection()) as conn:
        rows = conn.execute(query, params).fetchall()

        return [row_to_customer(row) for row in rows]


def update_customer(
    customer_id: int,
    data: CustomerUpdate,
) -> CustomerResponse | None:
    with closing(get_connection()) as conn, conn:
        cursor = conn.execute(
            """
                UPDATE customers
                SET name = ?, email = ?, phone_number = ?
                WHERE id = ?
                """,
            (
                data.name,
                data.email,
                data.phoneNumber,
                customer_id,
            ),
        )

        if cursor.rowcount == 0:
            return None

        return CustomerResponse(
            id=customer_id,
            name=data.name,
            email=data.email,
            phoneNumber=data.phoneNumber,
        )
