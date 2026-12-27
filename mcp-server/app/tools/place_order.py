
from mcp.server.mcpserver import Context

from app.auth import backend_request


async def place_order(
    ctx: Context,
    confirmation_id: str,
    confirmed_high_value: bool = False,
) -> dict:
    """
    Place an order using a valid, unexpired preview confirmation ID.

    For orders above ₹2,000, set confirmed_high_value=True only
    after the user explicitly approves the displayed total.
    """

    if confirmed_high_value:
        await backend_request(
            ctx,
            "POST",
            "/api/orders/confirm-high-value",
            json={
                "confirmation_id": confirmation_id,
                "confirmed": True,
            },
        )

    return await backend_request(
        ctx,
        "POST",
        "/api/orders/place",
        json={
            "confirmation_id": confirmation_id,
        },
    )
