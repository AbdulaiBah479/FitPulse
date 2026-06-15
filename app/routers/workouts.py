"""
Workouts Router — Full CRUD
GET    /workouts/           — List my workouts
POST   /workouts/           — Log a new workout
GET    /workouts/{id}       — Get workout detail
PUT    /workouts/{id}       — Update workout
DELETE /workouts/{id}       — Delete workout
POST   /workouts/{id}/sets  — Add a set to workout
GET    /workouts/stats/summary — My workout statistics
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.workout import Workout, WorkoutSet, Exercise
from app.schemas.workout import (
    WorkoutCreate, WorkoutUpdate, WorkoutResponse,
    WorkoutSummary, WorkoutSetCreate, WorkoutSetResponse
)

router = APIRouter()


@router.get("/stats/summary")
async def workout_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get personal workout statistics summary.
    Returns totals, streaks, and averages.
    """
    workouts = db.query(Workout).filter(Workout.user_id == current_user.id).all()
    total_workouts = len(workouts)
    completed = [w for w in workouts if w.is_completed]
    total_calories = sum(w.total_calories_burned or 0 for w in completed)
    total_duration = sum(w.duration_minutes or 0 for w in workouts)

    # Workouts this week
    week_ago = datetime.utcnow() - timedelta(days=7)
    this_week = [w for w in workouts if w.date and w.date.replace(tzinfo=None) >= week_ago]

    return {
        "total_workouts": total_workouts,
        "completed_workouts": len(completed),
        "total_calories_burned": round(total_calories, 1),
        "total_minutes_trained": total_duration,
        "workouts_this_week": len(this_week),
        "average_duration_minutes": round(total_duration / total_workouts, 1) if total_workouts else 0,
    }


@router.get("/", response_model=List[WorkoutSummary])
async def list_workouts(
    skip: int = 0,
    limit: int = 20,
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all workouts for the authenticated user."""
    query = db.query(Workout).filter(Workout.user_id == current_user.id)
    if completed is not None:
        query = query.filter(Workout.is_completed == completed)
    return query.order_by(Workout.date.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=WorkoutResponse, status_code=status.HTTP_201_CREATED)
async def create_workout(
    workout_data: WorkoutCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Log a new workout session.
    Optionally include sets (exercises) in the same request.
    """
    workout = Workout(
        user_id=current_user.id,
        name=workout_data.name,
        notes=workout_data.notes,
        duration_minutes=workout_data.duration_minutes,
        total_calories_burned=workout_data.total_calories_burned,
    )
    db.add(workout)
    db.flush()  # Get ID before committing

    # Add workout sets if provided
    for set_data in (workout_data.sets or []):
        # Validate exercise exists
        exercise = db.query(Exercise).filter(Exercise.id == set_data.exercise_id).first()
        if not exercise:
            raise HTTPException(
                status_code=404,
                detail=f"Exercise ID {set_data.exercise_id} not found"
            )
        ws = WorkoutSet(
            workout_id=workout.id,
            **set_data.model_dump()
        )
        db.add(ws)

    db.commit()
    db.refresh(workout)
    return workout


@router.get("/{workout_id}", response_model=WorkoutResponse)
async def get_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific workout with all its sets."""
    workout = db.query(Workout).filter(
        Workout.id == workout_id,
        Workout.user_id == current_user.id
    ).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    return workout


@router.put("/{workout_id}", response_model=WorkoutResponse)
async def update_workout(
    workout_id: int,
    update_data: WorkoutUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update workout details (name, duration, completion status, etc.)"""
    workout = db.query(Workout).filter(
        Workout.id == workout_id,
        Workout.user_id == current_user.id
    ).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    for field, value in update_data.model_dump(exclude_none=True).items():
        setattr(workout, field, value)

    db.commit()
    db.refresh(workout)
    return workout


@router.delete("/{workout_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a workout and all its sets."""
    workout = db.query(Workout).filter(
        Workout.id == workout_id,
        Workout.user_id == current_user.id
    ).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    db.delete(workout)
    db.commit()


@router.post("/{workout_id}/sets", response_model=WorkoutSetResponse, status_code=201)
async def add_set(
    workout_id: int,
    set_data: WorkoutSetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Add an exercise set to an existing workout."""
    workout = db.query(Workout).filter(
        Workout.id == workout_id,
        Workout.user_id == current_user.id
    ).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    exercise = db.query(Exercise).filter(Exercise.id == set_data.exercise_id).first()
    if not exercise:
        raise HTTPException(status_code=404, detail=f"Exercise ID {set_data.exercise_id} not found")

    ws = WorkoutSet(workout_id=workout_id, **set_data.model_dump())
    db.add(ws)
    db.commit()
    db.refresh(ws)
    return ws
