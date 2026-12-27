
from sqlalchemy import inspect, text

from app.database import engine


def migrate_user_coordinates():
    inspector = inspect(engine)

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("users")
    }

    with engine.begin() as connection:

        if "latitude" not in existing_columns:
            connection.execute(
                text("ALTER TABLE users ADD COLUMN latitude FLOAT")
            )
            print("Added latitude column.")

        else:
            print("Latitude column already exists.")

        if "longitude" not in existing_columns:
            connection.execute(
                text("ALTER TABLE users ADD COLUMN longitude FLOAT")
            )
            print("Added longitude column.")

        else:
            print("Longitude column already exists.")

    print("Database migration completed successfully!")


if __name__ == "__main__":
    migrate_user_coordinates()
