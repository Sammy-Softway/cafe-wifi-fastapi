from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, EmailStr

class CafeBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=250, examples=["Artcaffe Lagos"])
    map_url: HttpUrl = Field(..., examples=["https://google.com"])
    img_url: HttpUrl = Field(..., examples=["https://example.com"])
    location: str = Field(..., min_length=2, max_length=250, examples=["Victoria Island"])
    seats: str = Field(..., min_length=1, max_length=100, examples=["20-30"])
    has_toilet: bool = False
    has_wifi: bool = False
    has_sockets: bool = False
    can_take_calls: bool = False
    coffee_price: str | None = Field(default=None, max_length=50, examples=["₦3,500"])

class CafeCreate(CafeBase):
    """Schema for creating a new cafe (POST)."""
    pass

class CafeUpdate(BaseModel):
    """Schema for partial updates (PATCH) — all fields are optional."""
    name: str | None = Field(default=None, min_length=2, max_length=250)
    map_url: HttpUrl | None = None
    img_url: HttpUrl | None = None
    location: str | None = Field(default=None, min_length=2, max_length=250)
    seats: str | None = Field(default=None, min_length=1, max_length=100)
    has_toilet: bool | None = None
    has_wifi: bool | None = None
    has_sockets: bool | None = None
    can_take_calls: bool | None = None
    coffee_price: str | None = Field(default=None, max_length=50)

class CafeResponse(CafeBase):
    """Schema returned to clients — includes DB-generated IDs."""
    id: int
    owner_id: int | None = None

    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    """Schema for user registration (POST /users/)."""
    email: EmailStr = Field(..., examples=["samuel@example.com"])
    password: str = Field(..., min_length=8, max_length=100, examples=["StrongPass123"])

class UserResponse(BaseModel):
    """Schema returned to clients — strictly excludes hashed_password."""
    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
