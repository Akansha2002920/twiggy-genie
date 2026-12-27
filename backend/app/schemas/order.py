
from typing import List, Optional
from datetime import datetime

from pydantic import BaseModel, Field


class PreviewOrderResponse(BaseModel):
    confirmation_id: str
    expires_at: datetime
    restaurant_name: str
    items: List[dict]
    subtotal: float
    delivery_fee: float
    total_amount: float
    estimated_delivery_minutes: int
    requires_confirmation: bool
    message: str


class PlaceOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=10)

class HighValueConfirmationRequest(BaseModel):
    confirmation_id: str = Field(min_length=10)
    confirmed: bool


class OrderItemResponse(BaseModel):
    dish_name: str
    quantity: int
    unit_price: float
    total_price: float


class OrderResponse(BaseModel):
    order_id: str
    order_number: str
    restaurant_name: str
    status: str
    items: List[OrderItemResponse]
    subtotal: float
    delivery_fee: float
    total_amount: float
    delivery_address: str
    estimated_delivery_minutes: Optional[int] = None
    created_at: datetime


class OrderTrackingResponse(BaseModel):
    order_number: str
    status: str
    restaurant_name: str
    estimated_delivery_minutes: Optional[int] = None
    tracking_lat: Optional[float] = None
    tracking_lng: Optional[float] = None
    updated_at: datetime


class CancelOrderResponse(BaseModel):
    message: str
    order_number: str
    status: str
