
import os

import httpx
from dotenv import load_dotenv
from mcp.server.mcpserver import Context

load_dotenv()

BACKEND_API_URL = os.getenv(
    "BACKEND_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")


def get_auth_headers(ctx: Context) -> dict:
    """Extract the caller's bearer token from the MCP request."""

    headers = ctx.headers or {}
    authorization = headers.get("authorization")

    if not authorization:
        raise PermissionError(
            "Authentication required. Please provide a Bearer token."
        )

    scheme, separator, token = authorization.partition(" ")

    if (
        not separator
        or scheme.lower() != "bearer"
        or not token.strip()
    ):
        raise PermissionError(
            "Invalid authorization format. Use Bearer <token>."
        )

    return {"Authorization": f"Bearer {token.strip()}"}


async def backend_request(
    ctx: Context,
    method: str,
    path: str,
    *,
    params: dict | None = None,
    json: dict | None = None,
):
    """Send an authenticated request to the Twiggy Genie backend."""

    headers = get_auth_headers(ctx)
    url = f"{BACKEND_API_URL}/{path.lstrip('/')}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.request(
            method=method,
            url=url,
            headers=headers,
            params=params,
            json=json,
        )

    try:
        data = response.json()
    except ValueError:
        data = {"detail": response.text}

    if response.is_error:
        detail = data.get("detail", data) if isinstance(data, dict) else data
        raise RuntimeError(
            f"Backend error ({response.status_code}): {detail}"
        )

    return data
