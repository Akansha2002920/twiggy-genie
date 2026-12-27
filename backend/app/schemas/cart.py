
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class AddToCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=50)


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(ge=1, le=50)


class CartItemResponse(BaseModel):
    id: str
    dish_id: str
    dish_name: str
    veg_type: str
    quantity: int
    unit_price: float
    total_price: float
    allergens: Optional[List[str]] = None


class CartResponse(BaseModel):
    cart_id: str
    restaurant_id: Optional[str] = None
    restaurant_name: Optional[str] = None
    items: List[CartItemResponse]
    item_count: int
    subtotal: float
    delivery_fee: float
    total_amount: float


class CartMessageResponse(BaseModel):
    message: str
    cart_id: Optional[str] = None
