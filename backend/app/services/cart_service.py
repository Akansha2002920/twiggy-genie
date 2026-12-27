
from decimal import Decimal

from sqlalchemy.orm import Session, joinedload

from app.models import Cart, CartItem, Dish, Restaurant
from app.services.guardrails import validate_dish_for_user, parse_allergens


def get_or_create_cart(db: Session, user):
    cart = (
        db.query(Cart)
        .filter(
            Cart.user_id == user.id,
            Cart.is_active.is_(True),
        )
        .first()
    )

    if not cart:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    return cart


def add_item_to_cart(
    db: Session,
    user,
    dish_id: str,
    quantity: int = 1,
):
    if quantity < 1 or quantity > 50:
        raise ValueError("Quantity must be between 1 and 50.")

    dish = (
        db.query(Dish)
        .filter(Dish.id == dish_id)
        .first()
    )

    if not dish:
        raise ValueError("Dish not found.")

    restaurant = (
        db.query(Restaurant)
        .filter(Restaurant.id == dish.restaurant_id)
        .first()
    )

    if not restaurant:
        raise ValueError("Restaurant not found.")

    if not restaurant.is_open:
        raise ValueError("This restaurant is currently closed.")

    validate_dish_for_user(user, dish)

    cart = get_or_create_cart(db, user)

    if cart.restaurant_id and cart.restaurant_id != restaurant.id:
        raise ValueError(
            "Your cart already contains items from another restaurant. "
            "Clear your cart before choosing another restaurant."
        )

    existing_item = (
        db.query(CartItem)
        .filter(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish.id,
        )
        .first()
    )

    current_quantity = existing_item.quantity if existing_item else 0

    if current_quantity + quantity > 50:
        raise ValueError("Maximum quantity per dish is 50.")

    if existing_item:
        existing_item.quantity += quantity
    else:
        cart.items.append(
            CartItem(
                dish_id=dish.id,
                quantity=quantity,
                unit_price=Decimal(str(dish.price)),
            )
        )

    cart.restaurant_id = restaurant.id

    db.commit()
    db.refresh(cart)

    return get_cart_details(db, user)


def get_cart_details(db: Session, user):
    cart = (
        db.query(Cart)
        .options(
            joinedload(Cart.items).joinedload(CartItem.dish),
            joinedload(Cart.items),
        )
        .filter(
            Cart.user_id == user.id,
            Cart.is_active.is_(True),
        )
        .first()
    )

    if not cart:
        return {
            "cart_id": None,
            "restaurant_id": None,
            "restaurant_name": None,
            "items": [],
            "item_count": 0,
            "subtotal": 0.0,
            "delivery_fee": 0.0,
            "total_amount": 0.0,
        }

    restaurant = (
        db.query(Restaurant)
        .filter(Restaurant.id == cart.restaurant_id)
        .first()
    ) if cart.restaurant_id else None

    items = []
    subtotal = Decimal("0.00")
    item_count = 0

    for cart_item in cart.items:
        dish = cart_item.dish

        if not dish:
            continue

        unit_price = Decimal(str(cart_item.unit_price))
        total_price = unit_price * cart_item.quantity

        subtotal += total_price
        item_count += cart_item.quantity

        items.append({
            "id": cart_item.id,
            "dish_id": dish.id,
            "dish_name": dish.name,
            "veg_type": dish.veg_type,
            "quantity": cart_item.quantity,
            "unit_price": float(unit_price),
            "total_price": float(total_price),
            "allergens": parse_allergens(dish.allergens),
        })

    delivery_fee = Decimal("0.00")

    return {
        "cart_id": cart.id,
        "restaurant_id": cart.restaurant_id,
        "restaurant_name": restaurant.name if restaurant else None,
        "items": items,
        "item_count": item_count,
        "subtotal": float(subtotal),
        "delivery_fee": float(delivery_fee),
        "total_amount": float(subtotal + delivery_fee),
    }


def update_cart_item(
    db: Session,
    user,
    item_id: str,
    quantity: int,
):
    if quantity < 1 or quantity > 50:
        raise ValueError("Quantity must be between 1 and 50.")

    cart = (
        db.query(Cart)
        .filter(
            Cart.user_id == user.id,
            Cart.is_active.is_(True),
        )
        .first()
    )

    if not cart:
        raise ValueError("Active cart not found.")

    item = (
        db.query(CartItem)
        .filter(
            CartItem.id == item_id,
            CartItem.cart_id == cart.id,
        )
        .first()
    )

    if not item:
        raise ValueError("Cart item not found.")

    validate_dish_for_user(user, item.dish)

    item.quantity = quantity

    db.commit()

    return get_cart_details(db, user)


def remove_cart_item(
    db: Session,
    user,
    item_id: str,
):
    cart = (
        db.query(Cart)
        .filter(
            Cart.user_id == user.id,
            Cart.is_active.is_(True),
        )
        .first()
    )

    if not cart:
        raise ValueError("Active cart not found.")

    item = (
        db.query(CartItem)
        .filter(
            CartItem.id == item_id,
            CartItem.cart_id == cart.id,
        )
        .first()
    )

    if not item:
        raise ValueError("Cart item not found.")

    db.delete(item)
    db.flush()

    remaining_items = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id)
        .count()
    )

    if remaining_items == 0:
        cart.restaurant_id = None

    db.commit()

    return get_cart_details(db, user)


def clear_cart(db: Session, user):
    cart = (
        db.query(Cart)
        .filter(
            Cart.user_id == user.id,
            Cart.is_active.is_(True),
        )
        .first()
    )

    if not cart:
        return get_cart_details(db, user)

    cart.items.clear()
    cart.restaurant_id = None

    db.commit()

    return get_cart_details(db, user)
