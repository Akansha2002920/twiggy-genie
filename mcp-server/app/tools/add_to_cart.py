
from mcp.server.mcpserver import Context

from app.auth import backend_request


async def add_to_cart(
    ctx: Context,
    dish_id: str,
    quantity: int = 1,
) -> dict:
    """
    Add a dish to the authenticated user's cart.

    The backend enforces restaurant availability, dietary
    preferences, allergen restrictions, and quantity limits.
    """

    if quantity < 1 or quantity > 50:
        raise ValueError("Quantity must be between 1 and 50.")

    return await backend_request(
        ctx,
        "POST",
        "/api/cart/items",
        json={
            "dish_id": dish_id,
            "quantity": quantity,
        },
    )
