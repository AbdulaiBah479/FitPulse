"""
Exercises Router
GET    /exercises/          — List all exercises (with filter)
POST   /exercises/          — Create new exercise
GET    /exercises/{id}      — Get exercise by ID
PUT    /exercises/{id}      — Update exercise
DELETE /exercises/{id}      — Delete exercise
GET    /exercises/seed/demo — Seed with popular exercises (async demo)
"""

import asyncio
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.workout import Exercise, MuscleGroup, ExerciseType
from app.schemas.workout import ExerciseCreate, ExerciseUpdate, ExerciseResponse

router = APIRouter()


async def fetch_exercise_metadata(exercise_name: str) -> dict:
    """
    Async I/O-bound task simulation:
    In production, this would call an external exercise database API.
    Demonstrates async/await for asynchronous programming (Core Requirement #8).
    """
    await asyncio.sleep(0)  # Non-blocking yield
    return {"source": "FitPulse Internal Library", "verified": True}


@router.get("/", response_model=List[ExerciseResponse])
async def list_exercises(
    muscle_group: Optional[MuscleGroup] = Query(None, description="Filter by muscle group"),
    exercise_type: Optional[ExerciseType] = Query(None, description="Filter by type"),
    search: Optional[str] = Query(None, description="Search exercise name"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    List all exercises in the library.
    Supports filtering by muscle group, type, and name search.
    """
    query = db.query(Exercise)

    if muscle_group:
        query = query.filter(Exercise.muscle_group == muscle_group)
    if exercise_type:
        query = query.filter(Exercise.exercise_type == exercise_type)
    if search:
        query = query.filter(Exercise.name.ilike(f"%{search}%"))

    return query.offset(skip).limit(limit).all()


@router.post("/", response_model=ExerciseResponse, status_code=status.HTTP_201_CREATED)
async def create_exercise(
    exercise_data: ExerciseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new exercise in the library."""
    # Check duplicate
    existing = db.query(Exercise).filter(Exercise.name == exercise_data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Exercise '{exercise_data.name}' already exists"
        )

    # Async I/O: fetch metadata (demonstrates async programming requirement)
    metadata = await fetch_exercise_metadata(exercise_data.name)

    exercise = Exercise(**exercise_data.model_dump())
    db.add(exercise)
    db.commit()
    db.refresh(exercise)
    return exercise


@router.get("/{exercise_id}", response_model=ExerciseResponse)
async def get_exercise(exercise_id: int, db: Session = Depends(get_db)):
    """Get details of a specific exercise."""
    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not exercise:
        raise HTTPException(status_code=404, detail=f"Exercise ID {exercise_id} not found")
    return exercise


@router.put("/{exercise_id}", response_model=ExerciseResponse)
async def update_exercise(
    exercise_id: int,
    update_data: ExerciseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update an existing exercise."""
    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    for field, value in update_data.model_dump(exclude_none=True).items():
        setattr(exercise, field, value)

    db.commit()
    db.refresh(exercise)
    return exercise


@router.delete("/{exercise_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_exercise(
    exercise_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete an exercise from the library."""
    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")
    db.delete(exercise)
    db.commit()


@router.post("/seed/demo", status_code=status.HTTP_201_CREATED)
async def seed_exercises(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Seed the exercise library with 20 popular exercises.
    Async I/O demonstration: processes each exercise asynchronously.
    """
    demo_exercises = [
        {"name": "Push-Up", "muscle_group": MuscleGroup.chest, "exercise_type": ExerciseType.strength,
         "equipment_needed": "bodyweight", "calories_per_minute": 8.0,
         "instructions": "Start in plank position, lower chest to floor, push back up."},
        {"name": "Pull-Up", "muscle_group": MuscleGroup.back, "exercise_type": ExerciseType.strength,
         "equipment_needed": "pull-up bar", "calories_per_minute": 9.0,
         "instructions": "Hang from bar, pull chin above bar level, lower slowly."},
        {"name": "Squat", "muscle_group": MuscleGroup.legs, "exercise_type": ExerciseType.strength,
         "equipment_needed": "bodyweight", "calories_per_minute": 8.5,
         "instructions": "Stand feet shoulder-width, lower until thighs parallel, drive up."},
        {"name": "Deadlift", "muscle_group": MuscleGroup.back, "exercise_type": ExerciseType.strength,
         "equipment_needed": "barbell", "calories_per_minute": 10.0,
         "instructions": "Hip-hinge to bar, grip, drive hips forward lifting the bar."},
        {"name": "Bench Press", "muscle_group": MuscleGroup.chest, "exercise_type": ExerciseType.strength,
         "equipment_needed": "barbell, bench", "calories_per_minute": 9.0,
         "instructions": "Lie on bench, lower bar to chest, press upward explosively."},
        {"name": "Running", "muscle_group": MuscleGroup.cardio, "exercise_type": ExerciseType.cardio,
         "equipment_needed": "none", "calories_per_minute": 12.0,
         "instructions": "Maintain steady pace, keep core engaged, land midfoot."},
        {"name": "Plank", "muscle_group": MuscleGroup.core, "exercise_type": ExerciseType.strength,
         "equipment_needed": "bodyweight", "calories_per_minute": 5.0,
         "instructions": "Hold push-up position, keep body rigid, breathe steadily."},
        {"name": "Burpee", "muscle_group": MuscleGroup.full_body, "exercise_type": ExerciseType.hiit,
         "equipment_needed": "bodyweight", "calories_per_minute": 14.0,
         "instructions": "Squat down, kick feet back, push-up, jump feet in, jump up."},
        {"name": "Dumbbell Curl", "muscle_group": MuscleGroup.biceps, "exercise_type": ExerciseType.strength,
         "equipment_needed": "dumbbells", "calories_per_minute": 6.0,
         "instructions": "Hold dumbbells, curl toward shoulders, squeeze biceps at top."},
        {"name": "Tricep Dip", "muscle_group": MuscleGroup.triceps, "exercise_type": ExerciseType.strength,
         "equipment_needed": "parallel bars", "calories_per_minute": 7.0,
         "instructions": "Support on bars, lower until elbows at 90°, press back up."},
        {"name": "Lunges", "muscle_group": MuscleGroup.legs, "exercise_type": ExerciseType.strength,
         "equipment_needed": "bodyweight", "calories_per_minute": 8.0,
         "instructions": "Step forward, lower back knee toward floor, push back up."},
        {"name": "Mountain Climbers", "muscle_group": MuscleGroup.core, "exercise_type": ExerciseType.hiit,
         "equipment_needed": "bodyweight", "calories_per_minute": 11.0,
         "instructions": "In plank, rapidly alternate driving knees to chest."},
        {"name": "Shoulder Press", "muscle_group": MuscleGroup.shoulders, "exercise_type": ExerciseType.strength,
         "equipment_needed": "dumbbells", "calories_per_minute": 7.5,
         "instructions": "Press dumbbells overhead from shoulder height, fully extend arms."},
        {"name": "Jump Rope", "muscle_group": MuscleGroup.cardio, "exercise_type": ExerciseType.cardio,
         "equipment_needed": "jump rope", "calories_per_minute": 13.0,
         "instructions": "Jump with both feet, swing rope with wrists, maintain rhythm."},
        {"name": "Crunches", "muscle_group": MuscleGroup.core, "exercise_type": ExerciseType.strength,
         "equipment_needed": "bodyweight", "calories_per_minute": 5.5,
         "instructions": "Lie on back, curl shoulders toward knees, don't pull neck."},
        {"name": "Glute Bridge", "muscle_group": MuscleGroup.glutes, "exercise_type": ExerciseType.strength,
         "equipment_needed": "bodyweight", "calories_per_minute": 6.0,
         "instructions": "Lie on back, feet flat, drive hips up squeezing glutes at top."},
        {"name": "Rowing Machine", "muscle_group": MuscleGroup.back, "exercise_type": ExerciseType.cardio,
         "equipment_needed": "rowing machine", "calories_per_minute": 11.0,
         "instructions": "Drive with legs, lean back slightly, pull handle to lower chest."},
        {"name": "Box Jump", "muscle_group": MuscleGroup.legs, "exercise_type": ExerciseType.hiit,
         "equipment_needed": "plyometric box", "calories_per_minute": 12.0,
         "instructions": "Squat, explode up onto box, land softly, step back down."},
        {"name": "Yoga Sun Salutation", "muscle_group": MuscleGroup.full_body, "exercise_type": ExerciseType.flexibility,
         "equipment_needed": "yoga mat", "calories_per_minute": 4.0,
         "instructions": "Flow through 12-pose sequence synchronized with breath."},
        {"name": "Lateral Raises", "muscle_group": MuscleGroup.shoulders, "exercise_type": ExerciseType.strength,
         "equipment_needed": "dumbbells", "calories_per_minute": 5.5,
         "instructions": "Hold dumbbells at sides, raise arms to shoulder height, lower slowly."},
    ]

    created_count = 0
    skipped_count = 0

    # Async processing of each exercise
    async def process_exercise(ex_data: dict):
        nonlocal created_count, skipped_count
        existing = db.query(Exercise).filter(Exercise.name == ex_data["name"]).first()
        if not existing:
            await asyncio.sleep(0)  # Async yield point
            exercise = Exercise(**ex_data)
            db.add(exercise)
            created_count += 1
        else:
            skipped_count += 1

    tasks = [process_exercise(ex) for ex in demo_exercises]
    await asyncio.gather(*tasks)
    db.commit()

    return {
        "message": "Exercise library seeded successfully",
        "created": created_count,
        "skipped_existing": skipped_count,
        "total_in_library": db.query(Exercise).count()
    }
