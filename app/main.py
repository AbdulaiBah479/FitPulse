"""
FitPulse API - FastAPI Industry-Standard Fitness Tracker Application
PROG315 | Object-Oriented Programming 2
Limkokwing University of Creative Technology - Sierra Leone
SDG Alignment: SDG 3 - Good Health and Well-Being
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.core.database import engine, Base
from app.routers import auth, users, workouts, nutrition, progress, exercises


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create all database tables on startup."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="FitPulse API",
    description="""
## 🏋️ FitPulse - AI-Powered Fitness Tracker API

A production-grade REST API for tracking workouts, nutrition, and fitness progress.

### SDG Alignment: **SDG 3 — Good Health and Well-Being**
This API empowers Sierra Leonean youth to monitor and improve their physical health
through data-driven fitness tracking, directly supporting UN Sustainable Development Goal 3.

### Features
- 🔐 **JWT Authentication** — Secure OAuth2 token-based access
- 🏃 **Workout Tracking** — Log and manage workout sessions
- 🥗 **Nutrition Logging** — Track daily calorie and macro intake
- 📊 **Progress Analytics** — Visualize fitness improvements over time
- 💪 **Exercise Library** — Searchable database of exercises
- 👤 **User Profiles** — BMI, fitness goals, body stats

### Authentication
All protected routes require a **Bearer token** obtained via `/auth/login`.
""",
    version="1.0.0",
    contact={
        "name": "FitPulse Team — Limkokwing University SL",
        "email": "fitpulse@limkokwing.edu.sl",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    lifespan=lifespan,
)

# CORS Middleware — allows frontend website to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(auth.router, prefix="/auth", tags=["🔐 Authentication"])
app.include_router(users.router, prefix="/users", tags=["👤 Users"])
app.include_router(exercises.router, prefix="/exercises", tags=["💪 Exercises"])
app.include_router(workouts.router, prefix="/workouts", tags=["🏃 Workouts"])
app.include_router(nutrition.router, prefix="/nutrition", tags=["🥗 Nutrition"])
app.include_router(progress.router, prefix="/progress", tags=["📊 Progress"])


@app.get("/", tags=["🏠 Root"])
async def root():
    """Welcome endpoint — API health check."""
    return {
        "message": "🏋️ Welcome to FitPulse API",
        "status": "operational",
        "version": "1.0.0",
        "sdg": "SDG 3 — Good Health and Well-Being",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["🏠 Root"])
async def health_check():
    """Health check endpoint for monitoring."""
    return JSONResponse(content={"status": "healthy", "api": "FitPulse v1.0.0"})
