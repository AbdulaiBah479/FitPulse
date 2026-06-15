"""
User Schemas — Pydantic
Request/Response validation and serialization for User endpoints.
"""

from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime
from app.models.user import FitnessGoal, ActivityLevel


class UserCreate(BaseModel):
    """Schema for registering a new user."""
    email: EmailStr
    username: str
    full_name: str
    password: str
    age: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    gender: Optional[str] = None
    fitness_goal: Optional[FitnessGoal] = FitnessGoal.general_fitness
    activity_level: Optional[ActivityLevel] = ActivityLevel.moderately_active

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v):
        if not v.replace("_", "").isalnum():
            raise ValueError("Username must be alphanumeric (underscores allowed)")
        return v.lower()


class UserUpdate(BaseModel):
    """Schema for updating user profile — all fields optional."""
    full_name: Optional[str] = None
    age: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    gender: Optional[str] = None
    fitness_goal: Optional[FitnessGoal] = None
    activity_level: Optional[ActivityLevel] = None
    daily_calorie_target: Optional[int] = None


class UserResponse(BaseModel):
    """Schema for user data returned in API responses."""
    id: int
    email: str
    username: str
    full_name: str
    age: Optional[int]
    weight_kg: Optional[float]
    height_cm: Optional[float]
    gender: Optional[str]
    fitness_goal: Optional[FitnessGoal]
    activity_level: Optional[ActivityLevel]
    daily_calorie_target: Optional[int]
    bmi: Optional[float]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserPublic(BaseModel):
    """Minimal public user data (safe for other users to see)."""
    id: int
    username: str
    full_name: str
    fitness_goal: Optional[FitnessGoal]

    model_config = {"from_attributes": True}
