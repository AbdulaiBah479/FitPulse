"""
Progress Router
GET    /progress/           — List my progress entries
POST   /progress/           — Log new body measurement
GET    /progress/{id}       — Get specific entry
DELETE /progress/{id}       — Delete entry
GET    /progress/analytics/stats — Progress statistics
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.nutrition import ProgressEntry
from app.schemas.nutrition import (
    ProgressEntryCreate, ProgressEntryResponse, ProgressStats
)

router = APIRouter()


@router.get("/analytics/stats", response_model=ProgressStats)
async def progress_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Analytics: Calculate progress statistics across all entries.
    Shows weight change, body fat trends, and measurement improvements.
    """
    entries = db.query(ProgressEntry).filter(
        ProgressEntry.user_id == current_user.id
    ).order_by(ProgressEntry.recorded_at.asc()).all()

    if not entries:
        return ProgressStats(total_entries=0)

    weight_entries = [e for e in entries if e.weight_kg]
    bf_entries = [e for e in entries if e.body_fat_percentage]

    first_weight = weight_entries[0].weight_kg if weight_entries else None
    latest_weight = weight_entries[-1].weight_kg if weight_entries else None
    weight_change = round(latest_weight - first_weight, 1) if (first_weight and latest_weight) else None

    return ProgressStats(
        total_entries=len(entries),
        first_weight_kg=first_weight,
        latest_weight_kg=latest_weight,
        weight_change_kg=weight_change,
        lowest_body_fat=min(e.body_fat_percentage for e in bf_entries) if bf_entries else None,
        latest_body_fat=bf_entries[-1].body_fat_percentage if bf_entries else None,
    )


@router.get("/", response_model=List[ProgressEntryResponse])
async def list_progress(
    skip: int = 0,
    limit: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all body measurement progress entries."""
    return db.query(ProgressEntry).filter(
        ProgressEntry.user_id == current_user.id
    ).order_by(ProgressEntry.recorded_at.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=ProgressEntryResponse, status_code=status.HTTP_201_CREATED)
async def log_progress(
    entry_data: ProgressEntryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Record a new body measurement snapshot."""
    entry = ProgressEntry(user_id=current_user.id, **entry_data.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/{entry_id}", response_model=ProgressEntryResponse)
async def get_progress_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific progress entry."""
    entry = db.query(ProgressEntry).filter(
        ProgressEntry.id == entry_id,
        ProgressEntry.user_id == current_user.id
    ).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Progress entry not found")
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_progress_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a progress entry."""
    entry = db.query(ProgressEntry).filter(
        ProgressEntry.id == entry_id,
        ProgressEntry.user_id == current_user.id
    ).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Progress entry not found")
    db.delete(entry)
    db.commit()
