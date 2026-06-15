"""
Workout Models — SQLAlchemy ORM
Workouts, Exercises, and WorkoutSets (sets within a workout)
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class MuscleGroup(str, enum.Enum):
    chest = "chest"
    back = "back"
    shoulders = "shoulders"
    biceps = "biceps"
    triceps = "triceps"
    core = "core"
    legs = "legs"
    glutes = "glutes"
    cardio = "cardio"
    full_body = "full_body"


class ExerciseType(str, enum.Enum):
    strength = "strength"
    cardio = "cardio"
    flexibility = "flexibility"
    balance = "balance"
    hiit = "hiit"


class Exercise(Base):
    """Library of exercises — can be used across any workout."""
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    muscle_group = Column(Enum(MuscleGroup), nullable=False)
    exercise_type = Column(Enum(ExerciseType), default=ExerciseType.strength)
    equipment_needed = Column(String, nullable=True)  # e.g. "barbell", "bodyweight"
    instructions = Column(Text, nullable=True)
    calories_per_minute = Column(Float, nullable=True)  # Estimated burn rate
    is_custom = Column(Boolean, default=False)  # User-created vs built-in
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workout_sets = relationship("WorkoutSet", back_populates="exercise")


class Workout(Base):
    """A single workout session logged by a user."""
    __tablename__ = "workouts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)  # e.g. "Monday Push Day"
    notes = Column(Text, nullable=True)
    date = Column(DateTime(timezone=True), server_default=func.now())
    duration_minutes = Column(Integer, nullable=True)
    total_calories_burned = Column(Float, nullable=True)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="workouts")
    sets = relationship("WorkoutSet", back_populates="workout", cascade="all, delete-orphan")


class WorkoutSet(Base):
    """
    A single exercise set within a workout.
    E.g. "3 sets of 10 bench press at 80kg"
    """
    __tablename__ = "workout_sets"

    id = Column(Integer, primary_key=True, index=True)
    workout_id = Column(Integer, ForeignKey("workouts.id"), nullable=False)
    exercise_id = Column(Integer, ForeignKey("exercises.id"), nullable=False)
    set_number = Column(Integer, nullable=False)
    reps = Column(Integer, nullable=True)         # For strength exercises
    weight_kg = Column(Float, nullable=True)       # Weight lifted
    duration_seconds = Column(Integer, nullable=True)  # For cardio/timed
    distance_km = Column(Float, nullable=True)     # For running/cycling
    notes = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    workout = relationship("Workout", back_populates="sets")
    exercise = relationship("Exercise", back_populates="workout_sets")
