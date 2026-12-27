
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    full_name = Column(String(150), nullable=True)

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    hashed_password = Column(String(255), nullable=True)

    address = Column(String(500), nullable=True)
    city = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True) 
    diet = Column(
        String(30),
        nullable=False,
        default="veg"
    )

    allergens = Column(
        JSON,
        nullable=False,
        default=list
    )

    default_budget = Column(
        Float,
        nullable=False,
        default=500.0
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
