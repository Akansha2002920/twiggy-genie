
from mcp.server.mcpserver import Context

from app.auth import backend_request


async def preview_order(ctx: Context) -> dict:
    """
    Generate an order preview with item details, subtotal,
    delivery fee, total, and estimated delivery time.

    Returns a confirmation ID required to place the order.
    Does not place the order.
    """

    return await backend_request(
        ctx,
        "POST",
        "/api/orders/preview",
    )
