
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


DietType = Literal["veg", "jain", "eggetarian", "nonveg"]

AllowedAllergens = {
    "dairy",
    "egg",
    "gluten",
    "peanut",
    "shellfish",
    "soy",
    "tree_nut",
}


class SignupRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    address: str = Field(min_length=5, max_length=500)
    city: str = Field(min_length=2, max_length=100)
    diet: DietType = "veg"
    allergens: List[str] = Field(default_factory=list)
    default_budget: float = Field(default=500.0, gt=0)

    latitude: Optional[float] = Field(
        default=None, ge=-90, le=90
    )
    longitude: Optional[float] = Field(
        default=None, ge=-180, le=180
    )

    @field_validator("allergens")
    @classmethod
    def validate_allergens(cls, values):
        normalized = [value.strip().lower() for value in values]

        invalid = set(normalized) - AllowedAllergens
        if invalid:
            raise ValueError(
                f"Unsupported allergens: {', '.join(sorted(invalid))}"
            )

        return list(dict.fromkeys(normalized))


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    full_name: Optional[str] = None
    email: EmailStr


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    full_name: Optional[str] = None
    email: EmailStr
    address: Optional[str] = None
    city: str
    diet: DietType
    allergens: List[str]
    default_budget: float
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class EvalTokenRequest(BaseModel):
    diet: DietType = "veg"
    allergens: List[str] = Field(default_factory=list)
    city: str = Field(min_length=2, max_length=100)
    budget: float = Field(default=500.0, gt=0)

    @field_validator("allergens")
    @classmethod
    def validate_allergens(cls, values):
        normalized = [value.strip().lower() for value in values]

        invalid = set(normalized) - AllowedAllergens
        if invalid:
            raise ValueError(
                f"Unsupported allergens: {', '.join(sorted(invalid))}"
            )

        return list(dict.fromkeys(normalized))


class EvalTokenResponse(BaseModel):
    token: str


class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    address: Optional[str] = Field(
        default=None,
        min_length=5,
        max_length=500
    )

    city: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    diet: Optional[DietType] = None

    allergens: Optional[List[str]] = None

    default_budget: Optional[float] = Field(
        default=None,
        gt=0
    )
    latitude: Optional[float] = Field(
        default=None, ge=-90, le=90
    )
    longitude: Optional[float] = Field(
        default=None, ge=-180, le=180
    )

    @field_validator("allergens")
    @classmethod
    def validate_allergens(cls, values):
        if values is None:
            return values

        normalized = [value.strip().lower() for value in values]

        invalid = set(normalized) - AllowedAllergens

        if invalid:
            raise ValueError(
                f"Unsupported allergens: {', '.join(sorted(invalid))}"
            )

        return list(dict.fromkeys(normalized))

