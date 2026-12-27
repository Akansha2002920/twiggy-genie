
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import EvalTokenRequest, EvalTokenResponse
from app.models import User
from app.services.auth_service import create_access_token

router = APIRouter(
    prefix="/api/eval",
    tags=["Evaluation"],
)


@router.post("/token", response_model=EvalTokenResponse)
def create_eval_token(
    request: EvalTokenRequest,
    db: Session = Depends(get_db),
):
    try:
        user = User(
            id=str(uuid.uuid4()),
            full_name="Twiggy Evaluation User",
            email=f"eval-{uuid.uuid4().hex}@example.com",
            hashed_password=None,
            address="Evaluation delivery address",
            city=request.city.strip(),
            diet=request.diet,
            allergens=request.allergens,
            default_budget=request.budget,
            is_active=True,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(db, user.id)

        return EvalTokenResponse(token=token)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create evaluation token.",
        )
