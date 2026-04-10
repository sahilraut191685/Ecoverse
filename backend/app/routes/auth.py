"""
EcoVerse - Authentication Routes
Sign up (Student / NGO), Login, and profile retrieval.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from app.models.models import User, School, UserRole, LessonProgress, QuizAttempt, TaskSubmission
from app.schemas import (
    StudentSignup, NGOSignup, LoginRequest, TokenResponse,
    UserResponse, UserProfileResponse, BadgeResponse,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# This is Authentication for the Students

@router.post("/signup/student", response_model=TokenResponse)
def signup_student(data: StudentSignup, db: Session = Depends(get_db)):
    # Check if email exists
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # Validate school code
    school = db.query(School).filter(School.code == data.school_code).first()
    if not school:
        raise HTTPException(status_code=400, detail="Invalid school code")

    if data.class_grade < 1 or data.class_grade > 12:
        raise HTTPException(status_code=400, detail="Class must be between 1 and 12")

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role=UserRole.STUDENT,
        school_id=school.id,
        class_grade=data.class_grade,
        city=school.city,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))
# This is Authentication for the NGO

@router.post("/signup/ngo", response_model=TokenResponse)
def signup_ngo(data: NGOSignup, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role=UserRole.NGO,
        organization_name=data.organization_name,
        city=data.city,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": user.id})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": user.id})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserProfileResponse)
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lessons_done = db.query(LessonProgress).filter(
        LessonProgress.user_id == current_user.id,
        LessonProgress.completed == True,
    ).count()

    quizzes_done = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == current_user.id,
    ).count()

    tasks_done = db.query(TaskSubmission).filter(
        TaskSubmission.user_id == current_user.id,
        TaskSubmission.status == "approved",
    ).count()

    badges = [
        BadgeResponse(
            id=ub.badge.id,
            name=ub.badge.name,
            description=ub.badge.description,
            icon=ub.badge.icon,
            category=ub.badge.category,
            earned_at=ub.earned_at,
        )
        for ub in current_user.badges
    ]

    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role.value if hasattr(current_user.role, "value") else current_user.role,
        avatar_url=current_user.avatar_url,
        school_id=current_user.school_id,
        class_grade=current_user.class_grade,
        organization_name=current_user.organization_name,
        city=current_user.city,
        eco_points=current_user.eco_points,
        level=current_user.level,
        streak_days=current_user.streak_days,
        badges=badges,
        lessons_completed=lessons_done,
        tasks_completed=tasks_done,
        quizzes_completed=quizzes_done,
    )
