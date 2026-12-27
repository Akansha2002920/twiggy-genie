
import hashlib
import secrets
import uuid
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models import User
from app.utils.security import hash_password, verify_password


def create_user(db: Session, user_data):
    existing_user = (
        db.query(User)
        .filter(User.email == user_data.email.lower())
        .first()
    )

    if existing_user:
        raise ValueError("An account with this email already exists.")

    user = User(
        id=str(uuid.uuid4()),
        full_name=user_data.full_name.strip(),
        email=user_data.email.lower(),
        hashed_password=hash_password(user_data.password),
        address=user_data.address.strip(),
        city=user_data.city.strip(),
        diet=user_data.diet,
        allergens=user_data.allergens,
        default_budget=user_data.default_budget,
        latitude=user_data.latitude,
        longitude=user_data.longitude,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def authenticate_user(db: Session, email: str, password: str):
    user = (
        db.query(User)
        .filter(User.email == email.lower())
        .first()
    )

    if not user or not user.hashed_password:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user


def create_access_token(db: Session, user_id: str):
    from app.models.api_token import ApiToken

    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()

    token_record = ApiToken(
        id=str(uuid.uuid4()),
        user_id=user_id,
        token_hash=token_hash,
        expires_at=datetime.utcnow() + timedelta(days=30),
    )

    db.add(token_record)
    db.commit()

    return raw_token


def get_user_from_token(db: Session, raw_token: str):
    from app.models.api_token import ApiToken

    if not raw_token:
        return None

    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()

    token_record = (
        db.query(ApiToken)
        .filter(ApiToken.token_hash == token_hash)
        .first()
    )

    if not token_record:
        return None

    if token_record.expires_at <= datetime.utcnow():
        return None

    user = (
        db.query(User)
        .filter(
            User.id == token_record.user_id,
            User.is_active.is_(True),
        )
        .first()
    )

    return user
