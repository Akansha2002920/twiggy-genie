
from mcp.server.mcpserver import Context

from app.auth import backend_request


async def view_cart(ctx: Context) -> dict:
    """
    View the authenticated user's current shopping cart,
    including restaurant, dishes, quantities, and total.
    """

    return await backend_request(
        ctx,
        "GET",
        "/api/cart/",
    )
