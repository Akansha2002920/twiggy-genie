
import hashlib
import json
import uuid

from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session, joinedload
from math import radians, sin, cos, sqrt, atan2

from app.models import (
    Cart,
    CartItem,
    Dish,
    Restaurant,
    Order,
    OrderItem,
    OrderConfirmation,
)


def calculate_cart_snapshot(cart):
    """
    Generate a stable hash of the current cart.
    Any change in quantity, dish, or price changes the hash.
    """
    snapshot = {
        "cart_id": cart.id,
        "restaurant_id": cart.restaurant_id,
        "items": sorted([
            {
                "dish_id": item.dish_id,
                "quantity": item.quantity,
                "unit_price": str(item.unit_price),
            }
            for item in cart.items
        ], key=lambda item: item["dish_id"]),
    }

    serialized = json.dumps(snapshot, sort_keys=True)

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()



def calculate_distance_km(lat1, lng1, lat2, lng2):
    """Calculate straight-line distance using the Haversine formula."""

    earth_radius_km = 6371.0

    lat1, lng1, lat2, lng2 = map(
        radians,
        [lat1, lng1, lat2, lng2]
    )

    delta_lat = lat2 - lat1
    delta_lng = lng2 - lng1

    a = (
        sin(delta_lat / 2) ** 2
        + cos(lat1)
        * cos(lat2)
        * sin(delta_lng / 2) ** 2
    )

    return 2 * earth_radius_km * atan2(
        sqrt(a),
        sqrt(1 - a)
    )


def calculate_delivery_eta(cart, user, restaurant):
    """
    Estimate delivery time using food preparation time
    and geographic distance.
    """

    preparation_minutes = max(
        (
            item.dish.prep_minutes or 0
            for item in cart.items
        ),
        default=0
    )

    # Until delivery coordinates are available,
    # use a provisional 5 km distance.
    estimated_distance_km = 5.0

    average_speed_kmph = 20.0

    if (
        getattr(user, "latitude", None) is not None
        and getattr(user, "longitude", None) is not None
        and restaurant.lat is not None
        and restaurant.lng is not None
    ):
        estimated_distance_km = calculate_distance_km(
            restaurant.lat,
            restaurant.lng,
            user.latitude,
            user.longitude,
        )

    travel_minutes = (
        estimated_distance_km / average_speed_kmph
    ) * 60

    return max(
        15,
        int(preparation_minutes + travel_minutes + 5)
    )



def get_active_cart(db, user):
    cart = (
        db.query(Cart)
        .options(
            joinedload(Cart.items).joinedload(CartItem.dish)
        )
        .filter(
            Cart.user_id == user.id,
            Cart.is_active.is_(True),
        )
        .first()
    )

    if not cart or not cart.items:
        raise ValueError("Your cart is empty.")

    restaurant = (
        db.query(Restaurant)
        .filter(Restaurant.id == cart.restaurant_id)
        .first()
    )

    if not restaurant:
        raise ValueError("Restaurant not found.")

    if not restaurant.is_open:
        raise ValueError(
            "This restaurant is currently closed "
            "and cannot accept orders."
        )

    return cart, restaurant


