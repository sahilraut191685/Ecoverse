"""
🌿 EcoVerse - Environmental Education Platform Backend
FastAPI application with PostgreSQL, JWT auth, and gamification engine.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import engine, SessionLocal, Base
from app.models.models import *  # noqa: F401 — register all models
from app.config import UPLOAD_DIR
from app.seed import seed_database

# Import routers
from app.routes.auth import router as auth_router
from app.routes.lessons import router as lessons_router
from app.routes.quizzes import router as quizzes_router
from app.routes.tasks import router as tasks_router
from app.routes.leaderboard import router as leaderboard_router

app = FastAPI(
    title="🌿 EcoVerse API",
    description="Gamified Environmental Education Platform for Indian Students (Classes 1-12)",
    version="1.0.0",
)

# CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded files
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Include routers
app.include_router(auth_router)
app.include_router(lessons_router)
app.include_router(quizzes_router)
app.include_router(tasks_router)
app.include_router(leaderboard_router)


@app.on_event("startup")
def startup():
    # Create all tables
    Base.metadata.create_all(bind=engine)
    # Seed database
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


@app.get("/")
def root():
    return {
        "message": "🌿 EcoVerse API is running!",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "platform": "EcoVerse"}
