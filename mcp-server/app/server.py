
from mcp.server import MCPServer
import os

from app.tools.search_restaurants import search_restaurants
from app.tools.get_menu import get_menu
from app.tools.add_to_cart import add_to_cart
from app.tools.view_cart import view_cart
from app.tools.preview_order import preview_order
from app.tools.place_order import place_order
from app.tools.track_order import track_order
from app.tools.cancel_order import cancel_order
from app.tools.clear_cart import clear_cart


mcp = MCPServer("Twiggy Genie")

mcp.tool()(search_restaurants)
mcp.tool()(get_menu)
mcp.tool()(add_to_cart)
mcp.tool()(view_cart)
mcp.tool()(preview_order)
mcp.tool()(place_order)
mcp.tool()(track_order)
mcp.tool()(cancel_order)
mcp.tool()(clear_cart)


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8001)),
    )
