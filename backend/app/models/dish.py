
from sqlalchemy import Column, String, Float, Boolean, Integer, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String(10), primary_key=True, index=True)

    restaurant_id = Column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    name = Column(String(255), nullable=False)
    veg_type = Column(String(50), nullable=False)
    jain_friendly = Column(Boolean, default=False, nullable=False)
    spice_level = Column(String(50), nullable=True)
    allergens = Column(String, nullable=True)

    price = Column(Float, nullable=False)
    prep_minutes = Column(Integer, nullable=False)
    rating = Column(Float, nullable=True)

    restaurant = relationship(
        "Restaurant",
        back_populates="dishes"
    )
