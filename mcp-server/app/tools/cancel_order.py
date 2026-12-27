
from mcp.server.mcpserver import Context

from app.auth import backend_request


async def cancel_order(
    ctx: Context,
    order_number: str,
) -> dict:
    """
    Cancel an order if its current status allows cancellation.
    """

    return await backend_request(
        ctx,
        "POST",
        f"/api/orders/{order_number}/cancel",
    )