def preview_order(db: Session, user):
    """
    Create a preview and a short-lived confirmation ID.
    The order is NOT placed here.
    """
    cart, restaurant = get_active_cart(db, user)

    subtotal = sum(
        (
            Decimal(str(item.unit_price)) * item.quantity
            for item in cart.items
        ),
        Decimal("0.00"),
    )

    delivery_fee = Decimal("0.00")
    total_amount = subtotal + delivery_fee

    eta = calculate_delivery_eta(cart, user, restaurant)

    snapshot_hash = calculate_cart_snapshot(cart)

    confirmation = OrderConfirmation(
        id=str(uuid.uuid4()),
        user_id=user.id,
        cart_id=cart.id,
        cart_snapshot_hash=snapshot_hash,
        total_amount=total_amount,
        expires_at=datetime.utcnow() + timedelta(minutes=10),
    )

    db.add(confirmation)
    db.commit()
    db.refresh(confirmation)

    items = []

    for item in cart.items:
        items.append({
            "dish_id": item.dish.id,
            "dish_name": item.dish.name,
            "quantity": item.quantity,
            "unit_price": float(item.unit_price),
            "total_price": float(
                Decimal(str(item.unit_price)) * item.quantity
            ),
        })

    return {
        "confirmation_id": confirmation.id,
        "expires_at": confirmation.expires_at,
        "restaurant_name": restaurant.name,
        "items": items,
        "subtotal": float(subtotal),
        "delivery_fee": float(delivery_fee),
        "total_amount": float(total_amount),
        "estimated_delivery_minutes": eta,
        "requires_confirmation": True,
        "message": (
            "Please review your order and explicitly confirm "
            "before placing it."
        ),
    }


def confirm_high_value_order(db: Session, user, confirmation_id: str):
    """
    Explicitly approve an order above ₹2,000.
    The confirmation must belong to the user and match the current cart.
    """

    confirmation = (
        db.query(OrderConfirmation)
        .filter(
            OrderConfirmation.id == confirmation_id,
            OrderConfirmation.user_id == user.id,
        )
        .first()
    )

    if not confirmation:
        raise ValueError("Invalid order confirmation ID.")

    if confirmation.used_at is not None:
        raise ValueError("This confirmation has already been used.")

    if confirmation.expires_at <= datetime.utcnow():
        raise ValueError(
            "Order confirmation has expired. Preview your order again."
        )

    cart, restaurant = get_active_cart(db, user)

    if cart.id != confirmation.cart_id:
        raise ValueError("Your cart has changed. Preview your order again.")

    if calculate_cart_snapshot(cart) != confirmation.cart_snapshot_hash:
        raise ValueError(
            "Your cart contents have changed. Preview your order again."
        )

    subtotal = sum(
        (
            Decimal(str(item.unit_price)) * item.quantity
            for item in cart.items
        ),
        Decimal("0.00"),
    )

    total_amount = subtotal + Decimal("0.00")

    if total_amount != Decimal(str(confirmation.total_amount)):
        raise ValueError("The order total has changed. Preview again.")

    if total_amount <= Decimal("2000.00"):
        raise ValueError(
            "Separate high-value confirmation is not required for this order."
        )

    confirmation.high_value_confirmed = True

    db.commit()
    db.refresh(confirmation)

    return {
        "confirmation_id": confirmation.id,
        "high_value_confirmed": True,
        "total_amount": float(total_amount),
        "message": "High-value order amount explicitly confirmed.",
    }



