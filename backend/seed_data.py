
import sys
from pathlib import Path

import pandas as pd

# Locate the backend folder and make its Python modules accessible.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"

sys.path.insert(0, str(BACKEND_DIR))

from app.database import Base, engine, SessionLocal
from app.models import Restaurant, Dish


DATA_DIR = Path(__file__).resolve().parent / "data"

RESTAURANTS_FILE = DATA_DIR / "restaurants.csv"
DISHES_FILE = DATA_DIR / "dishes.csv"


def clean_value(value):
    """Convert pandas missing values into Python None."""
    if pd.isna(value):
        return None
    return value


def parse_boolean(value):
    """Safely convert CSV boolean values."""
    if isinstance(value, bool):
        return value

    if value is None or pd.isna(value):
        return False

    return str(value).strip().lower() in {
        "true", "1", "yes", "y"
    }


def seed_restaurants(db):
    print("\nImporting restaurants...")

    if not RESTAURANTS_FILE.exists():
        raise FileNotFoundError(
            f"Could not find {RESTAURANTS_FILE}"
        )

    df = pd.read_csv(RESTAURANTS_FILE)

    required_columns = {
        "id", "name", "city", "cuisine", "description",
        "lat", "lng", "rating", "open_hours",
        "is_open", "price_band"
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing restaurant columns: {missing}"
        )

    count = 0

    for _, row in df.iterrows():
        restaurant = Restaurant(
            id=str(row["id"]).strip(),
            name=str(row["name"]).strip(),
            city=str(row["city"]).strip(),
            cuisine=str(row["cuisine"]).strip(),
            description=clean_value(row["description"]),
            lat=clean_value(row["lat"]),
            lng=clean_value(row["lng"]),
            rating=clean_value(row["rating"]),
            open_hours=clean_value(row["open_hours"]),
            is_open=parse_boolean(row["is_open"]),
            price_band=clean_value(row["price_band"]),
        )

        db.merge(restaurant)
        count += 1

    db.commit()
    print(f"Successfully imported {count} restaurants.")


def seed_dishes(db):
    print("\nImporting dishes...")

    if not DISHES_FILE.exists():
        raise FileNotFoundError(
            f"Could not find {DISHES_FILE}"
        )

    df = pd.read_csv(DISHES_FILE)

    required_columns = {
        "id", "restaurant_id", "name", "veg_type",
        "jain_friendly", "spice_level", "allergens",
        "price", "prep_minutes", "rating"
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing dish columns: {missing}"
        )

    count = 0

    for _, row in df.iterrows():
        dish = Dish(
            id=str(row["id"]).strip(),
            restaurant_id=str(row["restaurant_id"]).strip(),
            name=str(row["name"]).strip(),
            veg_type=str(row["veg_type"]).strip(),
            jain_friendly=parse_boolean(row["jain_friendly"]),
            spice_level=clean_value(row["spice_level"]),
            allergens=clean_value(row["allergens"]),
            price=float(row["price"]),
            prep_minutes=int(row["prep_minutes"]),
            rating=clean_value(row["rating"]),
        )

        db.merge(dish)
        count += 1

    db.commit()
    print(f"Successfully imported {count} dishes.")


def verify_database(db):
    restaurant_count = db.query(Restaurant).count()
    dish_count = db.query(Dish).count()

    print("\n========== DATABASE VERIFICATION ==========")
    print(f"Restaurants in database: {restaurant_count}")
    print(f"Dishes in database:      {dish_count}")
    print("===========================================")

    if restaurant_count != 120:
        print("WARNING: Expected 120 restaurants.")

    if dish_count != 3000:
        print("WARNING: Expected 3000 dishes.")



def verify_relationships(db):
    print("\n========== RELATIONSHIP CHECK ==========")

    restaurant = (
        db.query(Restaurant)
        .filter(Restaurant.id == "R001")
        .first()
    )

    if restaurant:
        print(f"Restaurant: {restaurant.name}")
        print(f"City: {restaurant.city}")
        print(f"Number of dishes: {len(restaurant.dishes)}")
    else:
        print("Restaurant R001 not found.")

    print("========================================")



def main():
    print("Starting Twiggy Genie database seeding...")

    # Create tables if they do not already exist.
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        seed_restaurants(db)
        seed_dishes(db)
        verify_database(db)
        verify_relationships(db)

        print("\nDatabase seeding completed!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()

