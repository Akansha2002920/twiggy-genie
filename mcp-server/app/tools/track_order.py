
from mcp.server.mcpserver import Context

from app.auth import backend_request


async def track_order(
    ctx: Context,
    order_number: str,
) -> dict:
    """
    Track an order's current status, estimated delivery time,
    and simulated delivery location.
    """

    return await backend_request(
        ctx,
        "GET",
        f"/api/orders/{order_number}/track",
    )
