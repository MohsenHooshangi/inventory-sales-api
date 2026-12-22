import sys
from pathlib import Path


def main() -> None:
    project_root = Path(__file__).resolve().parent

    original_path = sys.path.copy()

    try:
        sys.path[:] = [
            path for path in sys.path if Path(path).resolve() != project_root
        ]

        from fastmcp import FastMCP

    finally:
        sys.path[:] = original_path

    from app import app
    from database import init_db

    init_db()

    mcp_server = FastMCP.from_fastapi(
        app=app,
        name="Shop Management MCP",
    )

    mcp_server.run()


if __name__ == "__main__":
    main()
