
from sqlalchemy import Column, String, Float, Boolean
from sqlalchemy.orm import relationship

from app.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String(10), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    cuisine = Column(String(150), nullable=False)
    description = Column(String, nullable=True)

    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)

    rating = Column(Float, nullable=True)
    open_hours = Column(String(100), nullable=True)
    is_open = Column(Boolean, default=True, nullable=False)
    price_band = Column(String(50), nullable=True)

    dishes = relationship(
        "Dish",
        back_populates="restaurant",
        cascade="all, delete-orphan"
    )
