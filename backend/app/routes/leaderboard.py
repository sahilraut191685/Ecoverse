"""
EcoVerse - Leaderboard Routes
School-specific rankings with eco-point breakdowns.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.database import get_db
from app.auth import get_current_user
from app.models.models import User, School, TaskSubmission, UserRole
from app.schemas import LeaderboardResponse, LeaderboardEntry
from app.eco_points import get_ripple_effect_stats

router = APIRouter(prefix="/api/leaderboard", tags=["Leaderboard"])


@router.get("/", response_model=LeaderboardResponse)
def get_leaderboard(
    school_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Default to current user's school
    target_school_id = school_id or current_user.school_id

    query = db.query(User).filter(User.role == UserRole.STUDENT)
    school_name = None

    if target_school_id:
        query = query.filter(User.school_id == target_school_id)
        school = db.query(School).filter(School.id == target_school_id).first()
        school_name = school.name if school else None

    students = query.order_by(User.eco_points.desc()).limit(100).all()

    entries = []
    for rank, student in enumerate(students, 1):
        # Count tasks
        tasks_done = db.query(TaskSubmission).filter(
            TaskSubmission.user_id == student.id,
            TaskSubmission.status == "approved",
        ).count()

        ngo_tasks = db.query(TaskSubmission).filter(
            TaskSubmission.user_id == student.id,
            TaskSubmission.is_ngo_verified == True,
        ).count()

        school_obj = db.query(School).filter(School.id == student.school_id).first()

        entries.append(LeaderboardEntry(
            rank=rank,
            user_id=student.id,
            full_name=student.full_name,
            school_name=school_obj.name if school_obj else None,
            eco_points=student.eco_points,
            level=student.level,
            tasks_completed=tasks_done,
            ngo_verified_tasks=ngo_tasks,
        ))

    total_points = sum(e.eco_points for e in entries)

    return LeaderboardResponse(
        school_name=school_name,
        entries=entries,
        total_students=len(entries),
        total_eco_points=total_points,
    )


@router.get("/schools")
def list_schools(db: Session = Depends(get_db)):
    schools = db.query(School).order_by(School.name).all()
    return [{"id": s.id, "name": s.name, "code": s.code, "city": s.city} for s in schools]


@router.get("/ripple-effect")
def get_ripple_effect(db: Session = Depends(get_db)):
    return get_ripple_effect_stats(db)
