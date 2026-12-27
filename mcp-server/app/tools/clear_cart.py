from mcp.server.mcpserver import Context

from app.auth import backend_request


async def clear_cart(ctx: Context) -> dict:
    """
    Clear all items from the authenticated user's cart.
    """

    return await backend_request(
        ctx,
        "DELETE",
        "/api/cart/clear",
    )