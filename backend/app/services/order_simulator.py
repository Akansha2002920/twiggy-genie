import time
from datetime import datetime

from app.database import SessionLocal
from app.models import Order, Restaurant, User


STATUS_TRANSITIONS = {
    "PLACED": ("ACCEPTED", 300),
    "ACCEPTED": ("PREPARING", 15),
    "PREPARING": ("OUT_FOR_DELIVERY", 20),
    "OUT_FOR_DELIVERY": ("DELIVERED", 20),
}


def advance_due_orders():
    db = SessionLocal()

    try:
        now = datetime.utcnow()

        active_orders = (
            db.query(Order)
            .filter(Order.status.in_(STATUS_TRANSITIONS.keys()))
            .all()
        )

        for order in active_orders:
            next_status, wait_seconds = STATUS_TRANSITIONS[order.status]

            elapsed_seconds = (
                now - order.updated_at
            ).total_seconds()

            if order.status == "OUT_FOR_DELIVERY":
                restaurant = (
                    db.query(Restaurant)
                    .filter(Restaurant.id == order.restaurant_id)
                    .first()
                )

                user = (
                    db.query(User)
                    .filter(User.id == order.user_id)
                    .first()
                )

                if (
                    restaurant
                    and user
                    and restaurant.lat is not None
                    and restaurant.lng is not None
                    and user.latitude is not None
                    and user.longitude is not None
                ):
                    progress = min(
                        elapsed_seconds / wait_seconds,
                        1.0,
                    )

                    order.tracking_lat = (
                        restaurant.lat
                        + (user.latitude - restaurant.lat) * progress
                    )

                    order.tracking_lng = (
                        restaurant.lng
                        + (user.longitude - restaurant.lng) * progress
                    )

            if elapsed_seconds < wait_seconds:
                continue

            order.status = next_status
            order.updated_at = now

            if next_status == "OUT_FOR_DELIVERY":
                restaurant = (
                    db.query(Restaurant)
                    .filter(Restaurant.id == order.restaurant_id)
                    .first()
                )

                if restaurant:
                    order.tracking_lat = restaurant.lat
                    order.tracking_lng = restaurant.lng

            elif next_status == "DELIVERED":
                order.estimated_delivery_minutes = 0

        db.commit()

    except Exception as error:
        db.rollback()
        raise error

    finally:
        db.close()


def run_order_simulator():
    while True:
        try:
            advance_due_orders()
        except Exception as error:
            print(f"Order simulator error: {error}")

        time.sleep(5)