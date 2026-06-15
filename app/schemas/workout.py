"""
Workout & Exercise Schemas — Pydantic
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.workout import MuscleGroup, ExerciseType


# ─── Exercise Schemas ─────────────────────────────────────────────────────────

class ExerciseCreate(BaseModel):
    name: str
    description: Optional[str] = None
    muscle_group: MuscleGroup
    exercise_type: Optional[ExerciseType] = ExerciseType.strength
    equipment_needed: Optional[str] = None
    instructions: Optional[str] = None
    calories_per_minute: Optional[float] = None


class ExerciseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    muscle_group: Optional[MuscleGroup] = None
    exercise_type: Optional[ExerciseType] = None
    equipment_needed: Optional[str] = None
    instructions: Optional[str] = None
    calories_per_minute: Optional[float] = None


class ExerciseResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    muscle_group: MuscleGroup
    exercise_type: ExerciseType
    equipment_needed: Optional[str]
    instructions: Optional[str]
    calories_per_minute: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── WorkoutSet Schemas ───────────────────────────────────────────────────────

class WorkoutSetCreate(BaseModel):
    exercise_id: int
    set_number: int
    reps: Optional[int] = None
    weight_kg: Optional[float] = None
    duration_seconds: Optional[int] = None
    distance_km: Optional[float] = None
    notes: Optional[str] = None


class WorkoutSetResponse(BaseModel):
    id: int
    exercise_id: int
    set_number: int
    reps: Optional[int]
    weight_kg: Optional[float]
    duration_seconds: Optional[int]
    distance_km: Optional[float]
    notes: Optional[str]
    exercise: Optional[ExerciseResponse]

    model_config = {"from_attributes": True}


# ─── Workout Schemas ──────────────────────────────────────────────────────────

class WorkoutCreate(BaseModel):
    name: str
    notes: Optional[str] = None
    duration_minutes: Optional[int] = None
    total_calories_burned: Optional[float] = None
    sets: Optional[List[WorkoutSetCreate]] = []


class WorkoutUpdate(BaseModel):
    name: Optional[str] = None
    notes: Optional[str] = None
    duration_minutes: Optional[int] = None
    total_calories_burned: Optional[float] = None
    is_completed: Optional[bool] = None


class WorkoutResponse(BaseModel):
    id: int
    user_id: int
    name: str
    notes: Optional[str]
    date: datetime
    duration_minutes: Optional[int]
    total_calories_burned: Optional[float]
    is_completed: bool
    sets: List[WorkoutSetResponse] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class WorkoutSummary(BaseModel):
    """Lightweight workout list item (no sets)."""
    id: int
    name: str
    date: datetime
    duration_minutes: Optional[int]
    total_calories_burned: Optional[float]
    is_completed: bool

    model_config = {"from_attributes": True}
