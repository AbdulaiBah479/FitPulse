"""
Nutrition Router — Full CRUD
GET    /nutrition/           — List my nutrition logs
POST   /nutrition/           — Log food item
GET    /nutrition/{id}       — Get specific log
PUT    /nutrition/{id}       — Update food log
DELETE /nutrition/{id}       — Delete food log
GET    /nutrition/daily/summary — Today's macro breakdown
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from typing import List, Optional
from datetime import datetime, date

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.nutrition import NutritionLog
from app.schemas.nutrition import (
    NutritionLogCreate, NutritionLogUpdate,
    NutritionLogResponse, DailyNutritionSummary
)

router = APIRouter()


@router.get("/daily/summary", response_model=DailyNutritionSummary)
async def daily_summary(
    log_date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format (default: today)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get today's (or any day's) calorie and macro summary.
    Returns totals and remaining calories vs target.
    """
    target_date = log_date or date.today().isoformat()

    logs = db.query(NutritionLog).filter(
        NutritionLog.user_id == current_user.id,
        func.date(NutritionLog.logged_at) == target_date
    ).all()

    total_calories = sum(l.calories for l in logs)
    total_protein = sum(l.protein_g or 0 for l in logs)
    total_carbs = sum(l.carbs_g or 0 for l in logs)
    total_fat = sum(l.fat_g or 0 for l in logs)

    calories_remaining = None
    if current_user.daily_calorie_target:
        calories_remaining = current_user.daily_calorie_target - total_calories

    return DailyNutritionSummary(
        date=target_date,
        total_calories=round(total_calories, 1),
        total_protein_g=round(total_protein, 1),
        total_carbs_g=round(total_carbs, 1),
        total_fat_g=round(total_fat, 1),
        meal_count=len(logs),
        calorie_target=current_user.daily_calorie_target,
        calories_remaining=round(calories_remaining, 1) if calories_remaining is not None else None,
    )


@router.get("/", response_model=List[NutritionLogResponse])
async def list_nutrition_logs(
    skip: int = 0,
    limit: int = 50,
    meal_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all nutrition logs for the current user."""
    query = db.query(NutritionLog).filter(NutritionLog.user_id == current_user.id)
    if meal_type:
        query = query.filter(NutritionLog.meal_type == meal_type)
    return query.order_by(NutritionLog.logged_at.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=NutritionLogResponse, status_code=status.HTTP_201_CREATED)
async def log_food(
    log_data: NutritionLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Log a food item for a meal."""
    log = NutritionLog(user_id=current_user.id, **log_data.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.get("/{log_id}", response_model=NutritionLogResponse)
async def get_nutrition_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific nutrition log entry."""
    log = db.query(NutritionLog).filter(
        NutritionLog.id == log_id,
        NutritionLog.user_id == current_user.id
    ).first()
    if not log:
        raise HTTPException(status_code=404, detail="Nutrition log not found")
    return log


@router.put("/{log_id}", response_model=NutritionLogResponse)
async def update_nutrition_log(
    log_id: int,
    update_data: NutritionLogUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a nutrition log entry."""
    log = db.query(NutritionLog).filter(
        NutritionLog.id == log_id,
        NutritionLog.user_id == current_user.id
    ).first()
    if not log:
        raise HTTPException(status_code=404, detail="Nutrition log not found")

    for field, value in update_data.model_dump(exclude_none=True).items():
        setattr(log, field, value)

    db.commit()
    db.refresh(log)
    return log


@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_nutrition_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a nutrition log entry."""
    log = db.query(NutritionLog).filter(
        NutritionLog.id == log_id,
        NutritionLog.user_id == current_user.id
    ).first()
    if not log:
        raise HTTPException(status_code=404, detail="Nutrition log not found")
    db.delete(log)
    db.commit()
