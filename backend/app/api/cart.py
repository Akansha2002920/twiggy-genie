
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.api.auth import get_current_user
from app.schemas.cart import (
    AddToCartRequest,
    UpdateCartItemRequest,
)
from app.services.cart_service import (
    add_item_to_cart,
    get_cart_details,
    update_cart_item,
    remove_cart_item,
    clear_cart,
)

router = APIRouter(
    prefix="/api/cart",
    tags=["Shopping Cart"],
)


@router.get("/")
def view_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_cart_details(db, current_user)


@router.post("/items")
def add_to_cart(
    request: AddToCartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return add_item_to_cart(
            db,
            current_user,
            request.dish_id,
            request.quantity,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.patch("/items/{item_id}")
def update_item(
    item_id: str,
    request: UpdateCartItemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return update_cart_item(
            db,
            current_user,
            item_id,
            request.quantity,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.delete("/items/{item_id}")
def remove_item(
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return remove_cart_item(
            db,
            current_user,
            item_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.delete("/clear")
def empty_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return clear_cart(db, current_user)
