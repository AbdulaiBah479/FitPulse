"""
Nutrition & Progress Schemas — Pydantic
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date
from app.models.nutrition import MealType


# ─── Nutrition Schemas ────────────────────────────────────────────────────────

class NutritionLogCreate(BaseModel):
    food_name: str
    meal_type: Optional[MealType] = MealType.lunch
    quantity_grams: float
    calories: float
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    fiber_g: Optional[float] = None
    notes: Optional[str] = None


class NutritionLogUpdate(BaseModel):
    food_name: Optional[str] = None
    meal_type: Optional[MealType] = None
    quantity_grams: Optional[float] = None
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    fiber_g: Optional[float] = None
    notes: Optional[str] = None


class NutritionLogResponse(BaseModel):
    id: int
    user_id: int
    food_name: str
    meal_type: MealType
    quantity_grams: float
    calories: float
    protein_g: Optional[float]
    carbs_g: Optional[float]
    fat_g: Optional[float]
    fiber_g: Optional[float]
    notes: Optional[str]
    logged_at: datetime

    model_config = {"from_attributes": True}


class DailyNutritionSummary(BaseModel):
    """Aggregated daily macro totals."""
    date: str
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    meal_count: int
    calorie_target: Optional[int]
    calories_remaining: Optional[float]


# ─── Progress Schemas ─────────────────────────────────────────────────────────

class ProgressEntryCreate(BaseModel):
    weight_kg: Optional[float] = None
    body_fat_percentage: Optional[float] = None
    muscle_mass_kg: Optional[float] = None
    chest_cm: Optional[float] = None
    waist_cm: Optional[float] = None
    hips_cm: Optional[float] = None
    arms_cm: Optional[float] = None
    thighs_cm: Optional[float] = None
    notes: Optional[str] = None


class ProgressEntryResponse(BaseModel):
    id: int
    user_id: int
    weight_kg: Optional[float]
    body_fat_percentage: Optional[float]
    muscle_mass_kg: Optional[float]
    chest_cm: Optional[float]
    waist_cm: Optional[float]
    hips_cm: Optional[float]
    arms_cm: Optional[float]
    thighs_cm: Optional[float]
    notes: Optional[str]
    recorded_at: datetime

    model_config = {"from_attributes": True}


class ProgressStats(BaseModel):
    """Analytics summary for progress dashboard."""
    total_entries: int
    first_weight_kg: Optional[float] = None
    latest_weight_kg: Optional[float] = None
    weight_change_kg: Optional[float] = None
    lowest_body_fat: Optional[float] = None
    latest_body_fat: Optional[float] = None


# ─── Auth Schemas ─────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str
    message: str = "Login successful"


class TokenData(BaseModel):
    email: Optional[str] = None
