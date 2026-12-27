
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Restaurant, Dish

router = APIRouter(
    prefix="/api/restaurants",
    tags=["Restaurants"]
)


@router.get("/")
def get_restaurants(
    city: Optional[str] = Query(default=None),
    cuisine: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    min_rating: Optional[float] = Query(default=None, ge=0, le=5),
    veg_only: bool = Query(default=False),
    open_only: bool = Query(default=False),
    max_price: Optional[float] = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    query = db.query(Restaurant)

    if city:
        query = query.filter(
            Restaurant.city.ilike(f"%{city.strip()}%")
        )

    if cuisine:
        query = query.filter(
            Restaurant.cuisine.ilike(f"%{cuisine.strip()}%")
        )

    if search:
        query = query.filter(
            Restaurant.name.ilike(f"%{search.strip()}%")
        )

    if min_rating is not None:
        query = query.filter(
            Restaurant.rating >= min_rating
        )

    if open_only:
        query = query.filter(
            Restaurant.is_open.is_(True)
        )

    if max_price is not None:
        query = query.filter(
            Restaurant.dishes.any(Dish.price <= max_price)
        )

    if veg_only:
        query = query.filter(
            Restaurant.dishes.any(
                Dish.veg_type == "veg"
            )
        )

    restaurants = query.order_by(
        Restaurant.rating.desc()
    ).all()

    return {
        "total": len(restaurants),
        "restaurants": [
            {
                "id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "cuisine": restaurant.cuisine,
                "description": restaurant.description,
                "rating": restaurant.rating,
                "is_open": restaurant.is_open,
                "price_band": restaurant.price_band,
            }
            for restaurant in restaurants
        ],
    }


@router.get("/{restaurant_id}")
def get_restaurant(
    restaurant_id: str,
    db: Session = Depends(get_db),
):
    restaurant = (
        db.query(Restaurant)
        .filter(Restaurant.id == restaurant_id)
        .first()
    )

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return {
        "id": restaurant.id,
        "name": restaurant.name,
        "city": restaurant.city,
        "cuisine": restaurant.cuisine,
        "description": restaurant.description,
        "rating": restaurant.rating,
        "is_open": restaurant.is_open,
        "price_band": restaurant.price_band,
        "open_hours": restaurant.open_hours,
    }


@router.get("/{restaurant_id}/menu")
def get_restaurant_menu(
    restaurant_id: str,
    veg_type: Optional[str] = Query(default=None),
    jain_friendly: Optional[bool] = Query(default=None),
    max_price: Optional[float] = Query(default=None, gt=0),
    search: Optional[str] = Query(default=None),
    exclude_allergens: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    restaurant = (
        db.query(Restaurant)
        .filter(Restaurant.id == restaurant_id)
        .first()
    )

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    query = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    )

    if veg_type:
        query = query.filter(
            Dish.veg_type.ilike(veg_type.strip())
        )

    if jain_friendly is not None:
        query = query.filter(
            Dish.jain_friendly.is_(jain_friendly)
        )

    if max_price is not None:
        query = query.filter(
            Dish.price <= max_price
        )

    if search:
        query = query.filter(
            Dish.name.ilike(f"%{search.strip()}%")
        )

    dishes = query.order_by(Dish.name.asc()).all()

    excluded = [
        item.strip().lower()
        for item in (exclude_allergens or "").split(",")
        if item.strip()
    ]

    filtered_dishes = []

    for dish in dishes:
        allergen_data = (dish.allergens or "").strip().lower()

        if not allergen_data:
            allergen_status = "UNVERIFIED"

        elif any(item in allergen_data for item in excluded):
            continue

        else:
            allergen_status = "NO_LISTED_EXCLUDED_ALLERGENS"

        filtered_dishes.append({
            "id": dish.id,
            "name": dish.name,
            "veg_type": dish.veg_type,
            "jain_friendly": dish.jain_friendly,
            "spice_level": dish.spice_level,
            "allergens": dish.allergens,
            "allergen_status": allergen_status,
            "price": dish.price,
            "prep_minutes": dish.prep_minutes,
            "rating": dish.rating,
        })

    return {
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        "city": restaurant.city,
        "total_dishes": len(filtered_dishes),
        "menu": filtered_dishes,
    }
