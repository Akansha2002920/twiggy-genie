
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import asyncio
import json

from fastapi.responses import StreamingResponse

from app.database import get_db, SessionLocal
from app.models import User, Order
from app.api.auth import get_current_user
from app.schemas.order import (
    PlaceOrderRequest,
    HighValueConfirmationRequest,
)
from app.services.order_service import (
    preview_order,
    confirm_high_value_order,
    place_order,
    get_user_orders,
    track_order,
    cancel_order,
)

router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"],
)


@router.post("/preview")
def create_order_preview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return preview_order(db, current_user)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@router.post("/confirm-high-value")
def confirm_order_amount(
    request: HighValueConfirmationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not request.confirmed:
        raise HTTPException(
            status_code=400,
            detail="High-value order was not confirmed.",
        )

    try:
        return confirm_high_value_order(
            db,
            current_user,
            request.confirmation_id,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@router.post("/place")
def create_order(
    request: PlaceOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return place_order(
            db,
            current_user,
            request.confirmation_id,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@router.get("/")
def list_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return {
        "total": len(get_user_orders(db, current_user)),
        "orders": get_user_orders(db, current_user),
    }


@router.get("/{order_number}/track")
def get_order_tracking(
    order_number: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return track_order(db, current_user, order_number)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.post("/{order_number}/cancel")
def cancel_existing_order(
    order_number: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return cancel_order(db, current_user, order_number)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    
@router.get("/{order_number}/events")
async def stream_order_updates(
    order_number: str,
    current_user: User = Depends(get_current_user),
):
    async def event_generator():
        try:
            for _ in range(150):
                db = SessionLocal()

                try:
                    order = (
                        db.query(Order)
                        .filter(
                            Order.order_number == order_number,
                            Order.user_id == current_user.id,
                        )
                        .first()
                    )

                    if not order:
                        yield (
                            "event: error\n"
                            'data: {"message": "Order not found"}\n\n'
                        )
                        break

                    update = {
                        "order_number": order.order_number,
                        "status": order.status,
                        "estimated_delivery_minutes": (
                            order.estimated_delivery_minutes
                        ),
                        "tracking_lat": (
                            float(order.tracking_lat)
                            if order.tracking_lat is not None
                            else None
                        ),
                        "tracking_lng": (
                            float(order.tracking_lng)
                            if order.tracking_lng is not None
                            else None
                        ),
                        "updated_at": order.updated_at.isoformat(),
                    }

                    yield (
                        "event: order_update\n"
                        f"data: {json.dumps(update)}\n\n"
                    )

                    if order.status in ["DELIVERED", "CANCELLED"]:
                        break

                finally:
                    db.close()

                await asyncio.sleep(2)

        except asyncio.CancelledError:
            return

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

