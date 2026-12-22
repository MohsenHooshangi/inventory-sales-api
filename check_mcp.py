import asyncio
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECT_ROOT = Path(__file__).resolve().parent


def main() -> None:
    original_path = sys.path.copy()

    try:
        sys.path[:] = [
            path for path in sys.path if Path(path).resolve() != PROJECT_ROOT
        ]

        from fastmcp import Client
        from fastmcp.client.transports import StdioTransport

    finally:
        sys.path[:] = original_path

    async def check() -> None:
        with TemporaryDirectory() as temp_dir:
            database_path = Path(temp_dir) / "mcp_test.sqlite3"

            transport = StdioTransport(
                command=sys.executable,
                args=[str(PROJECT_ROOT / "mcp.py")],
                cwd=str(PROJECT_ROOT),
                env={
                    "DATABASE_PATH": str(database_path),
                },
                keep_alive=False,
            )

            async with Client(transport) as client:
                tools = await client.list_tools()

                print("\nAvailable MCP tools:\n")

                for tool in tools:
                    print(tool.name)

                    print(
                        json.dumps(
                            tool.model_dump(by_alias=True),
                            indent=2,
                        )
                    )

                print(f"\nTotal tools: {len(tools)}")

                expected_tools = {
                    "list_items",
                    "get_item",
                    "create_item",
                    "update_item",
                    "delete_item",
                    "list_customers",
                    "get_customer",
                    "create_customer",
                    "update_customer",
                    "list_transactions",
                    "get_transaction",
                    "create_transaction",
                    "cancel_transaction",
                }

                actual_tools = {tool.name for tool in tools}

                missing = expected_tools - actual_tools

                assert not missing, f"Missing tools: {missing}"

                print("\nAll required tools are available.")

                result = await client.call_tool(
                    "list_items",
                    {},
                )

                print("\nList items result:")
                print(result)

                created = await client.call_tool(
                    "create_item",
                    {
                        "id": 1001,
                        "name": "Milk",
                        "price": 500,
                        "quantity": 20,
                    },
                )

                print("\nCreated item:")
                print(created)

                item = await client.call_tool(
                    "get_item",
                    {"item_id": 1001},
                )

                print("\nRetrieved item:")
                print(item)

    asyncio.run(check())


if __name__ == "__main__":
    main()