def place_order(
    db: Session,
    user,
    confirmation_id: str,
):
    """
    Place an order only after validating a genuine preview.
    """

    confirmation = (
        db.query(OrderConfirmation)
        .filter(
            OrderConfirmation.id == confirmation_id,
            OrderConfirmation.user_id == user.id,
        )
        .with_for_update()
        .first()
    )

    if not confirmation:
        raise ValueError(
            "Invalid order confirmation ID."
        )

    if confirmation.used_at is not None:
        raise ValueError(
            "This confirmation has already been used."
        )

    if confirmation.expires_at <= datetime.utcnow():
        raise ValueError(
            "Order confirmation has expired. Preview your order again."
        )

    cart, restaurant = get_active_cart(db, user)

    if cart.id != confirmation.cart_id:
        raise ValueError(
            "Your cart has changed. Preview your order again."
        )

    current_snapshot = calculate_cart_snapshot(cart)

    if current_snapshot != confirmation.cart_snapshot_hash:
        raise ValueError(
            "Your cart contents have changed. "
            "Preview your order again."
        )

    subtotal = sum(
        (
            Decimal(str(item.unit_price)) * item.quantity
            for item in cart.items
        ),
        Decimal("0.00"),
    )

    delivery_fee = Decimal("0.00")
    total_amount = subtotal + delivery_fee

    if total_amount != Decimal(str(confirmation.total_amount)):
        raise ValueError(
            "The order total has changed. Preview again."
        )
    if (
        total_amount > Decimal("2000.00")
        and not confirmation.high_value_confirmed
    ):
        raise ValueError(
            "Your order exceeds ₹2,000. "
            "Please explicitly confirm the amount before ordering."
        )

    if not user.address:
        raise ValueError(
            "Please add a delivery address to your profile."
        )

    eta = calculate_delivery_eta(cart, user, restaurant)

    order_number = (
        "TWG-" + uuid.uuid4().hex[:10].upper()
    )

    order = Order(
        id=str(uuid.uuid4()),
        order_number=order_number,
        user_id=user.id,
        restaurant_id=restaurant.id,
        status="PLACED",
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        total_amount=total_amount,
        delivery_address=user.address,
        estimated_delivery_minutes=eta,
    )

    db.add(order)
    db.flush()

    order_items = []

    for cart_item in cart.items:
        order_items.append(
            OrderItem(
                order_id=order.id,
                dish_id=cart_item.dish_id,
                dish_name=cart_item.dish.name,
                quantity=cart_item.quantity,
                unit_price=cart_item.unit_price,
            )
        )

    db.add_all(order_items)

    confirmation.used_at = datetime.utcnow()

    cart.items.clear()
    cart.restaurant_id = None

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "order_number": order.order_number,
        "restaurant_name": restaurant.name,
        "status": order.status,
        "items": [
            {
                "dish_name": item.dish_name,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price),
                "total_price": float(
                    Decimal(str(item.unit_price)) * item.quantity
                ),
            }
            for item in order.items
        ],
        "subtotal": float(order.subtotal),
        "delivery_fee": float(order.delivery_fee),
        "total_amount": float(order.total_amount),
        "delivery_address": order.delivery_address,
        "estimated_delivery_minutes": order.estimated_delivery_minutes,
        "created_at": order.created_at,
    }


def get_user_orders(db: Session, user):
    orders = (
        db.query(Order)
        .options(joinedload(Order.restaurant))
        .filter(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
        .all()
    )

    return [
        {
            "order_id": order.id,
            "order_number": order.order_number,
            "restaurant_name": order.restaurant.name,
            "status": order.status,
            "total_amount": float(order.total_amount),
            "created_at": order.created_at,
        }
        for order in orders
    ]


def track_order(db: Session, user, order_number: str):
    order = (
        db.query(Order)
        .options(joinedload(Order.restaurant))
        .filter(
            Order.order_number == order_number,
            Order.user_id == user.id,
        )
        .first()
    )

    if not order:
        raise ValueError("Order not found.")

    return {
        "order_number": order.order_number,
        "status": order.status,
        "restaurant_name": order.restaurant.name,
        "estimated_delivery_minutes": order.estimated_delivery_minutes,
        "tracking_lat": (
            float(order.tracking_lat)
            if order.tracking_lat is not None else None
        ),
        "tracking_lng": (
            float(order.tracking_lng)
            if order.tracking_lng is not None else None
        ),
        "updated_at": order.updated_at,
    }


def cancel_order(db: Session, user, order_number: str):
    order = (
        db.query(Order)
        .filter(
            Order.order_number == order_number,
            Order.user_id == user.id,
        )
        .first()
    )

    if not order:
        raise ValueError("Order not found.")

    if order.status not in ["PLACED", "ACCEPTED"]:
        raise ValueError(
            "This order can no longer be cancelled."
        )

    order.status = "CANCELLED"
    order.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(order)

    return {
        "message": "Order cancelled successfully.",
        "order_number": order.order_number,
        "status": order.status,
    }



   