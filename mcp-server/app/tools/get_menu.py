
from typing import Optional

from mcp.server.mcpserver import Context

from app.auth import backend_request


async def get_menu(
    ctx: Context,
    restaurant_id: str,
    veg_type: Optional[str] = None,
    jain_friendly: Optional[bool] = None,
    max_price: Optional[float] = None,
    search: Optional[str] = None,
    exclude_allergens: Optional[str] = None,
) -> dict:
    """
    Retrieve a restaurant's menu.

    Supports vegetarian type, Jain-friendly, maximum price,
    and dish-name filters.
    """

    params = {
        "veg_type": veg_type,
        "jain_friendly": jain_friendly,
        "max_price": max_price,
        "search": search,
        "exclude_allergens": exclude_allergens,
    }

    params = {
        key: value
        for key, value in params.items()
        if value is not None
    }

    return await backend_request(
        ctx,
        "GET",
        f"/api/restaurants/{restaurant_id}/menu",
        params=params,
    )
