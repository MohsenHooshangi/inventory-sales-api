# Inventory & Sales API

A FastAPI and SQLite backend for a single shop. It tracks stock, customers and sales through 13 REST endpoints and exposes the same operations as MCP tools through FastMCP. Built as a university project and tested with Python 3.12.

**160 pytest tests** · [Run the suite](#testing) · [Setup](#installation) · [Example requests](#example-requests) · [MCP server](#mcp-server)

## What happens when a product appears twice?

Suppose five units are in stock. A sale contains two lines for the same product, each requesting three units. Checking each line separately would allow the sale. The [transaction service](services/transaction_service.py) adds the quantities first, detects that six units are needed and returns HTTP 400. All five units remain in stock and no sale is recorded.

The service uses SQLite's `BEGIN IMMEDIATE` to start a write transaction before checking stock. Sale records and stock updates commit together. Canceling a sale restores stock for products that still exist and prevents a second cancellation.

**Local use only.** The API has no authentication. Use sample data and keep the server on localhost.

## Review the implementation

| Question | Code | Test |
| --- | --- | --- |
| Can duplicate lines oversell a product? | [Quantity aggregation](services/transaction_service.py#L42) | [Insufficient stock](tests/test_transactions.py#L311) |
| What if a sale fails midway? | [SQLite transaction](services/transaction_service.py#L56) | [Rollback on failure](tests/test_transactions.py#L528) |
| Can a cancellation restore stock twice? | [Cancellation logic](services/transaction_service.py#L112) | [Repeat cancellation](tests/test_transactions.py#L437) |

## Technology Stack

- Python
- FastAPI
- SQLite
- Pydantic
- Uvicorn
- pytest
- Pyright
- Ruff
- FastMCP

## Features

- Product inventory management
- Automatic and custom product IDs
- Customer management
- Sales transaction recording
- Automatic stock management
- Transaction cancellation
- Filtering and searching
- Input validation
- Centralized error handling
- Interactive API documentation
- MCP server integration

## Project Architecture

The project follows a modular layered architecture with a clear separation of concerns.

```text
shop/
├── models/
├── services/
├── routers/
├── tests/
├── app.py
├── database.py
├── exceptions.py
├── openapi_config.py
├── mcp.py
├── check_mcp.py
├── pyproject.toml
├── requirements.txt
├── README.md
└── .gitignore
```

### Module Responsibilities

- `models/`: Data Transfer Objects (DTOs) and Data Access Objects (DAOs).
- `services/`: Business logic and application rules.
- `routers/`: REST API endpoints and HTTP request handling.
- `tests/`: Unit and integration tests.
- `database.py`: SQLite connection and database initialization.
- `exceptions.py`: Custom application exceptions.
- `openapi_config.py`: OpenAPI documentation configuration.
- `app.py`: REST API entry point.
- `mcp.py`: FastMCP server entry point.
- `check_mcp.py`: MCP client verification script.

The service layer separates business logic from HTTP request handling and database operations.

## Installation

Clone the repository and create a virtual environment with Python 3.12:

```sh
git clone https://github.com/MohsenHooshangi/inventory-sales-api.git
cd inventory-sales-api
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```sh
source .venv/bin/activate
```

Install the required dependencies:

```sh
python -m pip install -r requirements.txt
```

## Running the REST API

Start the application:

```sh
python app.py
```

The default server address is:

http://127.0.0.1:8000

### API Documentation

Swagger UI:

http://127.0.0.1:8000/docs

ReDoc:

http://127.0.0.1:8000/redoc

OpenAPI specification:

http://127.0.0.1:8000/openapi.json

## Environment Variables

The application supports the following environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| PORT | REST API server port | 8000 |
| DATABASE_PATH | SQLite database file path | shop.sqlite3 |

### Windows PowerShell Example

```powershell
$env:PORT = "8000"
$env:DATABASE_PATH = "shop.sqlite3"
python app.py
```

### Linux or macOS Example

```sh
PORT=8000 DATABASE_PATH=shop.sqlite3 python app.py
```

The database and its required tables are initialized automatically.

## API Endpoints

### Items

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /items | List all products |
| GET | /items/{item_id} | Retrieve a product |
| POST | /items | Create a product |
| PUT | /items/{item_id} | Update a product |
| DELETE | /items/{item_id} | Delete a product |

Products can be filtered by stock quantity.

### Customers

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /customers | List all customers |
| GET | /customers/{customer_id} | Retrieve a customer |
| POST | /customers | Create a customer |
| PUT | /customers/{customer_id} | Update a customer |

Customers can be filtered by name and email.

### Transactions

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /transactions | List all transactions |
| GET | /transactions/{transaction_id} | Retrieve a transaction |
| POST | /transactions | Record a sale |
| POST | /transactions/{transaction_id}/cancellation | Cancel a transaction |

Transactions can be filtered by cancellation status.

Recorded transactions cannot be edited or deleted.

## Example Requests

### Create a Product

POST /items

```json
{
    "id": 1001,
    "name": "Milk",
    "price": 500,
    "quantity": 20
}
```

The product ID is optional. If it is not provided, the application generates a unique ID automatically.

### Create a Customer

POST /customers

```json
{
    "name": "John Smith",
    "email": "john@example.com",
    "phoneNumber": "+36301234567"
}
```

### Record a Transaction

POST /transactions

```json
{
    "items": [
        {
            "itemId": 1001,
            "quantity": 3,
            "salePrice": 450
        }
    ],
    "customerId": 1
}
```

The server calculates the total amount automatically.

In this example, the total amount is 1350, and the product stock decreases from 20 to 17.

The customer ID is optional and must reference an existing customer when provided.

### Cancel a Transaction

POST /transactions/1/cancellation

No request body is required.

A successful cancellation restores the applicable product stock and marks the transaction as canceled.

The example assumes that the transaction ID is 1.

## Business Rules

- Product IDs must be unique.
- Product IDs can be generated automatically or specified manually.
- Product prices and stock quantities cannot be negative.
- Product names cannot be empty.
- A transaction must contain at least one product.
- Sale quantities must be positive.
- Sale prices cannot be negative.
- A sale cannot exceed the available stock.
- Sale prices may differ from inventory prices.
- Customer information is optional for transactions.
- Customer email addresses must be valid.
- Transaction totals are calculated by the server.
- Successful sales decrease product stock.
- Cancellation restores stock for existing sold products.
- A transaction cannot be canceled more than once.
- Recorded transactions cannot be edited or deleted.
- Historical transaction information is preserved.
- Transaction creation and cancellation are atomic database operations.
- Failed transaction operations do not leave partial database changes.

## HTTP Status Codes

| Status Code | Description |
|-------------|-------------|
| 200 OK | Successful GET or PUT request |
| 201 Created | Successful POST request |
| 204 No Content | Successful DELETE request |
| 400 Bad Request | Invalid input data |
| 404 Not Found | Requested resource does not exist |
| 409 Conflict | Conflicting operation |
| 500 Internal Server Error | Unexpected server-side error |

Unexpected server errors return a generic error message without exposing sensitive implementation details.

## Database

The application uses SQLite for persistent data storage.

The database stores:

- Products
- Customers
- Transactions
- Transaction items
- References to deleted products in historical transactions

Database transactions are used to maintain consistency during sales and cancellations.

Parameterized SQL queries are used for database operations.

## Testing

The project includes automated tests using pytest.

Run all tests from the project root:

```sh
pytest
```

Run tests with detailed output:

```sh
pytest -v
```

Run isolated unit tests:

```sh
pytest -m unit
```

Run the remaining tests:

```sh
pytest -m "not unit"
```

The test suite includes:

- DTO validation tests
- Isolated business logic unit tests
- Database integration tests
- HTTP API integration tests
- Error handling tests
- Transaction rollback tests
- Stock management tests
- OpenAPI documentation tests

Tests use temporary databases to avoid modifying application data.

## Type Checking

The project uses Python type hints and Pyright for static type checking.

Run Pyright from the project root:

```sh
pyright
```

## Code Quality

The project uses Ruff for linting and code formatting.

Check linting:

```sh
ruff check .
```

Automatically fix supported linting issues:

```sh
ruff check . --fix
```

Check code formatting:

```sh
ruff format --check .
```

Format the code:

```sh
ruff format .
```

## MCP Server

As an additional feature, the project includes a Model Context Protocol (MCP) server implemented using FastMCP.

The MCP server exposes the same 13 shop management operations as the REST API.

### Available MCP Tools

#### Items

- `list_items`
- `get_item`
- `create_item`
- `update_item`
- `delete_item`

#### Customers

- `list_customers`
- `get_customer`
- `create_customer`
- `update_customer`

#### Transactions

- `list_transactions`
- `get_transaction`
- `create_transaction`
- `cancel_transaction`

### Running the MCP Server

```sh
python mcp.py
```

The MCP server uses the STDIO transport.

It can be connected to an MCP-compatible client or tested using MCP Inspector.

The MCP implementation reuses the existing REST API, validation rules, service layer, and database logic.

### Testing the MCP Server

Run the MCP client verification script:

```sh
python check_mcp.py
```

The script uses a temporary database and verifies tool availability and basic product operations.

Alternatively, MCP Inspector can be started using Node.js and npx:

```sh
npx -y @modelcontextprotocol/inspector
```

Configure the Inspector with:

- Transport: STDIO
- Command: Python executable from the virtual environment
- Arguments: Absolute path to `mcp.py`
- Working directory: Project root
- Environment variable: `DATABASE_PATH`

Using a separate database is recommended when testing the MCP server.

## Product IDs

Use a positive integer or a non-empty string such as `barcode-abc`. Generated IDs are integers. The API rejects IDs that would produce the same URL. Transaction responses identify products with `itemId`.

## Author

[Mohsen Houshangi](https://www.linkedin.com/in/mohsen-houshangi/) · [GitHub](https://github.com/MohsenHooshangi)
