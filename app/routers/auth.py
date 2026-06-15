"""
Authentication Router
POST /auth/register — Create new account
POST /auth/login    — Get JWT token
GET  /auth/me       — Get current user info
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    hash_password, verify_password,
    create_access_token, get_current_active_user
)
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.schemas.nutrition import Token

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new FitPulse user account.
    
    - **email**: Must be unique and valid
    - **username**: Alphanumeric, lowercase, min 3 chars
    - **password**: Minimum 8 characters (stored as bcrypt hash)
    """
    # Check if email already exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered. Please login or use a different email."
        )

    # Check if username already taken
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken. Please choose a different username."
        )

    # Create new user with hashed password
    new_user = User(
        email=user_data.email,
        username=user_data.username,
        full_name=user_data.full_name,
        hashed_password=hash_password(user_data.password),
        age=user_data.age,
        weight_kg=user_data.weight_kg,
        height_cm=user_data.height_cm,
        gender=user_data.gender,
        fitness_goal=user_data.fitness_goal,
        activity_level=user_data.activity_level,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login and receive a JWT access token.
    
    Use the token in the **Authorization: Bearer {token}** header for protected routes.
    
    - **username**: Enter your email address in this field
    - **password**: Your account password
    """
    # Find user by email
    user = db.query(User).filter(User.email == form_data.username).first()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is deactivated. Contact support."
        )

    # Create JWT token
    access_token = create_access_token(data={"sub": user.email})

    return Token(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        username=user.username,
        message=f"Welcome back, {user.full_name}! 💪"
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_active_user)):
    """Get the currently authenticated user's profile."""
    return current_user
