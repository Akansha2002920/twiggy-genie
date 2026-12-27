
import uuid
from datetime import datetime


from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
    Numeric,
    Boolean,
)

from app.database import Base


class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    cart_id = Column(
        String(36),
        ForeignKey("carts.id"),
        nullable=False,
        index=True
    )

    cart_snapshot_hash = Column(
        String(64),
        nullable=False
    )

    total_amount = Column(
        Numeric(10, 2),
        nullable=False
    )

    high_value_confirmed = Column(
    Boolean,
    default=False,
    nullable=False,
)

    expires_at = Column(
        DateTime,
        nullable=False
    )

    used_at = Column(
        DateTime,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
