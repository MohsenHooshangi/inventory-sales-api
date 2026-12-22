from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi


def configure_openapi(app: FastAPI) -> None:
    def custom_openapi() -> dict[str, Any]:
        if app.openapi_schema is not None:
            return app.openapi_schema

        schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )

        for path in schema.get("paths", {}).values():
            for method, operation in path.items():
                if method not in {
                    "get",
                    "post",
                    "put",
                    "delete",
                    "patch",
                }:
                    continue

                responses = operation.setdefault("responses", {})

                if "422" in responses:
                    responses.pop("422")

                    responses.setdefault(
                        "400",
                        {"description": "Bad Request"},
                    )

                responses.setdefault(
                    "500",
                    {"description": "Internal Server Error"},
                )

        app.openapi_schema = schema

        return schema

    app.openapi = custom_openapi
