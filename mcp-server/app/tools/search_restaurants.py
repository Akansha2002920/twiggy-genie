
from typing import Optional

from mcp.server.mcpserver import Context

from app.auth import backend_request


async def search_restaurants(
    ctx: Context,
    city: Optional[str] = None,
    cuisine: Optional[str] = None,
    search: Optional[str] = None,
    min_rating: Optional[float] = None,
    veg_only: Optional[bool] = None,
    open_only: Optional[bool] = True,
    max_price: Optional[float] = None,
) -> dict:
    """
    Search restaurants by city, cuisine, name, rating,
    vegetarian availability, opening status, and maximum price.
    """

    params = {
        "city": city,
        "cuisine": cuisine,
        "search": search,
        "min_rating": min_rating,
        "veg_only": veg_only,
        "open_only": open_only,
        "max_price": max_price,
    }

    # Remove filters that the caller did not provide.
    params = {
        key: value
        for key, value in params.items()
        if value is not None
    }

    return await backend_request(
        ctx,
        "GET",
        "/api/restaurants/",
        params=params,
    )
