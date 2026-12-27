from sqlalchemy import inspect, text
from app.database import engine

def migrate():
    inspector = inspect(engine)

    columns = [
        column["name"]
        for column in inspector.get_columns("order_confirmations")
    ]

    if "high_value_confirmed" in columns:
        print("Migration already applied.")
        return

    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE order_confirmations "
                "ADD COLUMN high_value_confirmed "
                "BOOLEAN NOT NULL DEFAULT FALSE"
            )
        )

    print("Migration completed successfully.")

if __name__ == "__main__":
    migrate()