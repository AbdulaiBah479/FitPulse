# 🏋️ FitPulse API

> A production-grade FastAPI Fitness Tracker REST API — built for Sierra Leone's health-conscious youth.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com)
[![SDG 3](https://img.shields.io/badge/SDG-3%20Good%20Health-4C9F38.svg)](https://sdgs.un.org/goals/goal3)

**PROG315 | Object-Oriented Programming 2 | Limkokwing University — Semester 4, 2026**

---

## 🎯 SDG Alignment: Goal 3 — Good Health and Well-Being

FitPulse empowers Sierra Leonean youth to take control of their physical health through data-driven fitness tracking, directly contributing to **UN SDG 3: Good Health and Well-Being**. With limited access to personal trainers or gym apps, FitPulse provides a free, accessible platform to log workouts, monitor nutrition, and visualize body progress over time.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 JWT Authentication | OAuth2 Bearer token login/register |
| 💪 Exercise Library | 20+ exercises, filterable by muscle group |
| 🏃 Workout Tracking | Log sessions with sets, reps, and weight |
| 🥗 Nutrition Logging | Track daily calories, protein, carbs, fat |
| 📊 Progress Analytics | Body measurement trends over time |
| 📖 Auto Docs | Swagger UI + ReDoc with all endpoints |
| ⚡ Async I/O | Non-blocking exercise processing |
| 🔑 Role-Based Access | User vs Admin permissions |

---

## 🛠️ Tech Stack

- **Framework**: FastAPI 0.115
- **Database**: PostgreSQL + SQLAlchemy ORM
- **Authentication**: OAuth2 + JWT (python-jose + passlib/bcrypt)
- **Validation**: Pydantic v2
- **Server**: Uvicorn (ASGI)

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- PostgreSQL (pgAdmin 4 or CLI)
- VS Code

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/fitpulse-api.git
cd fitpulse-api
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
```bash
# Copy the example file
copy .env.example .env   # Windows
cp .env.example .env     # Mac/Linux

# Edit .env with your PostgreSQL credentials
```

### 5. Create PostgreSQL Database
Open pgAdmin → Right-click Databases → Create → Name it `fitpulse_db`

### 6. Run the Server
```bash
uvicorn app.main:app --reload
```

### 7. Access the API
| URL | Description |
|-----|-------------|
| http://localhost:8000 | Root endpoint |
| http://localhost:8000/docs | Swagger UI (interactive) |
| http://localhost:8000/redoc | ReDoc documentation |
| http://localhost:8000/health | Health check |

---

## 📋 API Endpoints Overview

### 🔐 Authentication
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Register new account | ❌ |
| POST | `/auth/login` | Get JWT token | ❌ |
| GET | `/auth/me` | Current user profile | ✅ |

### 💪 Exercises
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/exercises/` | List exercises (with filters) | ❌ |
| POST | `/exercises/` | Create exercise | ✅ |
| GET | `/exercises/{id}` | Get exercise | ❌ |
| PUT | `/exercises/{id}` | Update exercise | ✅ |
| DELETE | `/exercises/{id}` | Delete exercise | ✅ |
| POST | `/exercises/seed/demo` | Seed 20 exercises | ✅ |

### 🏃 Workouts
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/workouts/` | My workouts | ✅ |
| POST | `/workouts/` | Log new workout | ✅ |
| GET | `/workouts/{id}` | Workout detail | ✅ |
| PUT | `/workouts/{id}` | Update workout | ✅ |
| DELETE | `/workouts/{id}` | Delete workout | ✅ |
| POST | `/workouts/{id}/sets` | Add exercise set | ✅ |
| GET | `/workouts/stats/summary` | My stats | ✅ |

### 🥗 Nutrition
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/nutrition/` | My food logs | ✅ |
| POST | `/nutrition/` | Log food | ✅ |
| GET | `/nutrition/{id}` | Get log entry | ✅ |
| PUT | `/nutrition/{id}` | Update log | ✅ |
| DELETE | `/nutrition/{id}` | Delete log | ✅ |
| GET | `/nutrition/daily/summary` | Today's macros | ✅ |

### 📊 Progress
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/progress/` | My measurements | ✅ |
| POST | `/progress/` | Log measurement | ✅ |
| GET | `/progress/{id}` | Get entry | ✅ |
| DELETE | `/progress/{id}` | Delete entry | ✅ |
| GET | `/progress/analytics/stats` | Progress stats | ✅ |

---

## 👥 Team Members
| Name | Role | GitHub |
|------|------|--------|
| [Member 1] | Backend Lead | @username |
| [Member 2] | Database & Auth | @username |
| [Member 3] | Docs & Testing | @username |

---

## 📄 License
This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

*Built with ❤️ in Sierra Leone 🇸🇱 | Limkokwing University of Creative Technology*
